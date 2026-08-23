import csv
import hashlib
import json
import random
from calendar import monthrange
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fabric" / "handoff" / "data"
SEED = 20260823
CUSTOMER_COUNT = 300
PERIOD_COUNT = 19


@dataclass(frozen=True)
class Plan:
    key: str
    name: str
    tier: int
    monthly_price: int
    included_seats: int


PLANS = (
    Plan("PLAN-SYN-STARTER", "Starter", 1, 99, 5),
    Plan("PLAN-SYN-GROWTH", "Growth", 2, 299, 25),
    Plan("PLAN-SYN-BUSINESS", "Business", 3, 799, 100),
    Plan("PLAN-SYN-ENTERPRISE", "Enterprise", 4, 1999, 500),
)
GEOGRAPHIES = (
    ("APAC", "Australia"),
    ("APAC", "New Zealand"),
    ("APAC", "Singapore"),
    ("North America", "United States"),
    ("North America", "Canada"),
    ("EMEA", "United Kingdom"),
    ("EMEA", "Germany"),
    ("EMEA", "France"),
)
INDUSTRIES = (
    "Financial Services",
    "Healthcare",
    "Manufacturing",
    "Retail",
    "Technology",
    "Professional Services",
)
CHANNELS = ("Direct", "Partner", "Digital", "Marketplace")
SUPPORT_CATEGORIES = ("Billing", "Identity", "Integration", "Performance", "Reporting")


def month_start(year: int, month: int) -> date:
    return date(year, month, 1)


