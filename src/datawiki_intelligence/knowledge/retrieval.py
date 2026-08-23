import math
import re
from collections import Counter
from pathlib import PurePosixPath

from datawiki_intelligence.contracts import Citation, Evidence, EvidenceKind
from datawiki_intelligence.knowledge.index import LocalKnowledgeIndex
from datawiki_intelligence.knowledge.models import KnowledgeSection

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
STOP_WORDS = {"a", "an", "does", "is", "me", "the", "what"}


class KnowledgeRetrievalService:
    def __init__(
        self,
        index: LocalKnowledgeIndex,
        *,
        max_results: int = 3,
        allowed_classifications: set[str] | None = None,
    ) -> None:
        self._index = index
        self._max_results = max_results
        self._allowed_classifications = allowed_classifications or {"public", "internal"}

    async def answer(self, question: str) -> Evidence:
        sections = self.search(question)
        if not sections:
            return Evidence(
                kind=EvidenceKind.LIMITATION,
                text=(
                    "The indexed wiki does not contain sufficient evidence to answer this question."
                ),
            )
        citations = [
            Citation(
                repository=section.authoritative_repository,
                commit=section.commit,
                source_path=section.source_path,
                section=section.heading,
                source_url=section.source_url,
                statement=_first_statement(section.content),
            )
            for section in sections
        ]
        return Evidence(
            kind=EvidenceKind.BUSINESS_DEFINITION,
            text=" ".join(citation.statement for citation in citations),
            citations=citations,
        )

    def search(self, question: str) -> list[KnowledgeSection]:
        query = Counter(_tokens(question))
        definition_intent = bool(query.keys() & {"define", "definition", "mean", "meaning"})
        causal_intent = bool(query.keys() & {"cause", "causal", "explain", "why"})
        if definition_intent:
            query["definition"] += 1
        if not query:
            return []
        state = self._index.state
        eligible_sections = [
            section
            for section in state.sections
            if section.classification in self._allowed_classifications
            and PurePosixPath(section.source_path).name not in {"index.md", "log.md"}
        ]
        document_frequency: Counter[str] = Counter()
        section_tokens: list[Counter[str]] = []
        for section in eligible_sections:
            body = Counter(_tokens(section.content))
            title = Counter(_tokens(section.document_title))
            heading = Counter(_tokens(section.heading))
            tokens = body + title
            tokens.update({term: count * 3 for term, count in heading.items()})
            section_tokens.append(tokens)
            document_frequency.update(tokens.keys())
        total = max(len(eligible_sections), 1)
        scored: list[tuple[float, str, KnowledgeSection]] = []
        for section, tokens in zip(eligible_sections, section_tokens, strict=True):
            score = sum(
                count
                * (1 + math.log(tokens[term]))
                * (math.log((total + 1) / (document_frequency[term] + 1)) + 1)
                for term, count in query.items()
                if term in tokens
            )
            if definition_intent and "definition" in _tokens(section.heading):
                score += 5.0
            normalized_query = set(_normalized_tokens(question))
            normalized_title = set(_normalized_tokens(section.document_title))
            if normalized_title and normalized_title <= normalized_query:
                score += 8.0
            if causal_intent and "causal" in _tokens(section.heading):
                score += 20.0
            if score > 0:
                scored.append((score, f"{section.source_path}:{section.heading}", section))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [item[2] for item in scored[: self._max_results]]


def _tokens(value: str) -> list[str]:
    return [token for token in TOKEN_PATTERN.findall(value.lower()) if token not in STOP_WORDS]


def _normalized_tokens(value: str) -> list[str]:
    return [
        token[:-1] if token.endswith("s") and len(token) > 3 else token
        for token in _tokens(value)
    ]


def _first_statement(content: str) -> str:
    body = " ".join(
        line.strip()
        for line in content.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    )
    match = re.search(r".+?[.!?](?:\s|$)", body)
    return match.group(0).strip() if match else body[:500]
