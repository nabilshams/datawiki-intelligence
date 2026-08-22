# Wiki ingestion operations

## Routine reconciliation

The application fetches the configured repository snapshot, compares normalized file checksums,
and applies added, updated, deleted, and renamed files idempotently. Local development performs
reconciliation during API startup. Production scheduling and webhooks must call a protected
deployment endpoint through an approved Entra-authenticated automation identity; the unauthenticated
local reconciliation endpoint returns `403` outside local mode.

The production schedule is intentionally not enabled in Phase 2 because Entra token validation is
a Phase 7 control. Enabling a workflow before that control exists would either fail every run or
create an unauthenticated write surface. Repository webhooks may trigger the local endpoint during
development; production activation is gated on the authenticated job integration.

## Full rebuild

Use `POST /v1/ingestion/reconcile` with `{"full_rebuild": true}` only in local mode. In deployed
environments, invoke the same ingestion service from the approved authenticated job. A rebuild
reparses every allowed Markdown file and atomically replaces the index after parsing completes.

## Failures and recovery

Network timeouts, connection failures, HTTP 429, and HTTP 5xx responses use bounded exponential
retry. Failed Markdown items retain their prior indexed version when one exists and append a
sanitized entry to the configured dead-letter JSONL file. Correct the source or parser issue and
run reconciliation again; checksum comparison retries the failed item.

## Quality reports

Each report includes change counts, duplicate checksum groups, broken file or section links,
indexed section count, and failed paths. Duplicate and broken-link findings require owner review;
they do not silently modify the authoritative wiki.
