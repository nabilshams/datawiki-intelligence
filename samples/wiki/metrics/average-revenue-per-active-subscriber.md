---
type: Metric
title: Average Revenue per Active Subscriber
description: Monthly Recurring Revenue divided by Active Subscribers for the selected reporting period.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Average Revenue per Active Subscriber

## Definition

Monthly Recurring Revenue divided by Active Subscribers for the selected reporting period.

## Approved semantic measure

Use only `[Average Revenue per Active Subscriber]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_subscription_snapshot](/tables/fact_subscription_snapshot.md) and filtered through the
linked dimensions. Its display format is currency.

## Caveats

Undefined when there are no active subscribers. Also review the [shared tracking caveats](/caveats/tracking.md).
