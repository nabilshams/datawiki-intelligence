---
type: Microsoft Fabric Lakehouse Table
title: Customer Dimension
description: Synthetic customer account attributes for governed analytics filtering.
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

+# Customer Dimension
+
+## Grain
+
+Synthetic customer account attributes for governed analytics filtering. The primary key is `customer_key`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+| `customer_key` | STRING | Primary key. |
| `customer_name` | STRING | Synthetic field. |
| `segment` | STRING | Synthetic field. |
| `industry` | STRING | Synthetic field. |
| `region` | STRING | Synthetic field. |
| `country` | STRING | Synthetic field. |
| `acquisition_channel` | STRING | Synthetic field. |
| `signup_date` | DATE | Synthetic field. |
| `discount_percent` | INTEGER | Synthetic field. |
| `account_team` | STRING | Synthetic field. |
| `data_classification` | STRING | Synthetic field. |
+
+## Joins
+
+This dimension is reached from fact-table foreign keys.
+
+## Governance
+
Every row is classified `synthetic`. Use this table only through approved relationships and
[explicit semantic-model metrics](/metrics/).
