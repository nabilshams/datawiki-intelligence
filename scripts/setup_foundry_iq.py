import argparse
import asyncio
import hashlib
import json
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx
from azure.identity import AzureCliCredential

from datawiki_intelligence.config import Settings
from datawiki_intelligence.knowledge.factory import create_repository_provider
from datawiki_intelligence.knowledge.models import RepositoryFile, RepositorySnapshot
from datawiki_intelligence.knowledge.parser import (
    MarkdownSectionParser,
    content_checksum,
)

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


async def _documents(
    source_directory: Path | None,
    repository_url: str,
    commit: str | None,
) -> tuple[str, list[dict[str, Any]]]:
    if source_directory is None:
        settings = Settings(
            environment="test",
            auth_mode="entra",
            knowledge_source_mode="repository",
            repository_provider="github",
            authoritative_repository_url=repository_url,
            repository_branch="main",
            repository_path_filter="samples/wiki/**/*.md",
        )
        snapshot = await create_repository_provider(settings).fetch_snapshot()
    else:
        if commit is None:
            raise ValueError("--commit is required with --source-directory")
        files = []
        resolved_source = source_directory.resolve()
        resolved_working_directory = Path.cwd().resolve()
        for path in sorted(resolved_source.rglob("*.md")):
            relative = path.relative_to(resolved_working_directory).as_posix()
            content = path.read_text(encoding="utf-8")
            files.append(
                RepositoryFile(
                    path=relative,
                    content=content,
                    commit=commit,
                    source_url=f"{repository_url}/blob/{commit}/{relative}",
                    checksum=content_checksum(content),
                )
            )
        snapshot = RepositorySnapshot(
            provider="local-checkout",
            authoritative_repository=repository_url,
            branch="main",
            commit=commit,
            files=files,
        )
    parser = MarkdownSectionParser()
    documents: list[dict[str, Any]] = []
    for source in snapshot.files:
        sections = parser.parse(source, snapshot)
        if sections and sections[0].content_type in {"navigation", "change_log"}:
            continue
        for section in sections:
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
                    "business_domain": section.business_domain,
                    "content_type": section.content_type,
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
    if not response.content:
        return {}
    result: dict[str, Any] = response.json()
    return result


def _existing_document_keys(client: httpx.Client) -> set[str]:
    response = _request(
        client,
        "POST",
        f"/indexes/{INDEX_NAME}/docs/search?api-version={SEARCH_API_VERSION}",
        {"search": "*", "select": "id", "top": 1000},
    )
    return {
        item["id"]
        for item in response.get("value", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--search-endpoint", required=True)
    parser.add_argument("--source-directory", type=Path)
    parser.add_argument(
        "--repository-url",
        default="https://github.com/nabilshams/datawiki-intelligence",
    )
    parser.add_argument("--commit")
    parser.add_argument("--report", type=Path, default=Path("artifacts/foundry-iq-setup.json"))
    args = parser.parse_args()

    commit, documents = asyncio.run(
        _documents(args.source_directory, args.repository_url.rstrip("/"), args.commit)
    )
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
                    {"name": "business_domain", "type": "Edm.String", "filterable": True},
                    {"name": "content_type", "type": "Edm.String", "filterable": True},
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
        current_keys = {document["id"] for document in documents}
        stale_keys = _existing_document_keys(client) - current_keys
        upload_actions = documents + [
            {"@search.action": "delete", "id": key} for key in sorted(stale_keys)
        ]
        upload = _request(
            client,
            "POST",
            f"/indexes/{INDEX_NAME}/docs/index?api-version={SEARCH_API_VERSION}",
            {"value": upload_actions},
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
                        {"name": "business_domain"},
                        {"name": "content_type"},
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
        "deleted_stale_documents": len(stale_keys),
        "index": index.get("name", INDEX_NAME),
        "knowledge_source": source.get("name", KNOWLEDGE_SOURCE_NAME),
        "knowledge_base": knowledge_base.get("name", KNOWLEDGE_BASE_NAME),
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
