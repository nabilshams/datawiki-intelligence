import argparse
import asyncio
import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import quote

import httpx
from azure.identity import AzureCliCredential

from datawiki_intelligence.config import Settings
from datawiki_intelligence.knowledge.factory import create_repository_provider
from datawiki_intelligence.knowledge.parser import MarkdownSectionParser

SEARCH_SCOPE = "https://search.azure.com/.default"
SEARCH_API_VERSION = "2026-04-01"
INDEX_NAME = "datawiki-wiki"
KNOWLEDGE_SOURCE_NAME = "datawiki-wiki-source"
KNOWLEDGE_BASE_NAME = "datawiki-knowledge-base"


def _metadata_string(metadata: dict[str, Any], name: str) -> str | None:
    value = metadata.get(name)
    return value if isinstance(value, str) else None


def _metadata_strings(metadata: dict[str, Any], name: str) -> list[str]:
    value = metadata.get(name)
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _generated_at(metadata: dict[str, Any]) -> str | None:
    generated = metadata.get("generated")
    if not isinstance(generated, dict):
        return None
    value = generated.get("at")
    return value if isinstance(value, str) else None


def _verified_by(metadata: dict[str, Any]) -> list[str]:
    verified = metadata.get("verified")
    entries = verified if isinstance(verified, list) else [verified]
    return [
        actor
        for entry in entries
        if isinstance(entry, dict) and isinstance((actor := entry.get("by")), str)
    ]


def _headers(credential: AzureCliCredential) -> dict[str, str]:
    token = credential.get_token(SEARCH_SCOPE)
    return {
        "Authorization": f"Bearer {token.token}",
        "Content-Type": "application/json",
    }


async def _documents() -> tuple[str, list[dict[str, Any]]]:
    settings = Settings(
        environment="test",
        auth_mode="entra",
        knowledge_source_mode="repository",
        repository_provider="github",
        authoritative_repository_url="https://github.com/nabilshams/datawiki-intelligence",
        repository_branch="main",
        repository_path_filter="samples/wiki/**/*.md",
    )
    snapshot = await create_repository_provider(settings).fetch_snapshot()
    parser = MarkdownSectionParser()
    documents: list[dict[str, Any]] = []
    for source in snapshot.files:
        if PurePosixPath(source.path).name in {"index.md", "log.md"}:
            continue
        for section in parser.parse(source, snapshot):
            key = hashlib.sha256(
                f"{section.source_path}:{section.heading}:{section.chunk_index}".encode()
            ).hexdigest()
            documents.append(
                {
                    "@search.action": "mergeOrUpload",
                    "id": key,
                    "content": section.content,
                    "title": section.document_title,
                    "heading": section.heading,
                    "source_path": section.source_path,
                    "source_url": str(section.source_url),
                    "repository": section.authoritative_repository,
                    "commit": section.commit,
                    "classification": section.classification,
                    "concept_type": _metadata_string(section.metadata, "type"),
                    "description": _metadata_string(section.metadata, "description"),
                    "tags": _metadata_strings(section.metadata, "tags"),
                    "status": _metadata_string(section.metadata, "status"),
                    "generated_at": _generated_at(section.metadata),
                    "verified_by": _verified_by(section.metadata),
                    "chunk_index": section.chunk_index,
                }
            )
    return snapshot.commit, documents


