import asyncio
import base64
import fnmatch
from collections.abc import Awaitable, Callable
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import quote, urlparse

import httpx

from datawiki_intelligence.knowledge.models import RepositoryFile, RepositorySnapshot
from datawiki_intelligence.knowledge.parser import content_checksum


class RepositoryProviderError(RuntimeError):
    pass


async def _retry[T](
    operation: Callable[[], Awaitable[T]],
    *,
    max_retries: int,
) -> T:
    for attempt in range(max_retries + 1):
        try:
            return await operation()
        except (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPStatusError) as exc:
            retryable = not isinstance(exc, httpx.HTTPStatusError) or (
                exc.response.status_code == 429 or exc.response.status_code >= 500
            )
            if attempt >= max_retries or not retryable:
                raise RepositoryProviderError("repository request failed after retries") from exc
            await asyncio.sleep(min(0.25 * (2**attempt), 2.0))
    raise AssertionError("retry loop must return or raise")


def _repository_parts(repository_url: str, host: str) -> tuple[str, str]:
    parsed = urlparse(repository_url)
    if parsed.scheme != "https" or parsed.hostname != host:
        raise ValueError(f"repository URL must use https://{host}")
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) != 2:
        raise ValueError("repository URL must identify an owner/workspace and repository")
    return parts[0], parts[1].removesuffix(".git")


def _matches(path: str, pattern: str) -> bool:
    patterns = {pattern}
    if "**/" in pattern:
        patterns.add(pattern.replace("**/", ""))
    return any(
        fnmatch.fnmatchcase(path, candidate) or PurePosixPath(path).match(candidate)
        for candidate in patterns
    )


