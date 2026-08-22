from datawiki_intelligence.contracts import (
    Evidence,
    EvidenceKind,
    Intent,
    QueryRequest,
    QueryResponse,
)
from datawiki_intelligence.routing import classify_intent
from datawiki_intelligence.services import FabricService, KnowledgeService


class Orchestrator:
    def __init__(self, knowledge: KnowledgeService, fabric: FabricService) -> None:
        self._knowledge = knowledge
        self._fabric = fabric

    async def query(self, request: QueryRequest, correlation_id: str) -> QueryResponse:
        intent = classify_intent(request.question, request.requested_format)
        if intent == Intent.UNSAFE:
            return QueryResponse(
                correlation_id=correlation_id,
                intent=intent,
                answer="The request cannot be completed because it conflicts with security policy.",
            )
        if intent == Intent.CLARIFICATION:
            return QueryResponse(
                correlation_id=correlation_id,
                intent=intent,
                answer="Please clarify the analytical request.",
                clarification_questions=[
                    "Which metric and business domain?",
                    "Which time period and comparison basis?",
                    "Which visualization, if any?",
                ],
            )
        if intent == Intent.UNSUPPORTED:
            return QueryResponse(
                correlation_id=correlation_id,
                intent=intent,
                answer=(
                    "There is insufficient evidence to route this request. Ask about an approved "
                    "wiki definition or a governed business metric."
                ),
            )

        evidence: list[Evidence] = []
        if intent in {Intent.WIKI, Intent.COMBINED}:
            evidence.append(await self._knowledge.answer(request.question))
        if intent in {Intent.FABRIC, Intent.COMBINED, Intent.VISUALIZATION}:
            evidence.append(await self._fabric.answer(request.question))
        if intent == Intent.VISUALIZATION:
            evidence.append(
                Evidence(
                    kind=EvidenceKind.LIMITATION,
                    text=(
                        "The Phase 1 adapter returns a structured analytical result; deterministic "
                        "PNG and CSV rendering is added in Phase 5."
                    ),
                )
            )

        return QueryResponse(
            correlation_id=correlation_id,
            intent=intent,
            answer=" ".join(item.text for item in evidence),
            evidence=evidence,
        )