def _request(
    client: httpx.Client,
    method: str,
    path: str,
    body: dict[str, Any],
) -> dict[str, Any]:
    response = client.request(method, path, json=body)
    response.raise_for_status()
    result: dict[str, Any] = response.json()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--search-endpoint", required=True)
    parser.add_argument("--report", type=Path, default=Path("artifacts/foundry-iq-setup.json"))
    args = parser.parse_args()

    commit, documents = asyncio.run(_documents())
    credential = AzureCliCredential()
    with httpx.Client(
        base_url=args.search_endpoint.rstrip("/"),
        headers=_headers(credential),
        timeout=120.0,
    ) as client:
        index = _request(
            client,
            "PUT",
            f"/indexes/{INDEX_NAME}?api-version={SEARCH_API_VERSION}",
            {
                "name": INDEX_NAME,
                "fields": [
                    {"name": "id", "type": "Edm.String", "key": True, "filterable": True},
                    {"name": "content", "type": "Edm.String", "searchable": True},
                    {"name": "title", "type": "Edm.String", "searchable": True},
                    {"name": "heading", "type": "Edm.String", "searchable": True},
                    {"name": "source_path", "type": "Edm.String", "filterable": True},
                    {"name": "source_url", "type": "Edm.String", "filterable": True},
                    {"name": "repository", "type": "Edm.String", "filterable": True},
                    {"name": "commit", "type": "Edm.String", "filterable": True},
                    {"name": "classification", "type": "Edm.String", "filterable": True},
                    {"name": "concept_type", "type": "Edm.String", "filterable": True},
                    {"name": "description", "type": "Edm.String", "searchable": True},
                    {
                        "name": "tags",
                        "type": "Collection(Edm.String)",
                        "searchable": True,
                        "filterable": True,
                    },
                    {"name": "status", "type": "Edm.String", "filterable": True},
                    {"name": "generated_at", "type": "Edm.DateTimeOffset", "filterable": True},
                    {
                        "name": "verified_by",
                        "type": "Collection(Edm.String)",
                        "filterable": True,
                    },
                    {"name": "chunk_index", "type": "Edm.Int32", "filterable": True},
                ],
                "semantic": {
                    "defaultConfiguration": "datawiki-semantic",
                    "configurations": [
                        {
                            "name": "datawiki-semantic",
                            "prioritizedFields": {
                                "titleField": {"fieldName": "title"},
                                "prioritizedContentFields": [{"fieldName": "content"}],
                                "prioritizedKeywordsFields": [
                                    {"fieldName": "heading"},
                                    {"fieldName": "tags"},
                                ],
                            },
                        }
                    ],
                },
            },
        )
        upload = _request(
            client,
            "POST",
            f"/indexes/{INDEX_NAME}/docs/index?api-version={SEARCH_API_VERSION}",
            {"value": documents},
        )
        source = _request(
            client,
            "PUT",
            f"/knowledgesources('{quote(KNOWLEDGE_SOURCE_NAME)}')?api-version={SEARCH_API_VERSION}",
            {
                "name": KNOWLEDGE_SOURCE_NAME,
                "kind": "searchIndex",
                "description": f"One-time DataWiki snapshot at Git commit {commit}.",
                "searchIndexParameters": {
                    "searchIndexName": INDEX_NAME,
                    "semanticConfigurationName": "datawiki-semantic",
                    "searchFields": [{"name": "content"}, {"name": "heading"}],
                    "sourceDataFields": [
                        {"name": "title"},
                        {"name": "heading"},
                        {"name": "source_path"},
                        {"name": "source_url"},
                        {"name": "repository"},
                        {"name": "commit"},
                        {"name": "classification"},
                        {"name": "concept_type"},
                        {"name": "description"},
                        {"name": "tags"},
                        {"name": "status"},
                        {"name": "generated_at"},
                        {"name": "verified_by"},
                    ],
                },
            },
        )
        knowledge_base = _request(
            client,
            "PUT",
            f"/knowledgebases('{quote(KNOWLEDGE_BASE_NAME)}')?api-version={SEARCH_API_VERSION}",
            {
                "name": KNOWLEDGE_BASE_NAME,
                "description": f"DataWiki curated wiki snapshot at Git commit {commit}.",
                "knowledgeSources": [{"name": KNOWLEDGE_SOURCE_NAME}],
            },
        )

    failed = [item for item in upload.get("value", []) if not item.get("status")]
    if failed:
        raise RuntimeError(f"{len(failed)} search documents failed to upload")
    report = {
        "commit": commit,
        "documents": len(documents),
        "index": index["name"],
        "knowledge_source": source["name"],
        "knowledge_base": knowledge_base["name"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
