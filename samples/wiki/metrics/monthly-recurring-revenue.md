---
type: Metric
title: Monthly Recurring Revenue
description: Synthetic recurring monthly value for Enabled subscriptions in the selected reporting-period snapshot.
tags: [fabric, metric, synthetic]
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

# Monthly Recurring Revenue

## Definition

Synthetic recurring monthly value for Enabled subscriptions in the selected reporting-period snapshot.

## Approved semantic measure

Use only `[Monthly Recurring Revenue]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_subscription_snapshot](/tables/fact_subscription_snapshot.md) and filtered through the
linked dimensions. Its display format is currency.

## Caveats

This synthetic contracted value is not recognized revenue. Also review the [shared tracking caveats](/caveats/tracking.md).