def add_months(value: date, months: int) -> date:
    index = value.year * 12 + value.month - 1 + months
    return date(index // 12, index % 12 + 1, 1)


def period_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    first = month_start(2025, 1)
    for index in range(PERIOD_COUNT):
        start = add_months(first, index)
        end = date(start.year, start.month, monthrange(start.year, start.month)[1])
        rows.append(
            {
                "period_key": int(start.strftime("%Y%m")),
                "period_start": start.isoformat(),
                "period_end": end.isoformat(),
                "period_label": start.strftime("%B %Y"),
                "calendar_year": start.year,
                "calendar_quarter": f"Q{((start.month - 1) // 3) + 1}",
                "calendar_month_number": start.month,
                "calendar_month_name": start.strftime("%B"),
                "is_closed": "true",
                "data_classification": "synthetic",
            }
        )
    return rows


def segment_for(index: int) -> str:
    bucket = index % 10
    if bucket == 0:
        return "Enterprise"
    if bucket <= 3:
        return "Midmarket"
    return "Small Business"


def initial_plan_for(segment: str, index: int) -> int:
    if segment == "Enterprise":
        return 3
    if segment == "Midmarket":
        return 2 if index % 3 else 1
    return 1 if index % 4 == 0 else 0


def write_csv(name: str, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty dataset: {name}")
    path = DATA / name
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def choose_event_date(period: dict[str, Any], offset: int) -> date:
    start = date.fromisoformat(str(period["period_start"]))
    end = date.fromisoformat(str(period["period_end"]))
    return start + timedelta(days=offset % ((end - start).days + 1))


def build_rows() -> dict[str, list[dict[str, Any]]]:
    rng = random.Random(SEED)  # noqa: S311 - deterministic synthetic fixture, not security data
    periods = period_rows()
    customers: list[dict[str, Any]] = []
    snapshots: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    usage: list[dict[str, Any]] = []
    support_cases: list[dict[str, Any]] = []

    event_number = 0
    case_number = 0
    for index in range(1, CUSTOMER_COUNT + 1):
        customer_key = f"CUST-SYN-{index:04d}"
        subscription_key = f"SUB-SYN-{index:04d}"
        segment = segment_for(index)
        region, country = GEOGRAPHIES[(index * 5 + index // 9) % len(GEOGRAPHIES)]
        signup_index = (index * 7 + index // 11) % 16
        signup_period = periods[signup_index]
        signup_date = choose_event_date(signup_period, index * 3)
        initial_plan_index = initial_plan_for(segment, index)
        trial_months = 1 if index % 4 == 0 else 0
        activation_index = signup_index + trial_months
        churn_index = activation_index + 3 + index % 6 if index % 7 == 0 else None
        if churn_index is not None and churn_index >= PERIOD_COUNT:
            churn_index = None
        reactivation_index = (
            churn_index + 2
            if churn_index is not None and index % 14 == 0 and churn_index + 2 < PERIOD_COUNT
            else None
        )
        disabled_index = activation_index + 5 if index % 17 == 0 else None
        if disabled_index is not None and disabled_index >= PERIOD_COUNT:
            disabled_index = None
        upgrade_index = activation_index + 6 if index % 9 == 0 else None
        if upgrade_index is not None and upgrade_index >= PERIOD_COUNT:
            upgrade_index = None
        discount_percent = (0, 5, 10, 15)[index % 4]

        customers.append(
            {
                "customer_key": customer_key,
                "customer_name": f"Synthetic Customer {index:04d}",
                "segment": segment,
                "industry": INDUSTRIES[(index * 3) % len(INDUSTRIES)],
                "region": region,
                "country": country,
                "acquisition_channel": CHANNELS[(index * 7) % len(CHANNELS)],
                "signup_date": signup_date.isoformat(),
                "discount_percent": discount_percent,
                "account_team": f"Synthetic Team {(index % 12) + 1:02d}",
                "data_classification": "synthetic",
            }
        )

        def add_event(
            event_index: int,
            event_type: str,
            plan_index: int,
            mrr_change: float,
            customer_index: int = index,
            event_customer_key: str = customer_key,
            event_subscription_key: str = subscription_key,
        ) -> None:
            nonlocal event_number
            event_number += 1
            event_period = periods[event_index]
            events.append(
                {
                    "event_key": f"EVT-SYN-{event_number:06d}",
                    "event_date": choose_event_date(
                        event_period, customer_index + event_number
                    ).isoformat(),
                    "period_key": event_period["period_key"],
                    "customer_key": event_customer_key,
                    "subscription_key": event_subscription_key,
                    "plan_key": PLANS[plan_index].key,
                    "event_type": event_type,
                    "mrr_change": f"{mrr_change:.2f}",
                    "event_reason": "Synthetic lifecycle simulation",
                    "data_classification": "synthetic",
                }
            )

        base_plan = PLANS[initial_plan_index]
        discounted_base_price = base_plan.monthly_price * (100 - discount_percent) / 100
        if trial_months:
            add_event(signup_index, "TrialStarted", initial_plan_index, 0)
            add_event(activation_index, "Activated", initial_plan_index, discounted_base_price)
        else:
            add_event(activation_index, "Activated", initial_plan_index, discounted_base_price)
        if churn_index is not None:
            add_event(churn_index, "Cancelled", initial_plan_index, -discounted_base_price)
        if reactivation_index is not None:
            add_event(reactivation_index, "Reactivated", initial_plan_index, discounted_base_price)
        if disabled_index is not None:
            add_event(disabled_index, "Suspended", initial_plan_index, 0)
            if disabled_index + 1 < PERIOD_COUNT:
                add_event(disabled_index + 1, "Resumed", initial_plan_index, 0)
        if upgrade_index is not None and initial_plan_index < len(PLANS) - 1:
            old_price = PLANS[initial_plan_index].monthly_price * (100 - discount_percent) / 100
            new_price = PLANS[initial_plan_index + 1].monthly_price * (
                100 - discount_percent
            ) / 100
            add_event(upgrade_index, "Upgraded", initial_plan_index + 1, new_price - old_price)

        for period_index in range(signup_index, PERIOD_COUNT):
            period = periods[period_index]
            plan_index = initial_plan_index
            if upgrade_index is not None and period_index >= upgrade_index:
                plan_index = min(initial_plan_index + 1, len(PLANS) - 1)
            plan = PLANS[plan_index]

            if period_index < activation_index:
                status = "Trial"
            elif churn_index is not None and period_index >= churn_index and (
                reactivation_index is None or period_index < reactivation_index
            ):
                status = "Cancelled"
            elif disabled_index == period_index:
                status = "Disabled"
            else:
                status = "Enabled"

            purchased_seats = plan.included_seats + (index % max(2, plan.included_seats // 5))
            mrr = (
                plan.monthly_price * (100 - discount_percent) / 100 if status == "Enabled" else 0
            )
            snapshot_key = f"SNAP-{period['period_key']}-{index:04d}"
            snapshots.append(
                {
                    "snapshot_key": snapshot_key,
                    "period_key": period["period_key"],
                    "customer_key": customer_key,
                    "subscription_key": subscription_key,
                    "plan_key": plan.key,
                    "subscription_status": status,
                    "monthly_recurring_revenue": f"{mrr:.2f}",
                    "purchased_seats": purchased_seats,
                    "subscription_age_months": period_index - signup_index,
                    "data_classification": "synthetic",
                }
            )

            if status in {"Enabled", "Trial"}:
                adoption_rate = 0.35 + ((index * 17 + period_index * 11) % 56) / 100
                monthly_active_users = min(
                    purchased_seats,
                    max(1, int(purchased_seats * adoption_rate)),
                )
                sessions = monthly_active_users * (4 + (index + period_index) % 13)
                api_calls = sessions * (8 + index % 17)
                storage_gb = round(monthly_active_users * (0.4 + (index % 9) / 10), 2)
                usage.append(
                    {
                        "usage_key": f"USE-{period['period_key']}-{index:04d}",
                        "period_key": period["period_key"],
                        "customer_key": customer_key,
                        "subscription_key": subscription_key,
                        "plan_key": plan.key,
                        "subscription_status": status,
                        "monthly_active_users": monthly_active_users,
                        "sessions": sessions,
                        "api_calls": api_calls,
                        "storage_gb": f"{storage_gb:.2f}",
                        "data_classification": "synthetic",
                    }
                )

            if status != "Cancelled":
                support_count = int((index * 13 + period_index * 7) % 11 == 0)
                support_count += int((index * 19 + period_index * 5) % 47 == 0)
                for case_offset in range(support_count):
                    case_number += 1
                    severity_number = 1 + (index + period_index + case_offset) % 4
                    resolution_hours = round(
                        (5 - severity_number) * 4.5 + rng.uniform(0.5, 8.0), 2
                    )
                    support_cases.append(
                        {
                            "case_key": f"CASE-SYN-{case_number:06d}",
                            "opened_date": choose_event_date(
                                period, index + period_index + case_offset
                            ).isoformat(),
                            "period_key": period["period_key"],
                            "customer_key": customer_key,
                            "subscription_key": subscription_key,
                            "severity": f"Severity {severity_number}",
                            "category": SUPPORT_CATEGORIES[
                                (index + period_index + case_offset) % len(SUPPORT_CATEGORIES)
                            ],
                            "resolution_hours": f"{resolution_hours:.2f}",
                            "satisfaction_score": 1 + (index * 3 + period_index) % 5,
                            "case_status": "Resolved",
                            "data_classification": "synthetic",
                        }
                    )

    plan_rows = [
        {
            "plan_key": plan.key,
            "plan_name": plan.name,
            "plan_tier": plan.tier,
            "list_monthly_price": f"{plan.monthly_price:.2f}",
            "included_seats": plan.included_seats,
            "billing_frequency": "Monthly",
            "data_classification": "synthetic",
        }
        for plan in PLANS
    ]
    return {
        "dim_customer.csv": customers,
        "dim_plan.csv": plan_rows,
        "dim_reporting_period.csv": periods,
        "fact_subscription_snapshot.csv": snapshots,
        "fact_subscription_event.csv": events,
        "fact_product_usage.csv": usage,
        "fact_support_case.csv": support_cases,
    }


def write_manifest(files: Iterable[str], row_counts: dict[str, int]) -> None:
    manifest = {
        "classification": "synthetic",
        "generator": "scripts/generate_fabric_synthetic_data.py",
        "seed": SEED,
        "files": {
            name: {
                "rows": row_counts[name],
                "sha256": file_sha256(DATA / name),
            }
            for name in sorted(files)
        },
    }
    (DATA / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    datasets = build_rows()
    for name, rows in datasets.items():
        write_csv(name, rows)
    write_manifest(datasets, {name: len(rows) for name, rows in datasets.items()})
    print(
        json.dumps(
            {name: len(rows) for name, rows in datasets.items()},
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
