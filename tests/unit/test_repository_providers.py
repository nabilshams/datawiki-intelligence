import base64

import httpx
import pytest

from datawiki_intelligence.knowledge.providers import (
    BitbucketRepositoryProvider,
    GitHubRepositoryProvider,
)


@pytest.mark.asyncio
async def test_github_provider_filters_markdown_and_preserves_commit() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if "/branches/" in request.url.path:
            return httpx.Response(200, json={"commit": {"sha": "abc1234"}})
        if "/git/trees/" in request.url.path:
            return httpx.Response(
                200,
                json={
                    "truncated": False,
                    "tree": [
                        {"path": "wiki/a.md", "type": "blob", "sha": "blob-a"},
                        {"path": "src/a.py", "type": "blob", "sha": "blob-b"},
                    ],
                },
            )
        encoded = base64.b64encode(b"# A\n\nSynthetic.").decode()
        wrapped = f"{encoded[:8]}\n{encoded[8:]}\n"
        return httpx.Response(
            200,
            json={
                "encoding": "base64",
                "content": wrapped,
            },
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler), base_url="https://api.github.com"
    ) as client:
        snapshot = await GitHubRepositoryProvider(
            repository_url="https://github.com/example/wiki",
            branch="main",
            path_filter="wiki/**/*.md",
            token=None,
            client=client,
        ).fetch_snapshot()

    assert snapshot.commit == "abc1234"
    assert [item.path for item in snapshot.files] == ["wiki/a.md"]
    assert "/blob/abc1234/wiki/a.md" in str(snapshot.files[0].source_url)


@pytest.mark.asyncio
async def test_bitbucket_provider_filters_markdown_and_preserves_commit() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if "/commit/" in request.url.path:
            return httpx.Response(200, json={"hash": "def5678"})
        if request.url.path.endswith("/src/def5678/"):
            return httpx.Response(
                200,
                json={
                    "values": [
                        {"path": "wiki/a.md", "type": "commit_file"},
                        {"path": "src/a.py", "type": "commit_file"},
                    ]
                },
            )
        return httpx.Response(200, text="# A\n\nSynthetic.")

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler), base_url="https://api.bitbucket.org/2.0"
    ) as client:
        snapshot = await BitbucketRepositoryProvider(
            repository_url="https://bitbucket.org/example/wiki",
            branch="main",
            path_filter="wiki/**/*.md",
            token=None,
            client=client,
        ).fetch_snapshot()

    assert snapshot.commit == "def5678"
    assert [item.path for item in snapshot.files] == ["wiki/a.md"]
    assert "/src/def5678/wiki/a.md" in str(snapshot.files[0].source_url)


@pytest.mark.parametrize(
    ("url", "provider"),
    [
        ("http://github.com/example/wiki", "github"),
        ("https://example.com/example/wiki", "github"),
        ("http://bitbucket.org/example/wiki", "bitbucket"),
    ],
)
def test_provider_rejects_unapproved_repository_origin(url: str, provider: str) -> None:
    provider_type = (
        GitHubRepositoryProvider if provider == "github" else BitbucketRepositoryProvider
    )

    with pytest.raises(ValueError, match="repository URL"):
        provider_type(
            repository_url=url,
            branch="main",
            path_filter="wiki/**/*.md",
            token=None,
        )
