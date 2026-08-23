---
type: Microsoft Fabric Lakehouse Table
title: Product Usage Fact
description: Synthetic monthly product consumption for enabled and trial subscriptions.
tags: [fabric, table, synthetic]
status: draft
generated: { by: process:datawiki-okf-generator, at: 2026-08-23T00:00:00Z }
verified: { by: process:validate-assets, at: 2026-08-23T00:00:00Z }
sources:
  - id: fabric-handoff
    resource: /references/fabric-handoff.md
    title: Synthetic Fabric execution handoff
classification: internal
data_classification: synthetic
---

+# Product Usage Fact
+
+## Grain
+
+Synthetic monthly product consumption for enabled and trial subscriptions. The primary key is `usage_key`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+| `usage_key` | STRING | Primary key. |
| `period_key` | INTEGER | Synthetic field. |
| `customer_key` | STRING | Synthetic field. |
| `subscription_key` | STRING | Synthetic field. |
| `plan_key` | STRING | Synthetic field. |
| `subscription_status` | STRING | Synthetic field. |
| `monthly_active_users` | INTEGER | Synthetic field. |
| `sessions` | INTEGER | Synthetic field. |
| `api_calls` | INTEGER | Synthetic field. |
| `storage_gb` | DECIMAL | Synthetic field. |
| `data_classification` | STRING | Synthetic field. |
+
+## Joins
+
+- `customer_key` joins to [dim_customer](./dim_customer.md) on `customer_key = dim_customer.customer_key`.
- `period_key` joins to [dim_reporting_period](./dim_reporting_period.md) on `period_key = dim_reporting_period.period_key`.
- `plan_key` joins to [dim_plan](./dim_plan.md) on `plan_key = dim_plan.plan_key`.
+
+## Governance
+
Every row is classified `synthetic`. Use this table only through approved relationships and
[explicit semantic-model metrics](/metrics/).
