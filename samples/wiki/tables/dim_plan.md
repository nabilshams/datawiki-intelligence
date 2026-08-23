---
type: Microsoft Fabric Lakehouse Table
title: Plan Dimension
description: Synthetic subscription plan tiers, list prices, and included seats.
tags: [fabric, table, synthetic]
content_type: table
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

+# Plan Dimension
+
+## Grain
+
+Synthetic subscription plan tiers, list prices, and included seats. The primary key is `plan_key`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+| `plan_key` | STRING | Primary key. |
| `plan_name` | STRING | Synthetic field. |
| `plan_tier` | INTEGER | Synthetic field. |
| `list_monthly_price` | DECIMAL | Synthetic field. |
| `included_seats` | INTEGER | Synthetic field. |
| `billing_frequency` | STRING | Synthetic field. |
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
