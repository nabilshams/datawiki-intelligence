import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "samples" / "wiki"
RESERVED = {"index.md", "log.md"}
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


def timestamp_is_valid(value: object) -> bool:
    if isinstance(value, datetime):
        return value.tzinfo is not None
    if isinstance(value, date):
        return False
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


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


def validate_concept(path: Path) -> None:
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
        f"Concept is not marked as synthetic: {path}",
    )
    require(metadata.get("status") in {"draft", "stable", "deprecated"}, f"Invalid status: {path}")
    generated = metadata.get("generated")
    require(isinstance(generated, dict), f"Concept lacks generated metadata: {path}")
    if not isinstance(generated, dict):
        raise AssertionError("Generated metadata type guard failed")
    require(isinstance(generated.get("by"), str), f"Concept generator actor is invalid: {path}")
    require(timestamp_is_valid(generated.get("at")), f"Concept generated.at is invalid: {path}")
    verified = metadata.get("verified")
    require(isinstance(verified, dict | list), f"Concept verification is invalid: {path}")
    sources = metadata.get("sources")
    require(
        isinstance(sources, list) and bool(sources), f"Concept lacks provenance sources: {path}"
    )
    if not isinstance(sources, list):
        raise AssertionError("Sources metadata type guard failed")
    for source in sources:
        require(
            isinstance(source, dict) and isinstance(source.get("resource"), str),
            f"Concept source lacks resource: {path}",
        )


def validate_index(path: Path, is_root: bool) -> None:
    content = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if is_root:
        metadata, body = frontmatter(path)
        require(metadata == {"okf_version": "0.2"}, "Root index must declare only OKF v0.2")
    else:
        require(not content.startswith("---\n"), f"Subdirectory index has frontmatter: {path}")
        body = content
    require(body.startswith("# "), f"Index must start with a heading: {path}")
    require("* [" in body, f"Index must enumerate concepts: {path}")


def validate_log(path: Path) -> None:
    lines = path.read_text(encoding="utf-8").replace("\r\n", "\n").splitlines()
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
    require(bool(paths), "OKF bundle contains no Markdown files")
    concepts = [path for path in paths if path.name not in RESERVED]
    indexes = [path for path in paths if path.name == "index.md"]
    logs = [path for path in paths if path.name == "log.md"]
    require(len(concepts) == 28, f"Expected 28 OKF concepts, found {len(concepts)}")
    require(len(indexes) == 6, f"Expected 6 OKF indexes, found {len(indexes)}")
    require(len(logs) == 1, f"Expected one OKF log, found {len(logs)}")
    for path in concepts:
        validate_concept(path)
    for path in indexes:
        validate_index(path, path == BUNDLE / "index.md")
    for path in logs:
        validate_log(path)
    validate_links(paths)
    print(
        {
            "status": "valid",
            "okf_version": "0.2",
            "concepts": len(concepts),
            "indexes": len(indexes),
            "logs": len(logs),
        }
    )


if __name__ == "__main__":
    main()
