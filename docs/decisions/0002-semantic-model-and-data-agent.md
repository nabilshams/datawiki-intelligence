# ADR 0002: Power BI semantic models and Fabric Data Agent

- Status: Accepted with preview validation gate
- Date: 2026-08-21

## Context

Natural-language analytics must return trusted business metrics while preserving user permissions. Free-form SQL or DAX generation can substitute definitions, bypass curated models, or query inappropriate technical tables.

## Decision

Use an approved AI-ready Power BI semantic model first and Fabric Data Agent second as the conversational execution surface. The execution priority is certified model, promoted model, curated Warehouse, curated Lakehouse, approved KQL/Eventhouse, approved mirrored database, then Fabric IQ where material. A missing approved measure produces clarification, not an invented calculation.

## Consequences

- Semantic model metadata and measure descriptions are CI-validated.
- Every analytical result identifies its approved source, measure, filters, period, and freshness when available.
- Custom SQL is an exception protected by read-only identity, allowlists, one-statement parsing, limits, timeout, cancellation, and audit.
- Data Agent cross-product connections are deployment-gated until their status is validated in the target tenant. The secured API adapter is the fallback.
