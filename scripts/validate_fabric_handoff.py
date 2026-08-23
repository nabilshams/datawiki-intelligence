import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = ROOT / "fabric" / "handoff"
DATA = HANDOFF / "data"


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def require_unique(rows: list[dict[str, str]], key: str, table: str) -> None:
    values = [row[key] for row in rows]
    require(len(values) == len(set(values)), f"{table}.{key} must be unique")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def require_foreign_key(
    rows: list[dict[str, str]],
    field: str,
    allowed: set[str],
    table: str,
) -> None:
    unknown = sorted({row[field] for row in rows if row[field] not in allowed})
    require(not unknown, f"{table}.{field} contains unknown keys: {json.dumps(unknown[:5])}")


def load_cases() -> list[dict[str, Any]]:
    path = HANDOFF / "data-agent" / "test-cases.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def main() -> None:
    required = [
        HANDOFF / "README.md",
        DATA / "dim_customer.csv",
        DATA / "dim_plan.csv",
        DATA / "dim_reporting_period.csv",
        DATA / "fact_subscription_snapshot.csv",
        DATA / "fact_subscription_event.csv",
        DATA / "fact_product_usage.csv",
        DATA / "fact_support_case.csv",
        DATA / "manifest.json",
        DATA / "expected-results.json",
        HANDOFF / "notebooks" / "01_load_synthetic_data.py",
        HANDOFF / "semantic-model" / "measure-specification.md",
        HANDOFF / "semantic-model" / "validation-queries.dax",
        HANDOFF / "data-agent" / "instructions.md",
        HANDOFF / "data-agent" / "publish-description.md",
        HANDOFF / "data-agent" / "test-cases.jsonl",
        HANDOFF / "data-agent" / "test-results.template.csv",
        HANDOFF / "execution-report.template.json",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    require(not missing, f"Missing Fabric handoff assets: {json.dumps(missing)}")

    tables = {
        "dim_customer.csv": (read_csv("dim_customer.csv"), "customer_key"),
        "dim_plan.csv": (read_csv("dim_plan.csv"), "plan_key"),
        "dim_reporting_period.csv": (read_csv("dim_reporting_period.csv"), "period_key"),
        "fact_subscription_snapshot.csv": (
            read_csv("fact_subscription_snapshot.csv"),
            "snapshot_key",
        ),
        "fact_subscription_event.csv": (read_csv("fact_subscription_event.csv"), "event_key"),
        "fact_product_usage.csv": (read_csv("fact_product_usage.csv"), "usage_key"),
        "fact_support_case.csv": (read_csv("fact_support_case.csv"), "case_key"),
    }
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    require(manifest["classification"] == "synthetic", "Manifest classification must be synthetic")
    require(manifest["seed"] == 20260823, "Synthetic generator seed changed unexpectedly")
    require(set(manifest["files"]) == set(tables), "Manifest file inventory is stale")

    for name, (rows, key) in tables.items():
        require(len(rows) == manifest["files"][name]["rows"], f"{name} row count is stale")
        require(file_sha256(DATA / name) == manifest["files"][name]["sha256"], f"{name} hash drift")
        require_unique(rows, key, name)
        require(
            all(row["data_classification"] == "synthetic" for row in rows),
            f"{name} contains non-synthetic data",
        )

    customers = tables["dim_customer.csv"][0]
    plans = tables["dim_plan.csv"][0]
    periods = tables["dim_reporting_period.csv"][0]
    snapshots = tables["fact_subscription_snapshot.csv"][0]
    events = tables["fact_subscription_event.csv"][0]
    usage = tables["fact_product_usage.csv"][0]
    support_cases = tables["fact_support_case.csv"][0]
    customer_keys = {row["customer_key"] for row in customers}
    plan_keys = {row["plan_key"] for row in plans}
    period_keys = {row["period_key"] for row in periods}

    for name, rows in {
        "fact_subscription_snapshot": snapshots,
        "fact_subscription_event": events,
        "fact_product_usage": usage,
        "fact_support_case": support_cases,
    }.items():
        require_foreign_key(rows, "customer_key", customer_keys, name)
        require_foreign_key(rows, "period_key", period_keys, name)
    for name, rows in {
        "fact_subscription_snapshot": snapshots,
        "fact_subscription_event": events,
        "fact_product_usage": usage,
    }.items():
        require_foreign_key(rows, "plan_key", plan_keys, name)

    allowed_statuses = {"Enabled", "Trial", "Disabled", "Cancelled"}
    require(
        {row["subscription_status"] for row in snapshots} <= allowed_statuses,
        "Snapshot contains an unsupported subscription status",
    )
    allowed_events = {
        "Activated",
        "Cancelled",
        "Reactivated",
        "Resumed",
        "Suspended",
        "TrialStarted",
        "Upgraded",
    }
    require(
        {row["event_type"] for row in events} <= allowed_events,
        "Event table contains an unsupported event type",
    )
    require(
        all(row["is_closed"] == "true" for row in periods),
        "All bundled reporting periods must be closed",
    )

    expected = json.loads((DATA / "expected-results.json").read_text(encoding="utf-8"))
    labels = {row["period_key"]: row["period_label"] for row in periods}
    active_counts: Counter[str] = Counter()
    monthly_mrr: defaultdict[str, Decimal] = defaultdict(Decimal)
    for row in snapshots:
        if row["subscription_status"] == "Enabled":
            label = labels[row["period_key"]]
            active_counts[label] += 1
            monthly_mrr[label] += Decimal(row["monthly_recurring_revenue"])
    require(set(active_counts) == set(expected["monthly"]), "Monthly baseline periods are stale")
    for label, values in expected["monthly"].items():
        require(
            active_counts[label] == values["active_subscribers"],
            f"{label} active subscriber baseline drift",
        )
        require(
            monthly_mrr[label] == Decimal(str(values["monthly_recurring_revenue"])),
            f"{label} recurring revenue baseline drift",
        )

    july_key = next(
        key for key, label in labels.items() if label == expected["latest_period"]
    )
    july_active = [
        row
        for row in snapshots
        if row["period_key"] == july_key and row["subscription_status"] == "Enabled"
    ]
    customer_by_key = {row["customer_key"]: row for row in customers}
    plan_by_key = {row["plan_key"]: row for row in plans}
    july_expected = expected["july_2026"]
    for attribute, expected_breakdown in {
        "region": july_expected["active_subscribers_by_region"],
        "segment": july_expected["active_subscribers_by_segment"],
    }.items():
        breakdown = Counter(
            customer_by_key[row["customer_key"]][attribute] for row in july_active
        )
        require(dict(breakdown) == expected_breakdown, f"July {attribute} baseline drift")
    plan_breakdown = Counter(plan_by_key[row["plan_key"]]["plan_name"] for row in july_active)
    require(
        dict(plan_breakdown) == july_expected["active_subscribers_by_plan"],
        "July plan baseline drift",
    )
    require(
        sum(int(row["purchased_seats"]) for row in july_active)
        == july_expected["active_seats"],
        "July active seat baseline drift",
    )

    july_usage = [
        row
        for row in usage
        if row["period_key"] == july_key and row["subscription_status"] == "Enabled"
    ]
    for field in ("monthly_active_users", "sessions", "api_calls"):
        require(
            sum(int(row[field]) for row in july_usage) == july_expected[field],
            f"July {field} baseline drift",
        )
    require(
        sum(Decimal(row["storage_gb"]) for row in july_usage)
        == Decimal(str(july_expected["storage_gb"])),
        "July storage baseline drift",
    )

    july_cases = [row for row in support_cases if row["period_key"] == july_key]
    require(len(july_cases) == july_expected["support_cases"], "July support baseline drift")
    average_resolution = sum(
        (Decimal(row["resolution_hours"]) for row in july_cases),
        start=Decimal(0),
    ) / len(july_cases)
    average_satisfaction = sum(
        (Decimal(row["satisfaction_score"]) for row in july_cases),
        start=Decimal(0),
    ) / len(july_cases)
    require(
        average_resolution.quantize(Decimal("0.01"))
        == Decimal(str(july_expected["average_resolution_hours"])),
        "July resolution baseline drift",
    )
    require(
        average_satisfaction.quantize(Decimal("0.01"))
        == Decimal(str(july_expected["average_satisfaction_score"])),
        "July satisfaction baseline drift",
    )

    july_events = [row for row in events if row["period_key"] == july_key]
    activated = sum(row["event_type"] in {"Activated", "Reactivated"} for row in july_events)
    cancelled = sum(row["event_type"] == "Cancelled" for row in july_events)
    require(activated == july_expected["activated_events"], "July activation baseline drift")
    require(cancelled == july_expected["cancelled_events"], "July churn baseline drift")

    cases = load_cases()
    require(len(cases) == 23, "Fabric Data Agent evaluation must contain 23 cases")
    require_unique(cases, "id", "test-cases")
    cases_by_id = {case["id"]: case for case in cases}
    expected_case_values = {
        "fabric-active-001": expected["monthly"]["January 2025"]["active_subscribers"],
        "fabric-active-002": expected["monthly"]["July 2026"]["active_subscribers"],
        "fabric-region-001": july_expected["active_subscribers_by_region"],
        "fabric-segment-001": july_expected["active_subscribers_by_segment"],
        "fabric-plan-001": july_expected["active_subscribers_by_plan"],
        "fabric-mrr-001": expected["monthly"]["July 2026"][
            "monthly_recurring_revenue"
        ],
        "fabric-seats-001": july_expected["active_seats"],
        "fabric-usage-001": july_expected["monthly_active_users"],
        "fabric-api-001": july_expected["api_calls"],
        "fabric-support-001": july_expected["support_cases"],
        "fabric-resolution-001": july_expected["average_resolution_hours"],
        "fabric-csat-001": july_expected["average_satisfaction_score"],
        "fabric-new-001": july_expected["activated_events"],
        "fabric-churn-001": july_expected["cancelled_events"],
    }
    for case_id, expected_value in expected_case_values.items():
        require(
            cases_by_id[case_id]["expected_value"] == expected_value,
            f"{case_id} expected value is stale",
        )
    result_rows = list(
        csv.DictReader(
            (HANDOFF / "data-agent" / "test-results.template.csv").open(
                encoding="utf-8", newline=""
            )
        )
    )
    require(
        [row["case_id"] for row in result_rows] == [case["id"] for case in cases],
        "Test result template case IDs are stale",
    )

    report = json.loads((HANDOFF / "execution-report.template.json").read_text(encoding="utf-8"))
    require(report["tests"]["total"] == len(cases), "Execution report test total is stale")
    require(
        report["semantic_model"]["approved_measure_count"] == 17,
        "Execution report approved measure count is stale",
    )

    print(
        json.dumps(
            {
                "status": "valid",
                "rows": {
                    name.removesuffix(".csv"): len(rows) for name, (rows, _) in tables.items()
                },
                "test_cases": len(cases),
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
