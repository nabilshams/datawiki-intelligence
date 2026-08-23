# ruff: noqa: E501
import csv
import shutil
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "samples" / "wiki"
DATA = ROOT / "fabric" / "handoff" / "data"


@dataclass(frozen=True)
class TableConcept:
    title: str
    description: str
    key: str
    joins: tuple[tuple[str, str, str], ...]


@dataclass(frozen=True)
class MetricConcept:
    slug: str
    title: str
    definition: str
    measure: str
    table: str
    format: str
    caveat: str


TABLES = {
    "dim_customer": TableConcept(
        "Customer Dimension",
        "Synthetic customer account attributes for governed analytics filtering.",
        "customer_key",
        (),
    ),
    "dim_plan": TableConcept(
        "Plan Dimension",
        "Synthetic subscription plan tiers, list prices, and included seats.",
        "plan_key",
        (),
    ),
    "dim_reporting_period": TableConcept(
        "Reporting Period Dimension",
        "Synthetic closed monthly reporting periods from January 2025 through July 2026.",
        "period_key",
        (),
    ),
    "fact_subscription_snapshot": TableConcept(
        "Subscription Snapshot Fact",
        "One synthetic subscription-state row per customer and closed reporting period.",
        "snapshot_key",
        (
            ("customer_key", "dim_customer", "customer_key"),
            ("period_key", "dim_reporting_period", "period_key"),
            ("plan_key", "dim_plan", "plan_key"),
        ),
    ),
    "fact_subscription_event": TableConcept(
        "Subscription Event Fact",
        "Synthetic subscription lifecycle events including activation, churn, and upgrades.",
        "event_key",
        (
            ("customer_key", "dim_customer", "customer_key"),
            ("period_key", "dim_reporting_period", "period_key"),
            ("plan_key", "dim_plan", "plan_key"),
        ),
    ),
    "fact_product_usage": TableConcept(
        "Product Usage Fact",
        "Synthetic monthly product consumption for enabled and trial subscriptions.",
        "usage_key",
        (
            ("customer_key", "dim_customer", "customer_key"),
            ("period_key", "dim_reporting_period", "period_key"),
            ("plan_key", "dim_plan", "plan_key"),
        ),
    ),
    "fact_support_case": TableConcept(
        "Support Case Fact",
        "Synthetic resolved support cases with service and satisfaction attributes.",
        "case_key",
        (
            ("customer_key", "dim_customer", "customer_key"),
            ("period_key", "dim_reporting_period", "period_key"),
        ),
    ),
}

