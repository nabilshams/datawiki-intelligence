---
type: Metric
title: Churned Subscribers
description: Distinct customers with a Cancelled lifecycle event in the selected reporting period.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Churned Subscribers

## Definition

Distinct customers with a Cancelled lifecycle event in the selected reporting period.

## Approved semantic measure

Use only `[Churned Subscribers]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_subscription_event](/tables/fact_subscription_event.md) and filtered through the
linked dimensions. Its display format is whole number.

## Caveats

Disabled subscriptions are not counted as churned. Also review the [shared tracking caveats](/caveats/tracking.md).
