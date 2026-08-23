# Phase 2 completion evidence

## Implemented

- `RepositoryProvider`, `GitHubRepositoryProvider`, and `BitbucketRepositoryProvider`.
- HTTPS origin validation, branch/path filtering, bounded concurrency, timeout, and retry.
- CommonMark section parsing, front-matter metadata, internal links, and bounded chunking.
- Customer-defined Markdown organization, optional structured frontmatter, explicitly labeled
	navigation/history roles, and optional wiki-root links.
- Commit and checksum manifests with add, update, delete, rename, and full-rebuild planning.
- Atomic local index replacement, index schema migration, dead-letter records, and failed-item retry.
- Duplicate-content and broken file/section-link reporting.
- Deterministic classification allowlist and lexical section retrieval with exact citations.
- Local startup/reconciliation/status API integration and synthetic wiki assets.
- Versioned synthetic retrieval dataset, runner, and measured report.
- Human-reviewed wiki improvement workflow and ingestion operations guidance.

## Measured validation

The generated synthetic customer-style wiki contains 28 searchable knowledge pages, six
navigation pages, one change log, and 112 parsed sections, with zero broken internal links or
failed items. The versioned
`wiki-retrieval-v1.jsonl` dataset contains 12 synthetic cases across definitions, datasets,
schemas, joins, metrics, and caveats. On 2026-08-23, top-1 source accuracy was measured as `1.0`.
This is regression evidence for the local implementation, not a claim about customer content or
production retrieval quality.

## Deferred production integration

The Foundry IQ and Azure AI Search test path is deployed with exact Git lineage. Future customer
wiki snapshots must be committed and pushed before re-indexing. Production webhook and schedule
activation remains blocked until Phase 7 implements and tests Entra token validation. No insecure
shared secret or unauthenticated production ingestion path was added.
