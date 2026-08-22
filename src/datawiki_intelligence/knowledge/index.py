import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from datawiki_intelligence.knowledge.models import KnowledgeSection


class KnowledgeIndexState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    provider: str = ""
    commit: str = ""
    checksums: dict[str, str] = Field(default_factory=dict)
    sections: list[KnowledgeSection] = Field(default_factory=list)
    updated_at: datetime | None = None


class LocalKnowledgeIndex:
    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self._state = self._load()

    @property
    def state(self) -> KnowledgeIndexState:
        return self._state.model_copy(deep=True)

    def replace(self, state: KnowledgeIndexState) -> None:
        state.updated_at = datetime.now(UTC)
        if self._path is not None:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary_name = tempfile.mkstemp(
                dir=self._path.parent,
                prefix=f".{self._path.name}.",
                suffix=".tmp",
                text=True,
            )
            try:
                with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                    stream.write(state.model_dump_json(indent=2))
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temporary_name, self._path)
            finally:
                if os.path.exists(temporary_name):
                    os.unlink(temporary_name)
        self._state = state.model_copy(deep=True)

    def _load(self) -> KnowledgeIndexState:
        if self._path is None or not self._path.exists():
            return KnowledgeIndexState()
        return KnowledgeIndexState.model_validate_json(self._path.read_text(encoding="utf-8"))

    def append_dead_letter(self, dead_letter_path: Path, item: dict[str, str]) -> None:
        dead_letter_path.parent.mkdir(parents=True, exist_ok=True)
        with dead_letter_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(item, sort_keys=True) + "\n")
