import re
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from datawiki_intelligence.knowledge.index import KnowledgeIndexState, LocalKnowledgeIndex
from datawiki_intelligence.knowledge.models import (
    ChangeKind,
    IngestionReport,
    KnowledgeSection,
    LinkIssue,
)
from datawiki_intelligence.knowledge.parser import MarkdownSectionParser, resolve_internal_link
from datawiki_intelligence.knowledge.planning import plan_changes
from datawiki_intelligence.knowledge.repository import RepositoryProvider

CURRENT_INDEX_VERSION = 2


class KnowledgeIngestionService:
    def __init__(
        self,
        provider: RepositoryProvider,
        index: LocalKnowledgeIndex,
        *,
        dead_letter_path: Path,
        parser: MarkdownSectionParser | None = None,
    ) -> None:
        self._provider = provider
        self._index = index
        self._dead_letter_path = dead_letter_path
        self._parser = parser or MarkdownSectionParser()

    async def ingest(self, *, full_rebuild: bool = False) -> IngestionReport:
        snapshot = await self._provider.fetch_snapshot()
        previous = self._index.state
        full_rebuild = full_rebuild or previous.schema_version != CURRENT_INDEX_VERSION
        plan = plan_changes(previous.checksums, snapshot.files, full_rebuild=full_rebuild)
        changed_paths = {
            change.path
            for change in plan.changes
            if change.kind in {ChangeKind.ADDED, ChangeKind.UPDATED, ChangeKind.RENAMED}
        }
        removed_paths = {
            change.path for change in plan.changes if change.kind == ChangeKind.DELETED
        } | {
            change.previous_path
            for change in plan.changes
            if change.kind == ChangeKind.RENAMED and change.previous_path is not None
        }
        retained = [
            section
            for section in previous.sections
            if section.source_path not in changed_paths | removed_paths and not full_rebuild
        ]
        files_by_path = {item.path: item for item in snapshot.files}
        parsed: list[KnowledgeSection] = []
        failed: list[str] = []
        for path in sorted(changed_paths):
            try:
                sections = self._parser.parse(files_by_path[path], snapshot)
                indexed_at = datetime.now(UTC)
                for section in sections:
                    section.last_indexed_at = indexed_at
                parsed.extend(sections)
            except (UnicodeError, ValueError) as exc:
                failed.append(path)
                self._index.append_dead_letter(
                    self._dead_letter_path,
                    {"path": path, "commit": snapshot.commit, "error": type(exc).__name__},
                )

        if failed:
            for path in failed:
                retained.extend(
                    section for section in previous.sections if section.source_path == path
                )

        all_sections = retained + parsed
        current_checksums = {
            item.path: item.checksum for item in snapshot.files if item.path not in failed
        }
        for path in failed:
            if path in previous.checksums:
                current_checksums[path] = previous.checksums[path]
        self._index.replace(
            KnowledgeIndexState(
                schema_version=CURRENT_INDEX_VERSION,
                provider=snapshot.provider,
                commit=snapshot.commit,
                checksums=current_checksums,
                sections=all_sections,
            )
        )
        counts = {kind: 0 for kind in ChangeKind}
        for change in plan.changes:
            counts[change.kind] += 1
        return IngestionReport(
            provider=snapshot.provider,
            commit=snapshot.commit,
            added=counts[ChangeKind.ADDED],
            updated=counts[ChangeKind.UPDATED],
            deleted=counts[ChangeKind.DELETED],
            renamed=counts[ChangeKind.RENAMED],
            unchanged=counts[ChangeKind.UNCHANGED],
            indexed_sections=len(parsed),
            duplicate_groups=plan.duplicate_groups,
            broken_links=_broken_links(all_sections, set(current_checksums)),
            failed_items=failed,
        )


def _broken_links(sections: list[KnowledgeSection], known_paths: set[str]) -> list[LinkIssue]:
    issues: list[LinkIssue] = []
    seen: set[tuple[str, str]] = set()
    bundle_roots = {
        str(PurePosixPath(section.source_path).parent)
        for section in sections
        if section.source_path.endswith("/index.md")
        and section.metadata.get("okf_version") is not None
    }
    for section in sections:
        bundle_root = next(
            (
                root
                for root in sorted(bundle_roots, key=len, reverse=True)
                if section.source_path.startswith(f"{root}/")
            ),
            None,
        )
        for link in section.links:
            resolved = resolve_internal_link(section.source_path, link.target, bundle_root)
            key = (section.source_path, link.target)
            fragment = link.target.partition("#")[2]
            known_headings = {
                _heading_slug(item.heading) for item in sections if item.source_path == resolved
            }
            missing_file = resolved is not None and resolved not in known_paths
            missing_heading = bool(fragment) and fragment.lower() not in known_headings
            if resolved is not None and (missing_file or missing_heading) and key not in seen:
                seen.add(key)
                issues.append(
                    LinkIssue(
                        source_path=section.source_path,
                        target=link.target,
                        reason=(
                            "target file was not found in the indexed snapshot"
                            if missing_file
                            else "target section was not found in the indexed document"
                        ),
                    )
                )
    return sorted(issues, key=lambda item: (item.source_path, item.target))


def _heading_slug(heading: str) -> str:
    return re.sub(r"[^a-z0-9 -]", "", heading.lower()).strip().replace(" ", "-")
