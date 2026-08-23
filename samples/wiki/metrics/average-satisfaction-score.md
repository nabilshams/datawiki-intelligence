---
type: Metric
title: Average Satisfaction Score
description: Average synthetic satisfaction score for support cases in the selected reporting period.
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

# Average Satisfaction Score

## Definition

Average synthetic satisfaction score for support cases in the selected reporting period.

## Approved semantic measure

Use only `[Average Satisfaction Score]` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [fact_support_case](/tables/fact_support_case.md) and filtered through the
linked dimensions. Its display format is two decimals.

## Caveats

The fixture does not model survey response bias. Also review the [shared tracking caveats](/caveats/tracking.md).
