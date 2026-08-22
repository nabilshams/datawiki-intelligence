from typing import Protocol

from datawiki_intelligence.knowledge.models import RepositorySnapshot


class RepositoryProvider(Protocol):
    async def fetch_snapshot(self) -> RepositorySnapshot: ...
