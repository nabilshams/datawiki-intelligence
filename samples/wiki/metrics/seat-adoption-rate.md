---
type: Metric
title: Seat Adoption Rate
description: Monthly Active Users divided by Active Seats in the selected reporting period.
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

# Seat Adoption Rate

## Definition

Monthly Active Users divided by Active Seats in the selected reporting period.

## Approved semantic measure

Use only `[Seat Adoption Rate]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_product_usage](/tables/fact_product_usage.md) and filtered through the
linked dimensions. Its display format is percentage.

## Caveats

The numerator and denominator are synthetic and period-scoped. Also review the [shared tracking caveats](/caveats/tracking.md).
