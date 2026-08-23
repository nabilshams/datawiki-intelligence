---
type: Metric
title: Net Subscriber Change
description: New Subscribers minus Churned Subscribers in the selected reporting period.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Net Subscriber Change

## Definition

New Subscribers minus Churned Subscribers in the selected reporting period.

## Approved semantic measure

Use only `[Net Subscriber Change]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_subscription_event](/tables/fact_subscription_event.md) and filtered through the
linked dimensions. Its display format is whole number.

## Caveats

Event timing can differ from snapshot movement. Also review the [shared tracking caveats](/caveats/tracking.md).
