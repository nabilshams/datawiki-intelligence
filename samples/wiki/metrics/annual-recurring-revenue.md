---
type: Metric
title: Annual Recurring Revenue
description: Synthetic annualized recurring value equal to Monthly Recurring Revenue multiplied by twelve.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Annual Recurring Revenue

## Definition

Synthetic annualized recurring value equal to Monthly Recurring Revenue multiplied by twelve.

## Approved semantic measure

Use only `[Annual Recurring Revenue]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_subscription_snapshot](/tables/fact_subscription_snapshot.md) and filtered through the
linked dimensions. Its display format is currency.

## Caveats

This is an annualized run rate, not a forecast or recognized revenue. Also review the [shared tracking caveats](/caveats/tracking.md).
