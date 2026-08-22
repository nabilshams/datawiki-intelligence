from pathlib import Path

from datawiki_intelligence.config import Settings
from datawiki_intelligence.knowledge.models import RepositoryFile, RepositorySnapshot
from datawiki_intelligence.knowledge.parser import content_checksum
from datawiki_intelligence.knowledge.providers import (
    BitbucketRepositoryProvider,
    GitHubRepositoryProvider,
    SyntheticRepositoryProvider,
)
from datawiki_intelligence.knowledge.repository import RepositoryProvider


def create_repository_provider(settings: Settings) -> RepositoryProvider:
    if settings.knowledge_source_mode == "synthetic":
        return SyntheticRepositoryProvider(_synthetic_snapshot(Path("samples/wiki")))
    if not settings.authoritative_repository_url:
        raise ValueError("authoritative repository URL is required outside local mock mode")
    if settings.repository_provider == "github":
        return GitHubRepositoryProvider(
            repository_url=settings.authoritative_repository_url,
            branch=settings.repository_branch,
            path_filter=settings.repository_path_filter,
            token=settings.github_token.get_secret_value() if settings.github_token else None,
            mirror_repository=settings.mirror_repository_url,
            timeout_seconds=settings.repository_request_timeout_seconds,
            max_retries=settings.repository_max_retries,
            max_concurrency=settings.repository_max_concurrency,
        )
    return BitbucketRepositoryProvider(
        repository_url=settings.authoritative_repository_url,
        branch=settings.repository_branch,
        path_filter=settings.repository_path_filter,
        token=settings.bitbucket_token.get_secret_value() if settings.bitbucket_token else None,
        mirror_repository=settings.mirror_repository_url,
        timeout_seconds=settings.repository_request_timeout_seconds,
        max_retries=settings.repository_max_retries,
        max_concurrency=settings.repository_max_concurrency,
    )


def _synthetic_snapshot(root: Path) -> RepositorySnapshot:
    files: list[RepositoryFile] = []
    commit = "synthetic-local-0001"
    repository = "https://example.invalid/synthetic-datawiki"
    if not root.is_dir():
        raise FileNotFoundError(f"synthetic wiki directory was not found: {root}")
    for file_path in sorted(root.rglob("*.md")):
        relative = file_path.as_posix()
        content = file_path.read_text(encoding="utf-8")
        files.append(
            RepositoryFile(
                path=relative,
                content=content,
                commit=commit,
                source_url=f"{repository}/blob/{commit}/{relative}",
                checksum=content_checksum(content),
            )
        )
    return RepositorySnapshot(
        provider="synthetic",
        authoritative_repository="synthetic-datawiki",
        branch="main",
        commit=commit,
        files=files,
    )
