---
type: Microsoft Fabric Lakehouse Table
title: Reporting Period Dimension
description: Synthetic closed monthly reporting periods from January 2025 through July 2026.
tags: [fabric, table, synthetic]
content_type: table
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

+# Reporting Period Dimension
+
+## Grain
+
+Synthetic closed monthly reporting periods from January 2025 through July 2026. The primary key is `period_key`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+| `period_key` | INTEGER | Primary key. |
| `period_start` | DATE | Synthetic field. |
| `period_end` | DATE | Synthetic field. |
| `period_label` | STRING | Synthetic field. |
| `calendar_year` | INTEGER | Synthetic field. |
| `calendar_quarter` | STRING | Synthetic field. |
| `calendar_month_number` | INTEGER | Synthetic field. |
| `calendar_month_name` | STRING | Synthetic field. |
| `is_closed` | BOOLEAN | Synthetic field. |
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
