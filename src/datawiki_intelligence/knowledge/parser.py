import hashlib
from pathlib import PurePosixPath

import yaml
from markdown_it import MarkdownIt
from markdown_it.token import Token

from datawiki_intelligence.knowledge.chunking import chunk_markdown
from datawiki_intelligence.knowledge.models import (
    KnowledgeSection,
    MarkdownLink,
    RepositoryFile,
    RepositorySnapshot,
)


def content_checksum(content: str) -> str:
    normalized = content.replace("\r\n", "\n").strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


class MarkdownSectionParser:
    def __init__(self) -> None:
        self._markdown = MarkdownIt("commonmark")

    def parse(
        self,
        source: RepositoryFile,
        snapshot: RepositorySnapshot,
    ) -> list[KnowledgeSection]:
        markdown, metadata = _front_matter(source.content)
        tokens = self._markdown.parse(markdown)
        headings = self._headings(tokens)
        title = next((text for level, text, _ in headings if level == 1), source.path)
        boundaries = [(level, text, line) for level, text, line in headings]
        if not boundaries:
            boundaries = [(1, title, 0)]

        lines = markdown.replace("\r\n", "\n").splitlines()
        sections: list[KnowledgeSection] = []
        heading_stack: list[tuple[int, str]] = []
        for index, (level, heading, start_line) in enumerate(boundaries):
            end_line = boundaries[index + 1][2] if index + 1 < len(boundaries) else len(lines)
            heading_stack = [item for item in heading_stack if item[0] < level]
            heading_stack.append((level, heading))
            content = "\n".join(lines[start_line + 1 : end_line]).strip()
            chunks = chunk_markdown(content)
            for chunk_index, chunk in enumerate(chunks):
                links = self._links(self._markdown.parse(chunk), source.path)
                sections.append(
                    KnowledgeSection(
                        source_path=source.path,
                        document_title=title,
                        heading=heading,
                        heading_path=[item[1] for item in heading_stack],
                        content=chunk,
                        chunk_index=chunk_index,
                        chunk_count=len(chunks),
                        links=links,
                        commit=source.commit,
                        source_url=source.source_url,
                        checksum=content_checksum(chunk),
                        authoritative_repository=snapshot.authoritative_repository,
                        mirror_repository=snapshot.mirror_repository,
                        branch=snapshot.branch,
                        business_domain=metadata.get("business_domain"),
                        content_type=metadata.get("content_type", "wiki"),
                        classification=metadata.get("classification", "internal"),
                        sensitivity=metadata.get("sensitivity"),
                        metadata=metadata,
                    )
                )
        return sections

    @staticmethod
    def _headings(tokens: list[Token]) -> list[tuple[int, str, int]]:
        headings: list[tuple[int, str, int]] = []
        for index, token in enumerate(tokens):
            if token.type != "heading_open" or token.map is None:
                continue
            inline = tokens[index + 1]
            headings.append((int(token.tag[1]), inline.content.strip(), token.map[0]))
        return headings

    @staticmethod
    def _links(tokens: list[Token], source_path: str) -> list[MarkdownLink]:
        links: list[MarkdownLink] = []
        for token in tokens:
            if token.type != "inline" or token.children is None:
                continue
            children = token.children
            for index, child in enumerate(children):
                if child.type != "link_open":
                    continue
                target = str(child.attrGet("href") or "")
                label = children[index + 1].content if index + 1 < len(children) else target
                links.append(
                    MarkdownLink(
                        text=label,
                        target=target,
                        is_internal=_is_internal_link(target, source_path),
                    )
                )
        return links


def resolve_internal_link(source_path: str, target: str) -> str | None:
    path_part = target.split("#", maxsplit=1)[0]
    if not path_part:
        return source_path
    if not _is_internal_link(target, source_path):
        return None
    resolved = PurePosixPath(source_path).parent.joinpath(path_part)
    parts: list[str] = []
    for part in resolved.parts:
        if part == "..":
            if parts:
                parts.pop()
        elif part not in {"", "."}:
            parts.append(part)
    return "/".join(parts)


def _is_internal_link(target: str, source_path: str) -> bool:
    del source_path
    lowered = target.lower()
    return not lowered.startswith(("http://", "https://", "mailto:", "tel:"))


def _front_matter(content: str) -> tuple[str, dict[str, str]]:
    normalized = content.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        return normalized, {}
    boundary = normalized.find("\n---\n", 4)
    if boundary < 0:
        raise ValueError("Markdown front matter is not terminated")
    parsed = yaml.safe_load(normalized[4:boundary]) or {}
    if not isinstance(parsed, dict):
        raise ValueError("Markdown front matter must be a mapping")
    metadata = {str(key): str(value) for key, value in parsed.items() if value is not None}
    return normalized[boundary + 5 :], metadata
