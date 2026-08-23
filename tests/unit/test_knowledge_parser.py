from datawiki_intelligence.knowledge.models import RepositoryFile, RepositorySnapshot
from datawiki_intelligence.knowledge.parser import (
    MarkdownSectionParser,
    content_checksum,
    resolve_internal_link,
)


def test_parser_preserves_headings_and_internal_links() -> None:
    content = """# Subscriber metrics

## Active subscriber

An active subscriber has an enabled subscription. See [caveats](../caveats.md#tracking).

### Exclusions

Synthetic trial subscriptions are excluded.
"""
    source = RepositoryFile(
        path="wiki/metrics/subscribers.md",
        content=content,
        commit="synthetic-commit",
        source_url="https://example.invalid/repo/wiki/metrics/subscribers.md",
        checksum=content_checksum(content),
    )
    snapshot = RepositorySnapshot(
        provider="synthetic",
        authoritative_repository="synthetic-datawiki",
        branch="main",
        commit="synthetic-commit",
        files=[source],
    )

    sections = MarkdownSectionParser().parse(source, snapshot)

    assert [section.heading for section in sections] == [
        "Subscriber metrics",
        "Active subscriber",
        "Exclusions",
    ]
    assert sections[1].heading_path == ["Subscriber metrics", "Active subscriber"]
    assert sections[1].links[0].target == "../caveats.md#tracking"
    assert sections[1].links[0].is_internal is True
    assert resolve_internal_link(source.path, sections[1].links[0].target) == "wiki/caveats.md"


def test_checksum_normalizes_line_endings() -> None:
    assert content_checksum("alpha\r\nbeta\r\n") == content_checksum("alpha\nbeta")


def test_resolve_declared_wiki_root_absolute_and_directory_links() -> None:
    source = "samples/wiki/metrics/active-subscriber.md"

    assert (
        resolve_internal_link(source, "/tables/fact_subscription_snapshot.md", "samples/wiki")
        == "samples/wiki/tables/fact_subscription_snapshot.md"
    )
    assert (
        resolve_internal_link(source, "/metrics/", "samples/wiki")
        == "samples/wiki/metrics/index.md"
    )


def test_parser_preserves_supplied_front_matter_metadata() -> None:
    content = """---
business_domain: subscriptions
content_type: metric_definition
classification: confidential
sensitivity: synthetic-label
---
# Metric

## Definition

Synthetic definition.
"""
    source = RepositoryFile(
        path="wiki/metric.md",
        content=content,
        commit="synthetic-commit",
        source_url="https://example.invalid/repo/wiki/metric.md",
        checksum=content_checksum(content),
    )
    snapshot = RepositorySnapshot(
        provider="synthetic",
        authoritative_repository="synthetic-datawiki",
        branch="main",
        commit="synthetic-commit",
        files=[source],
    )

    definition = MarkdownSectionParser().parse(source, snapshot)[1]

    assert definition.business_domain == "subscriptions"
    assert definition.content_type == "metric_definition"
    assert definition.classification == "confidential"
    assert definition.sensitivity == "synthetic-label"


def test_parser_preserves_arbitrary_structured_metadata() -> None:
    content = """---
type: Metric
tags: [subscriptions, synthetic]
source_system: {kind: customer-wiki-export, at: 2026-08-23T00:00:00Z}
references:
  - id: semantic-contract
    resource: /references/semantic-model.md
---
# Active Subscribers

## Definition

Synthetic definition.
"""
    source = RepositoryFile(
        path="wiki/metrics/active-subscribers.md",
        content=content,
        commit="synthetic-commit",
        source_url="https://example.invalid/repo/wiki/metrics/active-subscribers.md",
        checksum=content_checksum(content),
    )
    snapshot = RepositorySnapshot(
        provider="synthetic",
        authoritative_repository="synthetic-datawiki",
        branch="main",
        commit="synthetic-commit",
        files=[source],
    )

    definition = MarkdownSectionParser().parse(source, snapshot)[1]

    assert definition.metadata["type"] == "Metric"
    assert definition.metadata["tags"] == ["subscriptions", "synthetic"]
    assert definition.metadata["source_system"] == {
        "kind": "customer-wiki-export",
        "at": "2026-08-23T00:00:00Z",
    }
    assert definition.metadata["references"] == [
        {"id": "semantic-contract", "resource": "/references/semantic-model.md"}
    ]
