from collections import defaultdict

from datawiki_intelligence.knowledge.models import (
    ChangeKind,
    FileChange,
    IngestionPlan,
    RepositoryFile,
)


def plan_changes(
    previous_checksums: dict[str, str],
    current_files: list[RepositoryFile],
    *,
    full_rebuild: bool = False,
) -> IngestionPlan:
    current = {item.path: item.checksum for item in current_files}
    if full_rebuild:
        rebuild_changes = [
            FileChange(kind=ChangeKind.ADDED, path=path, checksum=checksum)
            for path, checksum in sorted(current.items())
        ]
        return IngestionPlan(changes=rebuild_changes, duplicate_groups=_duplicates(current))

    deleted = set(previous_checksums) - set(current)
    added = set(current) - set(previous_checksums)
    changes: list[FileChange] = []

    deleted_by_checksum: dict[str, list[str]] = defaultdict(list)
    for path in deleted:
        deleted_by_checksum[previous_checksums[path]].append(path)

    renamed_from: set[str] = set()
    renamed_to: set[str] = set()
    for path in sorted(added):
        candidates = sorted(deleted_by_checksum.get(current[path], []))
        if candidates:
            previous_path = candidates.pop(0)
            deleted_by_checksum[current[path]] = candidates
            renamed_from.add(previous_path)
            renamed_to.add(path)
            changes.append(
                FileChange(
                    kind=ChangeKind.RENAMED,
                    path=path,
                    previous_path=previous_path,
                    checksum=current[path],
                )
            )

    for path in sorted(deleted - renamed_from):
        changes.append(FileChange(kind=ChangeKind.DELETED, path=path))
    for path in sorted(added - renamed_to):
        changes.append(FileChange(kind=ChangeKind.ADDED, path=path, checksum=current[path]))
    for path in sorted(set(previous_checksums) & set(current)):
        kind = (
            ChangeKind.UNCHANGED
            if previous_checksums[path] == current[path]
            else ChangeKind.UPDATED
        )
        changes.append(FileChange(kind=kind, path=path, checksum=current[path]))

    return IngestionPlan(changes=changes, duplicate_groups=_duplicates(current))


def _duplicates(checksums: dict[str, str]) -> list[list[str]]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for path, checksum in checksums.items():
        grouped[checksum].append(path)
    return [sorted(paths) for paths in grouped.values() if len(paths) > 1]
