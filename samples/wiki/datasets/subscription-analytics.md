---
type: Microsoft Fabric Lakehouse Dataset
title: Synthetic Subscription Analytics
description: Comprehensive synthetic SaaS analytics dataset for DataWiki integration testing.
tags: [fabric, dataset, subscriptions, synthetic]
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

# Synthetic Subscription Analytics

## Scope

The dataset contains 300 synthetic customers, four plans, 19 closed monthly periods, subscription
snapshots and lifecycle events, product usage, and support cases.

## Tables

- [Customer Dimension](/tables/dim_customer.md) - Synthetic customer account attributes for governed analytics filtering.
- [Plan Dimension](/tables/dim_plan.md) - Synthetic subscription plan tiers, list prices, and included seats.
- [Reporting Period Dimension](/tables/dim_reporting_period.md) - Synthetic closed monthly reporting periods from January 2025 through July 2026.
- [Subscription Snapshot Fact](/tables/fact_subscription_snapshot.md) - One synthetic subscription-state row per customer and closed reporting period.
- [Subscription Event Fact](/tables/fact_subscription_event.md) - Synthetic subscription lifecycle events including activation, churn, and upgrades.
- [Product Usage Fact](/tables/fact_product_usage.md) - Synthetic monthly product consumption for enabled and trial subscriptions.
- [Support Case Fact](/tables/fact_support_case.md) - Synthetic resolved support cases with service and satisfaction attributes.

## Metrics

Use only the [approved explicit metrics](/metrics/).