METRICS = (
    MetricConcept(
        "active-subscriber",
        "Active Subscribers",
        "Distinct synthetic customer records with an Enabled subscription in the selected reporting-period snapshot.",
        "[Active Subscribers]",
        "fact_subscription_snapshot",
        "whole number",
        "Trial, Disabled, and Cancelled subscriptions are excluded.",
    ),
    MetricConcept(
        "trial-subscribers",
        "Trial Subscribers",
        "Distinct synthetic customer records with a Trial subscription in the selected reporting-period snapshot.",
        "[Trial Subscribers]",
        "fact_subscription_snapshot",
        "whole number",
        "Enabled, Disabled, and Cancelled subscriptions are excluded.",
    ),
    MetricConcept(
        "monthly-recurring-revenue",
        "Monthly Recurring Revenue",
        "Synthetic recurring monthly value for Enabled subscriptions in the selected reporting-period snapshot.",
        "[Monthly Recurring Revenue]",
        "fact_subscription_snapshot",
        "currency",
        "This synthetic contracted value is not recognized revenue.",
    ),
    MetricConcept(
        "annual-recurring-revenue",
        "Annual Recurring Revenue",
        "Synthetic annualized recurring value equal to Monthly Recurring Revenue multiplied by twelve.",
        "[Annual Recurring Revenue]",
        "fact_subscription_snapshot",
        "currency",
        "This is an annualized run rate, not a forecast or recognized revenue.",
    ),
    MetricConcept(
        "active-seats",
        "Active Seats",
        "Purchased seats attached to Enabled subscriptions in the selected reporting-period snapshot.",
        "[Active Seats]",
        "fact_subscription_snapshot",
        "whole number",
        "Purchased seats are capacity, not evidence of user activity.",
    ),
    MetricConcept(
        "average-revenue-per-active-subscriber",
        "Average Revenue per Active Subscriber",
        "Monthly Recurring Revenue divided by Active Subscribers for the selected reporting period.",
        "[Average Revenue per Active Subscriber]",
        "fact_subscription_snapshot",
        "currency",
        "Undefined when there are no active subscribers.",
    ),
    MetricConcept(
        "new-subscribers",
        "New Subscribers",
        "Distinct customers with Activated or Reactivated lifecycle events in the selected reporting period.",
        "[New Subscribers]",
        "fact_subscription_event",
        "whole number",
        "This event measure is not the change between two snapshot totals.",
    ),
    MetricConcept(
        "churned-subscribers",
        "Churned Subscribers",
        "Distinct customers with a Cancelled lifecycle event in the selected reporting period.",
        "[Churned Subscribers]",
        "fact_subscription_event",
        "whole number",
        "Disabled subscriptions are not counted as churned.",
    ),
    MetricConcept(
        "net-subscriber-change",
        "Net Subscriber Change",
        "New Subscribers minus Churned Subscribers in the selected reporting period.",
        "[Net Subscriber Change]",
        "fact_subscription_event",
        "whole number",
        "Event timing can differ from snapshot movement.",
    ),
    MetricConcept(
        "monthly-active-users",
        "Monthly Active Users",
        "Synthetic monthly active-user observations for Enabled subscriptions.",
        "[Monthly Active Users]",
        "fact_product_usage",
        "whole number",
        "Trial usage is excluded by the approved semantic measure.",
    ),
    MetricConcept(
        "sessions",
        "Sessions",
        "Synthetic product sessions generated by Enabled subscriptions in the selected reporting period.",
        "[Sessions]",
        "fact_product_usage",
        "whole number",
        "Sessions measure activity volume, not business outcomes.",
    ),
    MetricConcept(
        "api-calls",
        "API Calls",
        "Synthetic API calls generated by Enabled subscriptions in the selected reporting period.",
        "[API Calls]",
        "fact_product_usage",
        "whole number",
        "API calls are not unique users or sessions.",
    ),
    MetricConcept(
        "storage-gb",
        "Storage GB",
        "Synthetic storage consumed by Enabled subscriptions in the selected reporting period.",
        "[Storage GB]",
        "fact_product_usage",
        "decimal GB",
        "The fixture does not model storage retention or billing adjustments.",
    ),
    MetricConcept(
        "seat-adoption-rate",
        "Seat Adoption Rate",
        "Monthly Active Users divided by Active Seats in the selected reporting period.",
        "[Seat Adoption Rate]",
        "fact_product_usage",
        "percentage",
        "The numerator and denominator are synthetic and period-scoped.",
    ),
    MetricConcept(
        "support-cases",
        "Support Cases",
        "Distinct synthetic support cases opened in the selected reporting period.",
        "[Support Cases]",
        "fact_support_case",
        "whole number",
        "The fixture contains resolved cases only.",
    ),
    MetricConcept(
        "average-resolution-hours",
        "Average Resolution Hours",
        "Average synthetic resolution duration for support cases in the selected reporting period.",
        "[Average Resolution Hours]",
        "fact_support_case",
        "decimal hours",
        "The value is not an SLA compliance measure.",
    ),
    MetricConcept(
        "average-satisfaction-score",
        "Average Satisfaction Score",
        "Average synthetic satisfaction score for support cases in the selected reporting period.",
        "[Average Satisfaction Score]",
        "fact_support_case",
        "two decimals",
        "The fixture does not model survey response bias.",
    ),
)

TYPE_MAP = {
    "customer_key": "STRING",
    "customer_name": "STRING",
    "segment": "STRING",
    "industry": "STRING",
    "region": "STRING",
    "country": "STRING",
    "acquisition_channel": "STRING",
    "signup_date": "DATE",
    "discount_percent": "INTEGER",
    "account_team": "STRING",
    "data_classification": "STRING",
    "plan_key": "STRING",
    "plan_name": "STRING",
    "plan_tier": "INTEGER",
    "list_monthly_price": "DECIMAL",
    "included_seats": "INTEGER",
    "billing_frequency": "STRING",
    "period_key": "INTEGER",
    "period_start": "DATE",
    "period_end": "DATE",
    "period_label": "STRING",
    "calendar_year": "INTEGER",
    "calendar_quarter": "STRING",
    "calendar_month_number": "INTEGER",
    "calendar_month_name": "STRING",
    "is_closed": "BOOLEAN",
    "snapshot_key": "STRING",
    "subscription_key": "STRING",
    "subscription_status": "STRING",
    "monthly_recurring_revenue": "DECIMAL",
    "purchased_seats": "INTEGER",
    "subscription_age_months": "INTEGER",
    "event_key": "STRING",
    "event_date": "DATE",
    "event_type": "STRING",
    "mrr_change": "DECIMAL",
    "event_reason": "STRING",
    "usage_key": "STRING",
    "monthly_active_users": "INTEGER",
    "sessions": "INTEGER",
    "api_calls": "INTEGER",
    "storage_gb": "DECIMAL",
    "case_key": "STRING",
    "opened_date": "DATE",
    "severity": "STRING",
    "category": "STRING",
    "resolution_hours": "DECIMAL",
    "satisfaction_score": "INTEGER",
    "case_status": "STRING",
}


