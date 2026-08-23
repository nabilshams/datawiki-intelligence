---
type: Microsoft Fabric Lakehouse Table
title: Support Case Fact
description: Synthetic resolved support cases with service and satisfaction attributes.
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

+# Support Case Fact
+
+## Grain
+
+Synthetic resolved support cases with service and satisfaction attributes. The primary key is `case_key`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+| `case_key` | STRING | Primary key. |
| `opened_date` | DATE | Synthetic field. |
| `period_key` | INTEGER | Synthetic field. |
| `customer_key` | STRING | Synthetic field. |
| `subscription_key` | STRING | Synthetic field. |
| `severity` | STRING | Synthetic field. |
| `category` | STRING | Synthetic field. |
| `resolution_hours` | DECIMAL | Synthetic field. |
| `satisfaction_score` | INTEGER | Synthetic field. |
| `case_status` | STRING | Synthetic field. |
| `data_classification` | STRING | Synthetic field. |
+
+## Joins
+
+- `customer_key` joins to [dim_customer](./dim_customer.md) on `customer_key = dim_customer.customer_key`.
- `period_key` joins to [dim_reporting_period](./dim_reporting_period.md) on `period_key = dim_reporting_period.period_key`.
+
+## Governance
+
Every row is classified `synthetic`. Use this table only through approved relationships and
[explicit semantic-model metrics](/metrics/).
