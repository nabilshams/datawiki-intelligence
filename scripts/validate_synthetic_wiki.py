import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "samples" / "wiki"
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
DATE_HEADING_PATTERN = re.compile(r"^## \d{4}-\d{2}-\d{2}$")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    content = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    require(
        content.startswith("---\n"),
        f"Concept lacks YAML frontmatter: {path.relative_to(ROOT)}",
    )
    boundary = content.find("\n---\n", 4)
    require(
        boundary >= 0,
        f"Concept has unterminated YAML frontmatter: {path.relative_to(ROOT)}",
    )
    parsed = yaml.safe_load(content[4:boundary]) or {}
    require(
        isinstance(parsed, dict),
        f"Concept frontmatter must be a mapping: {path.relative_to(ROOT)}",
    )
    if not isinstance(parsed, dict):
        raise AssertionError("Frontmatter type guard failed")
    return parsed, content[boundary + 5 :]


def resolve_link(source: Path, target: str) -> Path | None:
    path_part = target.split("#", maxsplit=1)[0]
    if not path_part or path_part.startswith(("http://", "https://", "mailto:", "tel:")):
        return None
    if path_part.startswith("/"):
        resolved = BUNDLE / path_part.removeprefix("/")
    else:
        resolved = source.parent / path_part
    if path_part.endswith("/"):
        resolved /= "index.md"
    return resolved.resolve()


def validate_page(path: Path) -> dict[str, Any]:
    metadata, body = frontmatter(path)
    concept_type = metadata.get("type")
    require(
        isinstance(concept_type, str) and bool(concept_type.strip()),
        f"Concept has no non-empty type: {path.relative_to(ROOT)}",
    )
    require(bool(body.strip()), f"Concept body is empty: {path.relative_to(ROOT)}")
    require(
        metadata.get("classification") == "internal",
        f"Concept access class is invalid: {path}",
    )
    require(
        metadata.get("data_classification") == "synthetic",
        f"Page is not marked as synthetic: {path}",
    )
    require(
        isinstance(metadata.get("content_type"), str),
        f"Synthetic fixture page lacks content_type: {path}",
    )
    return metadata


def validate_index(path: Path, is_root: bool) -> None:
    metadata, body = frontmatter(path)
    require(metadata.get("content_type") == "navigation", f"Index role is invalid: {path}")
    require(bool(metadata.get("wiki_root")) is is_root, f"Index root marker is invalid: {path}")
    require(body.startswith("# "), f"Index must start with a heading: {path}")
    require("* [" in body, f"Index must enumerate concepts: {path}")


def validate_log(path: Path) -> None:
    metadata, body = frontmatter(path)
    require(metadata.get("content_type") == "change_log", f"Log role is invalid: {path}")
    lines = body.lstrip("\n").splitlines()
    require(bool(lines) and lines[0].startswith("# "), f"Log must start with a heading: {path}")
    date_headings = [line for line in lines if line.startswith("## ")]
    require(bool(date_headings), f"Log has no dated entries: {path}")
    require(
        all(DATE_HEADING_PATTERN.fullmatch(line) for line in date_headings),
        f"Invalid log date: {path}",
    )


def validate_links(paths: list[Path]) -> None:
    for path in paths:
        content = path.read_text(encoding="utf-8")
        for target in LINK_PATTERN.findall(content):
            resolved = resolve_link(path, target)
            if resolved is not None:
                require(resolved.exists(), f"Broken link in {path.relative_to(ROOT)}: {target}")


def main() -> None:
    paths = sorted(BUNDLE.rglob("*.md"))
    require(bool(paths), "Synthetic wiki contains no Markdown files")
    indexes = [path for path in paths if path.name == "index.md"]
    logs = [path for path in paths if path.name == "log.md"]
    require(len(paths) == 35, f"Expected 35 synthetic wiki pages, found {len(paths)}")
    require(len(indexes) == 6, f"Expected 6 navigation indexes, found {len(indexes)}")
    require(len(logs) == 1, f"Expected one change log, found {len(logs)}")
    metadata_by_path = {path: validate_page(path) for path in paths}
    for path in indexes:
        validate_index(path, path == BUNDLE / "index.md")
    for path in logs:
        validate_log(path)
    validate_links(paths)
    print(
        {
            "status": "valid",
            "pages": len(paths),
            "knowledge_pages": sum(
                metadata.get("content_type") not in {"navigation", "change_log"}
                for metadata in metadata_by_path.values()
            ),
            "navigation_pages": len(indexes),
            "change_logs": len(logs),
        }
    )


if __name__ == "__main__":
    main()
