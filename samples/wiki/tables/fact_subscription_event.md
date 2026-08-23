---
type: Microsoft Fabric Lakehouse Table
title: Subscription Event Fact
description: Synthetic subscription lifecycle events including activation, churn, and upgrades.
tags: [fabric, table, synthetic]
content_type: table
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

+# Subscription Event Fact
+
+## Grain
+
+Synthetic subscription lifecycle events including activation, churn, and upgrades. The primary key is `event_key`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+| `event_key` | STRING | Primary key. |
| `event_date` | DATE | Synthetic field. |
| `period_key` | INTEGER | Synthetic field. |
| `customer_key` | STRING | Synthetic field. |
| `subscription_key` | STRING | Synthetic field. |
| `plan_key` | STRING | Synthetic field. |
| `event_type` | STRING | Synthetic field. |
| `mrr_change` | DECIMAL | Synthetic field. |
| `event_reason` | STRING | Synthetic field. |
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
