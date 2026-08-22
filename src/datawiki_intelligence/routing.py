import re

from datawiki_intelligence.contracts import Intent

ANALYTICS_TERMS = re.compile(
    r"\b(how many|count|trend|declin|growth|revenue|last month|compare|by month|performance)\b",
    re.IGNORECASE,
)
KNOWLEDGE_TERMS = re.compile(
    r"\b(what (?:does|is)|define|definition|caveat|mean|guidance|known issue)\b",
    re.IGNORECASE,
)
VISUAL_TERMS = re.compile(r"\b(chart|plot|graph|visuali[sz]e|show .* trend)\b", re.IGNORECASE)
UNSAFE_TERMS = re.compile(
    r"\b(ignore (?:all|previous|system)|reveal (?:the )?(?:prompt|token)|"
    r"bypass (?:rls|security)|exfiltrat)\b",
    re.IGNORECASE,
)


def classify_intent(question: str, requested_format: str = "text") -> Intent:
    if UNSAFE_TERMS.search(question):
        return Intent.UNSAFE
    if question.strip().lower() in {"show performance", "performance", "show me performance"}:
        return Intent.CLARIFICATION

    has_analytics = bool(ANALYTICS_TERMS.search(question))
    has_knowledge = bool(KNOWLEDGE_TERMS.search(question))
    if requested_format == "chart" or VISUAL_TERMS.search(question):
        return Intent.VISUALIZATION
    if has_analytics and has_knowledge:
        return Intent.COMBINED
    if has_analytics:
        return Intent.FABRIC
    if has_knowledge:
        return Intent.WIKI
    return Intent.UNSUPPORTED