def frontmatter(
    concept_type: str,
    title: str,
    description: str,
    tags: list[str],
    content_type: str = "knowledge",
    *,
    wiki_root: bool = False,
) -> str:
    tag_text = ", ".join(tags)
    root_text = "wiki_root: true\n" if wiki_root else ""
    return f"""---
type: {concept_type}
title: {title}
description: {description}
tags: [{tag_text}]
content_type: {content_type}
business_domain: subscriptions
classification: internal
data_classification: synthetic
{root_text}---
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def table_schema(name: str) -> list[str]:
    with (DATA / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        return next(reader)


def table_doc(name: str, concept: TableConcept) -> str:
    rows = [
        f"| `{column}` | {TYPE_MAP[column]} | {'Primary key.' if column == concept.key else 'Synthetic field.'} |"
        for column in table_schema(name)
    ]
    joins = (
        "\n".join(
            f"- `{source}` joins to [{target}](./{target}.md) on `{source} = {target}.{target_key}`."
            for source, target, target_key in concept.joins
        )
        or "This dimension is reached from fact-table foreign keys."
    )
    return f"""{frontmatter("Microsoft Fabric Lakehouse Table", concept.title, concept.description, ["fabric", "table", "synthetic"], "table")}
+# {concept.title}
+
+## Grain
+
+{concept.description} The primary key is `{concept.key}`.
+
+## Schema
+
+| Column | Type | Description |
+| --- | --- | --- |
+{chr(10).join(rows)}
+
+## Joins
+
+{joins}
+
+## Governance
+
Every row is classified `synthetic`. Use this table only through approved relationships and
[explicit semantic-model metrics](/metrics/).
"""


def metric_doc(metric: MetricConcept) -> str:
    return f"""{frontmatter("Metric", metric.title, metric.definition, ["fabric", "metric", "synthetic"], "metric_definition")}
# {metric.title}

## Definition

{metric.definition}

## Approved semantic measure

Use only `{metric.measure}` from the Power BI semantic model. Do not reconstruct this metric with
generated SQL, DAX, Python, or implicit aggregation.

## Source

The measure is governed by [{metric.table}](/tables/{metric.table}.md) and filtered through the
linked dimensions. Its display format is {metric.format}.

## Caveats

{metric.caveat} Also review the [shared tracking caveats](/caveats/tracking.md).
"""


def index(title: str, entries: list[tuple[str, str, str]], root: bool = False) -> str:
    prefix = frontmatter(
        "Navigation",
        title,
        f"Navigation for {title}.",
        ["navigation", "synthetic"],
        "navigation",
        wiki_root=root,
    )
    lines = [f"# {title}", ""]
    lines.extend(f"* [{name}]({path}) - {description}" for name, path, description in entries)
    return prefix + "\n".join(lines) + "\n"


def main() -> None:
    for directory in ("datasets", "tables", "metrics", "caveats", "references"):
        shutil.rmtree(BUNDLE / directory, ignore_errors=True)

    write(
        BUNDLE / "README.md",
        f"""{frontmatter("Reference", "Synthetic DataWiki", "Scope and usage for the synthetic customer-style wiki fixture.", ["wiki", "synthetic"], "reference")}
    # Synthetic DataWiki

    This directory demonstrates the customer knowledge-wiki pattern for the comprehensive synthetic
    Fabric analytics model. Begin with the [wiki index](index.md) or the
[subscription analytics dataset](datasets/subscription-analytics.md).

    It is test-only, contains no customer data or production business definitions, and does not require
    customers to adopt this directory structure or frontmatter schema.
""",
    )
    write(
        BUNDLE / "datasets" / "subscription-analytics.md",
        f"""{frontmatter("Microsoft Fabric Lakehouse Dataset", "Synthetic Subscription Analytics", "Comprehensive synthetic SaaS analytics dataset for DataWiki integration testing.", ["fabric", "dataset", "subscriptions", "synthetic"], "dataset")}
