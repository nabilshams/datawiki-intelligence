---
type: Metric
title: Active Seats
description: Purchased seats attached to Enabled subscriptions in the selected reporting-period snapshot.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Active Seats

## Definition

Purchased seats attached to Enabled subscriptions in the selected reporting-period snapshot.

## Approved semantic measure

Use only `[Active Seats]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_subscription_snapshot](/tables/fact_subscription_snapshot.md) and filtered through the
linked dimensions. Its display format is whole number.

## Caveats

Purchased seats are capacity, not evidence of user activity. Also review the [shared tracking caveats](/caveats/tracking.md).