class GitHubRepositoryProvider:
    def __init__(
        self,
        *,
        repository_url: str,
        branch: str,
        path_filter: str,
        token: str | None,
        mirror_repository: str | None = None,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
        max_concurrency: int = 8,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._owner, self._repository = _repository_parts(repository_url, "github.com")
        self._repository_url = repository_url.rstrip("/")
        self._mirror_repository = mirror_repository
        self._branch = branch
        self._path_filter = path_filter
        self._max_retries = max_retries
        self._semaphore = asyncio.Semaphore(max_concurrency)
        headers = {"Accept": "application/vnd.github+json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        self._client = client or httpx.AsyncClient(
            base_url="https://api.github.com",
            headers=headers,
            timeout=timeout_seconds,
        )
        self._owns_client = client is None

    async def fetch_snapshot(self) -> RepositorySnapshot:
        try:
            branch = await self._get_json(
                f"/repos/{self._owner}/{self._repository}/branches/{quote(self._branch, safe='')}"
            )
            commit = str(branch["commit"]["sha"])
            tree = await self._get_json(
                f"/repos/{self._owner}/{self._repository}/git/trees/{commit}?recursive=1"
            )
            if tree.get("truncated"):
                raise RepositoryProviderError("GitHub tree response was truncated")
            entries = [
                item
                for item in tree.get("tree", [])
                if item.get("type") == "blob"
                and isinstance(item.get("path"), str)
                and _matches(item["path"], self._path_filter)
            ]
            files = await asyncio.gather(
                *(self._bounded_github_file(item, commit) for item in entries)
            )
            return RepositorySnapshot(
                provider="github",
                authoritative_repository=self._repository_url,
                mirror_repository=self._mirror_repository,
                branch=self._branch,
                commit=commit,
                files=sorted(files, key=lambda item: item.path),
            )
        finally:
            if self._owns_client:
                await self._client.aclose()

    async def _github_file(self, item: dict[str, Any], commit: str) -> RepositoryFile:
        blob = await self._get_json(
            f"/repos/{self._owner}/{self._repository}/git/blobs/{item['sha']}"
        )
        if blob.get("encoding") != "base64":
            raise RepositoryProviderError(f"unsupported GitHub blob encoding for {item['path']}")
        encoded_content = "".join(str(blob["content"]).split())
        content = base64.b64decode(encoded_content, validate=True).decode("utf-8")
        path = str(item["path"])
        return RepositoryFile(
            path=path,
            content=content,
            commit=commit,
            source_url=f"{self._repository_url}/blob/{commit}/{quote(path, safe='/')}",
            checksum=content_checksum(content),
        )

    async def _bounded_github_file(self, item: dict[str, Any], commit: str) -> RepositoryFile:
        async with self._semaphore:
            return await self._github_file(item, commit)

    async def _get_json(self, path: str) -> dict[str, Any]:
        async def request() -> dict[str, Any]:
            response = await self._client.get(path)
            response.raise_for_status()
            value: dict[str, Any] = response.json()
            return value

        return await _retry(request, max_retries=self._max_retries)


class BitbucketRepositoryProvider:
    def __init__(
        self,
        *,
        repository_url: str,
        branch: str,
        path_filter: str,
        token: str | None,
        mirror_repository: str | None = None,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
        max_concurrency: int = 8,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._workspace, self._repository = _repository_parts(repository_url, "bitbucket.org")
        self._repository_url = repository_url.rstrip("/")
        self._mirror_repository = mirror_repository
        self._branch = branch
        self._path_filter = path_filter
        self._max_retries = max_retries
        self._semaphore = asyncio.Semaphore(max_concurrency)
        headers: dict[str, str] = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        self._client = client or httpx.AsyncClient(
            base_url="https://api.bitbucket.org/2.0",
            headers=headers,
            timeout=timeout_seconds,
        )
        self._owns_client = client is None

    async def fetch_snapshot(self) -> RepositorySnapshot:
        try:
            commit_data = await self._get_json(
                f"/repositories/{self._workspace}/{self._repository}/commit/"
                f"{quote(self._branch, safe='')}"
            )
            commit = str(commit_data["hash"])
            entries = await self._list_entries(commit)
            files = await asyncio.gather(
                *(self._bounded_bitbucket_file(path, commit) for path in sorted(entries))
            )
            return RepositorySnapshot(
                provider="bitbucket",
                authoritative_repository=self._repository_url,
                mirror_repository=self._mirror_repository,
                branch=self._branch,
                commit=commit,
                files=files,
            )
        finally:
            if self._owns_client:
                await self._client.aclose()

    async def _list_entries(self, commit: str) -> list[str]:
        pending = [f"/repositories/{self._workspace}/{self._repository}/src/{commit}/?pagelen=100"]
        files: list[str] = []
        while pending:
            page = await self._get_json(pending.pop(0))
            for item in page.get("values", []):
                path = str(item["path"])
                if item.get("type") == "commit_directory":
                    pending.append(
                        f"/repositories/{self._workspace}/{self._repository}/src/"
                        f"{commit}/{quote(path, safe='/')}?pagelen=100"
                    )
                elif item.get("type") == "commit_file" and _matches(path, self._path_filter):
                    files.append(path)
            next_url = page.get("next")
            if isinstance(next_url, str):
                parsed = urlparse(next_url)
                pending.append(f"{parsed.path.removeprefix('/2.0')}?{parsed.query}")
        return files

    async def _bitbucket_file(self, path: str, commit: str) -> RepositoryFile:
        endpoint = (
            f"/repositories/{self._workspace}/{self._repository}/src/"
            f"{commit}/{quote(path, safe='/')}"
        )

        async def request() -> str:
            response = await self._client.get(endpoint)
            response.raise_for_status()
            return response.text

        content = await _retry(request, max_retries=self._max_retries)
        return RepositoryFile(
            path=path,
            content=content,
            commit=commit,
            source_url=f"{self._repository_url}/src/{commit}/{quote(path, safe='/')}",
            checksum=content_checksum(content),
        )

    async def _bounded_bitbucket_file(self, path: str, commit: str) -> RepositoryFile:
        async with self._semaphore:
            return await self._bitbucket_file(path, commit)

    async def _get_json(self, path: str) -> dict[str, Any]:
        async def request() -> dict[str, Any]:
            response = await self._client.get(path)
            response.raise_for_status()
            value: dict[str, Any] = response.json()
            return value

        return await _retry(request, max_retries=self._max_retries)


class SyntheticRepositoryProvider:
    def __init__(self, snapshot: RepositorySnapshot) -> None:
        self._snapshot = snapshot

    async def fetch_snapshot(self) -> RepositorySnapshot:
        return self._snapshot.model_copy(deep=True)
