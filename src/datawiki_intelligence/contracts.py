from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Intent(StrEnum):
    WIKI = "wiki_knowledge"
    FABRIC = "fabric_analytics"
    COMBINED = "combined_knowledge_analytics"
    VISUALIZATION = "visualization"
    POWER_BI = "existing_power_bi_reporting"
    REPORT = "executive_summary"
    FEEDBACK = "feedback"
    CLARIFICATION = "clarification_required"
    UNSUPPORTED = "unsupported"
    UNSAFE = "unsafe"


class EvidenceKind(StrEnum):
    BUSINESS_DEFINITION = "business_definition"
    MEASURED_RESULT = "measured_result"
    INTERPRETATION = "interpretation"
    LIMITATION = "limitation"


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    repository: str
    commit: str
    source_path: str
    section: str
    source_url: HttpUrl
    statement: str


class FabricSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str
    source_type: str
    measure: str | None = None
    freshness: datetime | None = None
    filters: dict[str, str] = Field(default_factory=dict)
    report_url: HttpUrl | None = None


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: EvidenceKind
    text: str
    citations: list[Citation] = Field(default_factory=list)
    fabric_source: FabricSource | None = None


class QueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    question: str = Field(min_length=2, max_length=4000)
    conversation_id: str | None = Field(default=None, max_length=128)
    requested_format: str = Field(default="text", pattern="^(text|chart|table|report)$")


class QueryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    correlation_id: str
    intent: Intent
    answer: str
    evidence: list[Evidence] = Field(default_factory=list)
    clarification_questions: list[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class HealthResponse(BaseModel):
    status: str
    service: str = "datawiki-intelligence"


class IngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_rebuild: bool = False
