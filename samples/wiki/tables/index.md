---
type: Navigation
title: Tables
description: Navigation for Tables.
tags: [navigation, synthetic]
content_type: navigation
business_domain: subscriptions
classification: internal
data_classification: synthetic
---
# Tables

* [Customer Dimension](dim_customer.md) - Synthetic customer account attributes for governed analytics filtering.
* [Plan Dimension](dim_plan.md) - Synthetic subscription plan tiers, list prices, and included seats.
* [Reporting Period Dimension](dim_reporting_period.md) - Synthetic closed monthly reporting periods from January 2025 through July 2026.
* [Subscription Snapshot Fact](fact_subscription_snapshot.md) - One synthetic subscription-state row per customer and closed reporting period.
* [Subscription Event Fact](fact_subscription_event.md) - Synthetic subscription lifecycle events including activation, churn, and upgrades.
* [Product Usage Fact](fact_product_usage.md) - Synthetic monthly product consumption for enabled and trial subscriptions.
* [Support Case Fact](fact_support_case.md) - Synthetic resolved support cases with service and satisfaction attributes.
