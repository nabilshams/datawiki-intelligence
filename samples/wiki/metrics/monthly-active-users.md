---
type: Metric
title: Monthly Active Users
description: Synthetic monthly active-user observations for Enabled subscriptions.
tags: [fabric, metric, synthetic]
content_type: metric_definition
business_domain: subscriptions
classification: internal
data_classification: synthetic
---

# Monthly Active Users

## Definition

Synthetic monthly active-user observations for Enabled subscriptions.

## Approved semantic measure

Use only `[Monthly Active Users]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_product_usage](/tables/fact_product_usage.md) and filtered through the
linked dimensions. Its display format is whole number.

## Caveats

Trial usage is excluded by the approved semantic measure. Also review the [shared tracking caveats](/caveats/tracking.md).
