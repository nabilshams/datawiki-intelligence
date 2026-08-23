# ADR 0005: Customer wiki as the data knowledge layer

- Status: Accepted
- Date: 2026-08-23

## Context

Customers use their existing wiki as a version-controlled knowledge layer surrounding governed
data assets. It can contain metric definitions, schemas, joins, caveats, ownership, lineage,
runbooks, examples, and operational guidance in whatever Markdown organization the customer has
already adopted.

The initial synthetic sample contained two prose documents. That was sufficient to prove retrieval
and citation mechanics but did not represent the intended product or the graph-shaped relationships
between Fabric datasets, tables, semantic metrics, and operational guidance.

## Decision

Ingest the customer's existing Markdown wiki without requiring conversion to Open Knowledge Format
or any other prescribed taxonomy, directory layout, filename convention, or frontmatter schema.

The ingestion boundary accepts plain Markdown and preserves arbitrary YAML frontmatter when it is
present. Known fields such as authorization classification, content type, business domain, title,
description, and tags improve filtering and retrieval but remain optional unless an environment's
governance policy explicitly requires them.

Normal Markdown links form useful relationships between pages. Bundle-root links are supported
when a page is explicitly marked `wiki_root: true`. Navigation and history pages are excluded from
answer retrieval only when they declare `content_type: navigation` or `content_type: change_log`;
their filenames alone have no special meaning.

The rich synthetic wiki under `samples/wiki` demonstrates the customer's knowledge pattern and is
generated deterministically from the Fabric handoff schema. Its metadata conventions are fixture
choices, not customer onboarding requirements.

## Consequences

- Customer repository paths and Git commits remain the authoritative source identity.
- Plain Markdown pages without frontmatter remain valid and searchable.
- Structured YAML values are preserved as JSON-compatible metadata when supplied.
- Customer navigation and history pages remain searchable unless explicitly labeled otherwise.
- Data definitions from the wiki provide context; measured values still come from approved Fabric
  semantic-model measures or the Fabric Data Agent.
- Generated content cannot be deployed until it has an authoritative Git commit; local or
  uncommitted content must never be uploaded under fabricated lineage.
- Open Knowledge Format may be supported as one compatible producer format, but it is not required.
