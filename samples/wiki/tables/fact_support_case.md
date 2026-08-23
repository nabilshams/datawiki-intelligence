---
type: Microsoft Fabric Lakehouse Table
title: Support Case Fact
description: Synthetic resolved support cases with service and satisfaction attributes.
tags: [fabric, table, synthetic]
content_type: table
business_domain: subscriptions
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
