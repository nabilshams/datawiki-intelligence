---
type: Metric
title: Active Subscribers
description: Distinct synthetic customer records with an Enabled subscription in the selected reporting-period snapshot.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Active Subscribers

## Definition

Distinct synthetic customer records with an Enabled subscription in the selected reporting-period snapshot.

## Approved semantic measure

Use only `[Active Subscribers]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_subscription_snapshot](/tables/fact_subscription_snapshot.md) and filtered through the
linked dimensions. Its display format is whole number.

## Caveats

Trial, Disabled, and Cancelled subscriptions are excluded. Also review the [shared tracking caveats](/caveats/tracking.md).
