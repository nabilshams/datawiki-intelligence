from pathlib import Path

import pytest

from datawiki_intelligence.knowledge.index import LocalKnowledgeIndex
from datawiki_intelligence.knowledge.ingestion import KnowledgeIngestionService
from datawiki_intelligence.knowledge.models import RepositoryFile, RepositorySnapshot
from datawiki_intelligence.knowledge.parser import content_checksum
from datawiki_intelligence.knowledge.providers import SyntheticRepositoryProvider
from datawiki_intelligence.knowledge.retrieval import KnowledgeRetrievalService


def _snapshot(commit: str, files: dict[str, str]) -> RepositorySnapshot:
    return RepositorySnapshot(
        provider="synthetic",
        authoritative_repository="synthetic-datawiki",
        branch="main",
        commit=commit,
        files=[
            RepositoryFile(
                path=path,
                content=content,
                commit=commit,
                source_url=f"https://example.invalid/repo/blob/{commit}/{path}",
                checksum=content_checksum(content),
            )
            for path, content in files.items()
        ],
    )


@pytest.mark.asyncio
async def test_incremental_ingestion_persists_and_retrieves_exact_citation(
    tmp_path: Path,
) -> None:
    first = _snapshot(
        "commit-1",
        {
            "wiki/active.md": "# Active subscriber\n\nAn active subscriber is enabled.",
            "wiki/caveats.md": "# Caveats\n\nTracking can be delayed.",
        },
    )
    index_path = tmp_path / "index.json"
    index = LocalKnowledgeIndex(index_path)
    ingestion = KnowledgeIngestionService(
        SyntheticRepositoryProvider(first),
        index,
        dead_letter_path=tmp_path / "dead-letter.jsonl",
    )

    first_report = await ingestion.ingest()
    evidence = await KnowledgeRetrievalService(index).answer("What is an active subscriber?")

    assert first_report.added == 2
    assert first_report.indexed_sections == 2
    assert evidence.citations[0].commit == "commit-1"
    assert evidence.citations[0].source_path == "wiki/active.md"
    assert LocalKnowledgeIndex(index_path).state.commit == "commit-1"


@pytest.mark.asyncio
async def test_second_commit_handles_rename_update_delete_and_broken_link(tmp_path: Path) -> None:
    original = "# Active subscriber\n\nAn active subscriber is enabled."
    first = _snapshot(
        "commit-1",
        {
            "wiki/active.md": original,
            "wiki/delete.md": "# Delete me\n\nOld guidance.",
            "wiki/update.md": "# Guidance\n\nOld text.",
        },
    )
    index = LocalKnowledgeIndex(tmp_path / "index.json")
    dead_letter = tmp_path / "dead-letter.jsonl"
    await KnowledgeIngestionService(
        SyntheticRepositoryProvider(first), index, dead_letter_path=dead_letter
    ).ingest()
    second = _snapshot(
        "commit-2",
        {
            "wiki/renamed.md": original,
            "wiki/update.md": "# Guidance\n\nNew text. See [missing](missing.md).",
        },
    )

    report = await KnowledgeIngestionService(
        SyntheticRepositoryProvider(second), index, dead_letter_path=dead_letter
    ).ingest()

    assert report.renamed == 1
    assert report.updated == 1
    assert report.deleted == 1
    assert report.broken_links[0].target == "missing.md"
    assert {section.source_path for section in index.state.sections} == {
        "wiki/renamed.md",
        "wiki/update.md",
    }


@pytest.mark.asyncio
async def test_reconciliation_is_idempotent(tmp_path: Path) -> None:
    snapshot = _snapshot("commit-1", {"wiki/a.md": "# A\n\nSynthetic content."})
    index = LocalKnowledgeIndex(tmp_path / "index.json")
    service = KnowledgeIngestionService(
        SyntheticRepositoryProvider(snapshot),
        index,
        dead_letter_path=tmp_path / "dead-letter.jsonl",
    )
    await service.ingest()

    report = await service.ingest()

    assert report.unchanged == 1
    assert report.indexed_sections == 0
    assert len(index.state.sections) == 1


@pytest.mark.asyncio
async def test_retrieval_enforces_classification_allowlist(tmp_path: Path) -> None:
    snapshot = _snapshot(
        "commit-1",
        {
            "wiki/restricted.md": (
                "---\nclassification: restricted\n---\n# Secret metric\n\n"
                "## Definition\n\nSynthetic protected definition."
            )
        },
    )
    index = LocalKnowledgeIndex(tmp_path / "index.json")
    await KnowledgeIngestionService(
        SyntheticRepositoryProvider(snapshot),
        index,
        dead_letter_path=tmp_path / "dead-letter.jsonl",
    ).ingest()

    evidence = await KnowledgeRetrievalService(index).answer("Define secret metric")

    assert evidence.citations == []
    assert evidence.kind.value == "limitation"


@pytest.mark.asyncio
async def test_plain_customer_markdown_requires_no_frontmatter(tmp_path: Path) -> None:
    snapshot = _snapshot(
        "commit-1",
        {
            "customer-wiki/definitions/subscriber.md": (
                "# Subscriber glossary\n\n## Renewal window\n\n"
                "The renewal window is thirty synthetic days."
            )
        },
    )
    index = LocalKnowledgeIndex(tmp_path / "index.json")
    await KnowledgeIngestionService(
        SyntheticRepositoryProvider(snapshot),
        index,
        dead_letter_path=tmp_path / "dead-letter.jsonl",
    ).ingest()

    evidence = await KnowledgeRetrievalService(index).answer("What is the renewal window?")

    assert evidence.citations[0].source_path == "customer-wiki/definitions/subscriber.md"
    assert evidence.citations[0].section == "Renewal window"


@pytest.mark.asyncio
async def test_index_filename_is_searchable_unless_labeled_navigation(tmp_path: Path) -> None:
    snapshot = _snapshot(
        "commit-1",
        {
            "customer-wiki/index.md": (
                "# Customer terminology\n\n## Retention cohort\n\n"
                "A retention cohort is a synthetic monthly group."
            ),
            "customer-wiki/navigation.md": (
                "---\ncontent_type: navigation\n---\n# Navigation\n\n"
                "Retention cohort navigation only."
            ),
        },
    )
    index = LocalKnowledgeIndex(tmp_path / "index.json")
    await KnowledgeIngestionService(
        SyntheticRepositoryProvider(snapshot),
        index,
        dead_letter_path=tmp_path / "dead-letter.jsonl",
    ).ingest()

    results = KnowledgeRetrievalService(index).search("Define retention cohort")

    assert results[0].source_path == "customer-wiki/index.md"
    assert all(result.source_path != "customer-wiki/navigation.md" for result in results)
