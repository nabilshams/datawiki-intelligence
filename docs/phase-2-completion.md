# Phase 2 completion evidence

## Implemented

- `RepositoryProvider`, `GitHubRepositoryProvider`, and `BitbucketRepositoryProvider`.
- HTTPS origin validation, branch/path filtering, bounded concurrency, timeout, and retry.
- CommonMark section parsing, front-matter metadata, internal links, and bounded chunking.
- Commit and checksum manifests with add, update, delete, rename, and full-rebuild planning.
- Atomic local index replacement, index schema migration, dead-letter records, and failed-item retry.
- Duplicate-content and broken file/section-link reporting.
- Deterministic classification allowlist and lexical section retrieval with exact citations.
- Local startup/reconciliation/status API integration and synthetic wiki assets.
- Versioned synthetic retrieval dataset, runner, and measured report.
- Human-reviewed wiki improvement workflow and ingestion operations guidance.

## Measured validation

The versioned `wiki-retrieval-v1.jsonl` dataset contains two synthetic cases. On 2026-08-21,
top-1 source accuracy was measured as `1.0` for those two cases. This is regression evidence for
the local implementation, not a claim about customer content or production retrieval quality.

## Deferred production integration

Foundry IQ and Azure AI Search adapters remain later deployment integrations; the local index
exercises the same knowledge contracts. Production webhook and schedule activation is blocked
until Phase 7 implements and tests Entra token validation for the ingestion endpoint. No insecure
shared secret or unauthenticated production ingestion path was added.
