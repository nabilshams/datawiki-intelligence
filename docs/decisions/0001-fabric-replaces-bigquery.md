# ADR 0001: Fabric replaces BigQuery

- Status: Accepted
- Date: 2026-08-21

## Context

The target enterprise analytics platform is Microsoft Fabric. The assistant must enforce existing business semantics, identity, governance, and reporting controls without a Google BigQuery runtime dependency.

## Decision

OneLake and approved Fabric data products are the structured-data platform. Power BI semantic models are the primary business contract; Fabric Data Agent is the preferred conversational analytics interface. Lakehouse, Warehouse, SQL analytics endpoint, KQL/Eventhouse, mirrored database, and ontology access are allowed only through approved adapters and allowlists.

## Consequences

- BigQuery clients and credentials are prohibited runtime dependencies.
- Existing transformations must be migrated or redesigned as Fabric notebooks, pipelines, SQL, or semantic logic.
- Migration requires reconciliation tests before a metric is certified.
- Fabric capacity, permissions, deployment automation, and operational ownership become explicit prerequisites.
