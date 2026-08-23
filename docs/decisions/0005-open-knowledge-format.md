# ADR 0005: Open Knowledge Format for DataWiki

- Status: Accepted
- Date: 2026-08-23

## Context

DataWiki is not a conventional prose wiki. It is a portable, version-controlled knowledge bundle
that supplies agents and humans with the metadata, definitions, schemas, joins, caveats,
provenance, trust signals, and lifecycle context surrounding governed data assets.

The initial synthetic sample contained two prose documents. That was sufficient to prove retrieval
and citation mechanics but did not represent the intended product or the graph-shaped relationships
between Fabric datasets, tables, semantic metrics, and operational guidance.

## Decision

Use Open Knowledge Format v0.2 as the DataWiki interchange contract. The bundle lives under
`samples/wiki` for synthetic tests and consists of Markdown concept documents with YAML
frontmatter, bundle and directory indexes, cross-links, and an update log.

Every non-reserved concept must include:

- a non-empty `type`;
- structured generation, verification, provenance, and lifecycle metadata;
- the existing deterministic authorization `classification`;
- a separate `data_classification` value for synthetic fixture labeling;
- a Markdown body with structured definitions, schemas, joins, measures, or caveats.

`index.md` and `log.md` remain navigation and history artifacts. They are validated as part of the
bundle but excluded from answer retrieval and Foundry IQ document indexing.

The synthetic bundle is generated deterministically from the Fabric handoff schema and validated
before ingestion. Foundry IQ preserves concept type, description, tags, status, generation time,
and verifier actors as structured Search fields in addition to exact Git lineage.

## Consequences

- Knowledge paths are stable concept identifiers and normal Markdown links form the knowledge
  graph.
- The same bundle can be read on GitHub, indexed by Foundry IQ, or consumed by another OKF-aware
  tool without a proprietary translation format.
- Structured YAML values must remain JSON-compatible through parsing and index persistence.
- Reserved OKF files must not compete with concepts during answer retrieval.
- Generated content cannot be deployed until it has an authoritative Git commit; local or
  uncommitted content must never be uploaded under fabricated lineage.
- The bundled content remains synthetic and draft until an authorized human reviews and verifies
  customer-specific concepts.
