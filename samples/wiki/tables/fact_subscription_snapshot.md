---
type: Microsoft Fabric Lakehouse Table
title: Subscription Snapshot Fact
description: One synthetic subscription-state row per customer and closed reporting period.
tags: [fabric, table, synthetic]
content_type: table
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

+# Subscription Snapshot Fact
+
+## Grain
+
+One synthetic subscription-state row per customer and closed reporting period. The primary key is `snapshot_key`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+| `snapshot_key` | STRING | Primary key. |
| `period_key` | INTEGER | Synthetic field. |
| `customer_key` | STRING | Synthetic field. |
| `subscription_key` | STRING | Synthetic field. |
| `plan_key` | STRING | Synthetic field. |
| `subscription_status` | STRING | Synthetic field. |
| `monthly_recurring_revenue` | DECIMAL | Synthetic field. |
| `purchased_seats` | INTEGER | Synthetic field. |
| `subscription_age_months` | INTEGER | Synthetic field. |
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
