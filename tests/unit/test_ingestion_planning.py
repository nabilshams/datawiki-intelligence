from datawiki_intelligence.knowledge.models import ChangeKind, RepositoryFile
from datawiki_intelligence.knowledge.planning import plan_changes


def _file(path: str, checksum: str) -> RepositoryFile:
    return RepositoryFile(
        path=path,
        content="synthetic",
        commit="commit-2",
        source_url=f"https://example.invalid/repo/{path}",
        checksum=checksum,
    )


def test_plan_detects_add_update_delete_and_rename() -> None:
    previous = {
        "wiki/old.md": "same-content",
        "wiki/update.md": "old-content",
        "wiki/delete.md": "deleted-content",
    }
    current = [
        _file("wiki/renamed.md", "same-content"),
        _file("wiki/update.md", "new-content"),
        _file("wiki/add.md", "added-content"),
    ]

    plan = plan_changes(previous, current)
    by_path = {change.path: change for change in plan.changes}

    assert by_path["wiki/renamed.md"].kind == ChangeKind.RENAMED
    assert by_path["wiki/renamed.md"].previous_path == "wiki/old.md"
    assert by_path["wiki/update.md"].kind == ChangeKind.UPDATED
    assert by_path["wiki/delete.md"].kind == ChangeKind.DELETED
    assert by_path["wiki/add.md"].kind == ChangeKind.ADDED


def test_plan_reports_duplicate_content() -> None:
    plan = plan_changes({}, [_file("wiki/a.md", "same"), _file("wiki/b.md", "same")])

    assert plan.duplicate_groups == [["wiki/a.md", "wiki/b.md"]]
