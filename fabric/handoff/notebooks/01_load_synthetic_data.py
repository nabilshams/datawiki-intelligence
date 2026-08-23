# ruff: noqa: F821
# pyright: reportMissingImports=false, reportUndefinedVariable=false
# Run this source in a Microsoft Fabric notebook with the target Lakehouse attached.
# Upload all seven CSV files to Files/datawiki-intelligence before running it.

from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import (
    BooleanType,
    DateType,
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

BASE_PATH = "Files/datawiki-intelligence"

CUSTOMER_SCHEMA = StructType(
    [
        StructField("customer_key", StringType(), False),
        StructField("customer_name", StringType(), False),
        StructField("segment", StringType(), False),
        StructField("industry", StringType(), False),
        StructField("region", StringType(), False),
        StructField("country", StringType(), False),
        StructField("acquisition_channel", StringType(), False),
        StructField("signup_date", DateType(), False),
        StructField("discount_percent", IntegerType(), False),
        StructField("account_team", StringType(), False),
        StructField("data_classification", StringType(), False),
    ]
)

PLAN_SCHEMA = StructType(
    [
        StructField("plan_key", StringType(), False),
        StructField("plan_name", StringType(), False),
        StructField("plan_tier", IntegerType(), False),
        StructField("list_monthly_price", DoubleType(), False),
        StructField("included_seats", IntegerType(), False),
        StructField("billing_frequency", StringType(), False),
        StructField("data_classification", StringType(), False),
    ]
)

PERIOD_SCHEMA = StructType(
    [
        StructField("period_key", IntegerType(), False),
        StructField("period_start", DateType(), False),
        StructField("period_end", DateType(), False),
        StructField("period_label", StringType(), False),
        StructField("calendar_year", IntegerType(), False),
        StructField("calendar_quarter", StringType(), False),
        StructField("calendar_month_number", IntegerType(), False),
        StructField("calendar_month_name", StringType(), False),
        StructField("is_closed", BooleanType(), False),
        StructField("data_classification", StringType(), False),
    ]
)

SNAPSHOT_SCHEMA = StructType(
    [
        StructField("snapshot_key", StringType(), False),
        StructField("period_key", IntegerType(), False),
        StructField("customer_key", StringType(), False),
        StructField("subscription_key", StringType(), False),
        StructField("plan_key", StringType(), False),
        StructField("subscription_status", StringType(), False),
        StructField("monthly_recurring_revenue", DoubleType(), False),
        StructField("purchased_seats", IntegerType(), False),
        StructField("subscription_age_months", IntegerType(), False),
        StructField("data_classification", StringType(), False),
    ]
)

EVENT_SCHEMA = StructType(
    [
        StructField("event_key", StringType(), False),
        StructField("event_date", DateType(), False),
        StructField("period_key", IntegerType(), False),
        StructField("customer_key", StringType(), False),
        StructField("subscription_key", StringType(), False),
        StructField("plan_key", StringType(), False),
        StructField("event_type", StringType(), False),
        StructField("mrr_change", DoubleType(), False),
        StructField("event_reason", StringType(), False),
        StructField("data_classification", StringType(), False),
    ]
)

USAGE_SCHEMA = StructType(
    [
        StructField("usage_key", StringType(), False),
        StructField("period_key", IntegerType(), False),
        StructField("customer_key", StringType(), False),
        StructField("subscription_key", StringType(), False),
        StructField("plan_key", StringType(), False),
        StructField("subscription_status", StringType(), False),
        StructField("monthly_active_users", IntegerType(), False),
        StructField("sessions", IntegerType(), False),
        StructField("api_calls", IntegerType(), False),
        StructField("storage_gb", DoubleType(), False),
        StructField("data_classification", StringType(), False),
    ]
)

SUPPORT_SCHEMA = StructType(
    [
        StructField("case_key", StringType(), False),
        StructField("opened_date", DateType(), False),
        StructField("period_key", IntegerType(), False),
        StructField("customer_key", StringType(), False),
        StructField("subscription_key", StringType(), False),
        StructField("severity", StringType(), False),
        StructField("category", StringType(), False),
        StructField("resolution_hours", DoubleType(), False),
        StructField("satisfaction_score", IntegerType(), False),
        StructField("case_status", StringType(), False),
        StructField("data_classification", StringType(), False),
    ]
)


def read_csv(name: str, schema: StructType) -> DataFrame:
    return spark.read.option("header", True).schema(schema).csv(f"{BASE_PATH}/{name}.csv")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def require_unique(frame: DataFrame, key: str, table: str) -> None:
    duplicate_count = frame.groupBy(key).count().filter(F.col("count") > 1).count()
    require(duplicate_count == 0, f"{table}.{key} contains duplicate values")


def require_no_nulls(frame: DataFrame, columns: list[str], table: str) -> None:
    null_filter = F.lit(False)
    for column in columns:
        null_filter = null_filter | F.col(column).isNull()
    require(frame.filter(null_filter).count() == 0, f"{table} contains null required values")


def require_reference(
    frame: DataFrame,
    field: str,
    dimension: DataFrame,
    dimension_field: str,
    table: str,
) -> None:
    unknown_count = frame.join(
        dimension.select(F.col(dimension_field).alias(field)),
        on=field,
        how="left_anti",
    ).count()
    require(unknown_count == 0, f"{table}.{field} contains unknown dimension keys")


customers = read_csv("dim_customer", CUSTOMER_SCHEMA)
plans = read_csv("dim_plan", PLAN_SCHEMA)
periods = read_csv("dim_reporting_period", PERIOD_SCHEMA)
snapshots = read_csv("fact_subscription_snapshot", SNAPSHOT_SCHEMA)
events = read_csv("fact_subscription_event", EVENT_SCHEMA)
usage = read_csv("fact_product_usage", USAGE_SCHEMA)
support_cases = read_csv("fact_support_case", SUPPORT_SCHEMA)

tables = {
    "dim_customer": (customers, "customer_key", 300),
    "dim_plan": (plans, "plan_key", 4),
    "dim_reporting_period": (periods, "period_key", 19),
    "fact_subscription_snapshot": (snapshots, "snapshot_key", 3441),
    "fact_subscription_event": (events, "event_key", 471),
    "fact_product_usage": (usage, "usage_key", 3279),
    "fact_support_case": (support_cases, "case_key", 374),
}

for table_name, (table_frame, primary_key, expected_rows) in tables.items():
    require(
        table_frame.count() == expected_rows,
        f"{table_name} row count does not match the manifest",
    )
    require_unique(table_frame, primary_key, table_name)
    require_no_nulls(table_frame, table_frame.columns, table_name)

allowed_statuses = {"Enabled", "Trial", "Disabled", "Cancelled"}
actual_statuses = {
    row.subscription_status
    for row in snapshots.select("subscription_status").distinct().collect()
}
require(
    actual_statuses <= allowed_statuses,
    "fact_subscription_snapshot contains an unsupported status",
)
require(
    {
        row.event_type
        for row in events.select("event_type").distinct().collect()
    }
    <= {
        "Activated",
        "Cancelled",
        "Reactivated",
        "Resumed",
        "Suspended",
        "TrialStarted",
        "Upgraded",
    },
    "fact_subscription_event contains an unsupported event type",
)
require(periods.filter(~F.col("is_closed")).count() == 0, "All reporting periods must be closed")
require(
    all(
        frame.filter(F.col("data_classification") != "synthetic").count() == 0
        for frame, _, _ in tables.values()
    ),
    "All rows must remain classified as synthetic",
)

for table_name, fact_frame in {
    "fact_subscription_snapshot": snapshots,
    "fact_subscription_event": events,
    "fact_product_usage": usage,
    "fact_support_case": support_cases,
}.items():
    require_reference(fact_frame, "customer_key", customers, "customer_key", table_name)
    require_reference(fact_frame, "period_key", periods, "period_key", table_name)
for table_name, fact_frame in {
    "fact_subscription_snapshot": snapshots,
    "fact_subscription_event": events,
    "fact_product_usage": usage,
}.items():
    require_reference(fact_frame, "plan_key", plans, "plan_key", table_name)

for table_name, (table_frame, _, _) in tables.items():
    table_frame.write.format("delta").mode("overwrite").option(
        "overwriteSchema", "true"
    ).saveAsTable(table_name)

print(
    {
        "status": "success",
        "tables": {
            name: table_frame.count() for name, (table_frame, _, _) in tables.items()
        },
    }
)
