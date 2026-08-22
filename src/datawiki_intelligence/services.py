from datetime import UTC, datetime
from typing import Protocol

from datawiki_intelligence.contracts import Citation, Evidence, EvidenceKind, FabricSource


class KnowledgeService(Protocol):
    async def answer(self, question: str) -> Evidence: ...


class FabricService(Protocol):
    async def answer(self, question: str) -> Evidence: ...


class SyntheticKnowledgeService:
    async def answer(self, question: str) -> Evidence:
        del question
        citation = Citation(
            repository="synthetic-datawiki",
            commit="synthetic-local-0001",
            source_path="wiki/metrics/active-subscriber.md",
            section="Definition",
            source_url="https://example.invalid/synthetic-datawiki/wiki/metrics/active-subscriber.md",
            statement=(
                "An active subscriber is a synthetic customer record with an enabled "
                "subscription at the close of the reporting period."
            ),
        )
        return Evidence(
            kind=EvidenceKind.BUSINESS_DEFINITION,
            text=citation.statement,
            citations=[citation],
        )


class SyntheticFabricService:
    async def answer(self, question: str) -> Evidence:
        del question
        return Evidence(
            kind=EvidenceKind.MEASURED_RESULT,
            text="The synthetic semantic model reports 12,480 active subscribers last month.",
            fabric_source=FabricSource(
                display_name="Synthetic Subscriber Analytics",
                source_type="certified_power_bi_semantic_model",
                measure="[Active Subscribers]",
                freshness=datetime(2026, 8, 1, tzinfo=UTC),
                filters={"Reporting period": "Previous calendar month"},
                report_url="https://example.invalid/reports/synthetic-subscriber-analytics",
            ),
        )