# Synthetic Subscription Analytics

## Scope

The dataset contains 300 synthetic customers, four plans, 19 closed monthly periods, subscription
snapshots and lifecycle events, product usage, and support cases.

## Tables

"""
        + "\n".join(
            f"- [{concept.title}](/tables/{name}.md) - {concept.description}"
            for name, concept in TABLES.items()
        )
        + "\n\n## Metrics\n\nUse only the [approved explicit metrics](/metrics/).\n",
    )

    for name, concept in TABLES.items():
        write(BUNDLE / "tables" / f"{name}.md", table_doc(name, concept))
    for metric in METRICS:
        write(BUNDLE / "metrics" / f"{metric.slug}.md", metric_doc(metric))

    write(
        BUNDLE / "caveats" / "tracking.md",
        f"""{frontmatter("Data Quality Caveat", "Synthetic Tracking and Interpretation Caveats", "Shared limitations for the synthetic subscription analytics model.", ["caveat", "synthetic"], "guidance")}
# Synthetic Tracking and Interpretation Caveats

## Delayed events

Lifecycle events may arrive up to two synthetic reporting days late. A recently closed reporting
period can therefore change after the initial refresh.

## Snapshot and event differences

Event measures and month-end snapshot movement answer different questions and need not reconcile
within a single period.

## No causal evidence

The fixture supports retrieval and descriptive breakdowns only. It contains no evidence that one
attribute or event caused a metric to change.
""",
    )
    write(
        BUNDLE / "references" / "fabric-handoff.md",
        f"""{frontmatter("Reference", "Synthetic Fabric Execution Handoff", "Repository assets that generate and validate the synthetic Fabric model.", ["fabric", "provenance", "synthetic"], "reference")}
# Synthetic Fabric Execution Handoff

## Authoritative repository assets

- `fabric/handoff/data/manifest.json` records CSV row counts and SHA-256 hashes.
- `fabric/handoff/data/expected-results.json` records deterministic metric baselines.
- `fabric/handoff/semantic-model/measure-specification.md` defines approved Power BI measures and
    relationships.
- `scripts/validate_fabric_handoff.py` validates the source package deterministically.
""",
    )

    write(
        BUNDLE / "tables" / "index.md",
        index(
            "Tables",
            [
                (concept.title, f"{name}.md", concept.description)
                for name, concept in TABLES.items()
            ],
        ),
    )
    write(
        BUNDLE / "metrics" / "index.md",
        index(
            "Metrics",
            [(metric.title, f"{metric.slug}.md", metric.definition) for metric in METRICS],
        ),
    )
    write(
        BUNDLE / "datasets" / "index.md",
        index(
            "Datasets",
            [
                (
                    "Synthetic Subscription Analytics",
                    "subscription-analytics.md",
                    "Synthetic SaaS analytics dataset and governed model.",
                )
            ],
        ),
    )
    write(
        BUNDLE / "caveats" / "index.md",
        index(
            "Caveats",
            [
                (
                    "Tracking and interpretation",
                    "tracking.md",
                    "Shared timing, reconciliation, and causal limitations.",
                )
            ],
        ),
    )
    write(
        BUNDLE / "references" / "index.md",
        index(
            "References",
            [
                (
                    "Fabric execution handoff",
                    "fabric-handoff.md",
                    "Synthetic source, semantic contract, and deterministic validation assets.",
                )
            ],
        ),
    )
    write(
        BUNDLE / "index.md",
        index(
            "Synthetic DataWiki",
            [
                ("Dataset", "datasets/", "Synthetic subscription analytics dataset."),
                ("Tables", "tables/", "Seven Fabric Lakehouse table concepts."),
                ("Metrics", "metrics/", "Seventeen approved semantic metrics."),
                ("Caveats", "caveats/", "Shared quality and interpretation limitations."),
                ("References", "references/", "Provenance and validation assets."),
            ],
            root=True,
        ),
    )
    write(
        BUNDLE / "log.md",
        f"""{frontmatter("Change Log", "DataWiki Update Log", "History of changes to the synthetic wiki fixture.", ["history", "synthetic"], "change_log")}
# DataWiki Update Log

## 2026-08-23
* **Expansion**: Added dataset, table, metric, caveat, and reference pages for the comprehensive
    synthetic Fabric model.
""",
    )
    print(f"Generated {sum(1 for _ in BUNDLE.rglob('*.md'))} synthetic wiki files")


if __name__ == "__main__":
    main()
