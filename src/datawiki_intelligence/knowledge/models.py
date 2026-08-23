from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, JsonValue


class RepositoryFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    path: str
    content: str
    commit: str
    source_url: HttpUrl
    checksum: str


class RepositorySnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str
    authoritative_repository: str
    mirror_repository: str | None = None
    branch: str
    commit: str
    files: list[RepositoryFile]


class MarkdownLink(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str
    target: str
    is_internal: bool


class KnowledgeSection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str
    document_title: str
    heading: str
    heading_path: list[str]
    content: str
    chunk_index: int = 0
    chunk_count: int = 1
    links: list[MarkdownLink] = Field(default_factory=list)
    commit: str
    source_url: HttpUrl
    checksum: str
    authoritative_repository: str
    mirror_repository: str | None = None
    branch: str
    business_domain: str | None = None
    content_type: str = "wiki"
    classification: str = "internal"
    sensitivity: str | None = None
    metadata: dict[str, JsonValue] = Field(default_factory=dict)
    last_indexed_at: datetime | None = None


class ChangeKind(StrEnum):
    ADDED = "added"
    UPDATED = "updated"
    DELETED = "deleted"
    RENAMED = "renamed"
    UNCHANGED = "unchanged"


class FileChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: ChangeKind
    path: str
    previous_path: str | None = None
    checksum: str | None = None


class IngestionPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    changes: list[FileChange]
    duplicate_groups: list[list[str]] = Field(default_factory=list)


class LinkIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str
    target: str
    reason: str


class IngestionReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str
    commit: str
    added: int = 0
    updated: int = 0
    deleted: int = 0
    renamed: int = 0
    unchanged: int = 0
    indexed_sections: int = 0
    duplicate_groups: list[list[str]] = Field(default_factory=list)
    broken_links: list[LinkIssue] = Field(default_factory=list)
    failed_items: list[str] = Field(default_factory=list)
