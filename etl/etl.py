"""
Extract, clean and load the raw AtliQ CSVs into the warehouse.

Steps
  1. Extract   read the 11 CSV files from data/raw
  2. Validate  check every file has the columns we expect
  3. Clean     trim text, standardize labels, drop duplicates and rows
               with missing quantities, cast types
  4. Load      write each table into the `raw` schema of a DuckDB file
               (warehouse/atliq.duckdb). dbt builds the models from there.

Every run writes a row per table to raw.etl_run_log, so you can see how
many rows came in, how many were removed, and why.

Usage:
    python etl/etl.py
"""
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
WAREHOUSE = ROOT / "warehouse" / "atliq.duckdb"

EXPECTED_COLUMNS = {
    "dim_market": ["market", "sub_zone", "region"],
    "dim_customer": ["customer_code", "customer", "platform", "channel", "market"],
    "dim_product": ["product_code", "division", "segment", "category", "product", "variant"],
    "dim_date": ["date", "fiscal_year", "calendar_month", "fiscal_quarter"],
    "fact_sales_monthly": ["date", "product_code", "customer_code", "sold_quantity"],
    "fact_forecast_monthly": ["date", "product_code", "customer_code", "forecast_quantity"],
    "fact_gross_price": ["product_code", "fiscal_year", "gross_price"],
    "fact_manufacturing_cost": ["product_code", "cost_year", "manufacturing_cost"],
    "fact_pre_invoice_deductions": ["customer_code", "fiscal_year", "pre_invoice_discount_pct"],
    "fact_post_invoice_deductions": ["customer_code", "date", "discounts_pct", "other_deductions_pct"],
    "fact_freight_cost": ["market", "fiscal_year", "freight_pct", "other_cost_pct"],
}
# grain of each table: these columns together must be unique
KEYS = {
    "dim_market": ["market"],
    "dim_customer": ["customer_code"],
    "dim_product": ["product_code"],
    "dim_date": ["date"],
    "fact_sales_monthly": ["date", "product_code", "customer_code"],
    "fact_forecast_monthly": ["date", "product_code", "customer_code"],
    "fact_gross_price": ["product_code", "fiscal_year"],
    "fact_manufacturing_cost": ["product_code", "cost_year"],
    "fact_pre_invoice_deductions": ["customer_code", "fiscal_year"],
    "fact_post_invoice_deductions": ["customer_code", "date"],
    "fact_freight_cost": ["market", "fiscal_year"],
}
CODE_COLUMNS = {"customer_code", "product_code"}   # IDs stay text, never numbers


def extract(name: str) -> pd.DataFrame:
    # keep_default_na=False: by default pandas turns the text "NA" into a missing
    # value, which would wipe out North America's sub zone and region.
    # Only truly empty cells count as missing.
    df = pd.read_csv(RAW_DIR / f"{name}.csv", dtype={c: str for c in CODE_COLUMNS},
                     keep_default_na=False, na_values=[""])
    missing = set(EXPECTED_COLUMNS[name]) - set(df.columns)
    if missing:
        raise ValueError(f"{name}: missing columns {sorted(missing)}")
    return df[EXPECTED_COLUMNS[name]]


def clean(name: str, df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats = {"rows_in": len(df), "duplicates_removed": 0, "nulls_removed": 0}

    # trim whitespace in every text column
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].str.strip()

    # standardize labels that arrive in mixed case
    if name == "dim_customer":
        df["platform"] = df["platform"].str.title()      # "brick & mortar" -> "Brick & Mortar"

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"]).dt.date

    # rows with no quantity can't be priced, so they are dropped and counted
    qty = {"fact_sales_monthly": "sold_quantity", "fact_forecast_monthly": "forecast_quantity"}.get(name)
    if qty:
        before = len(df)
        df = df.dropna(subset=[qty])
        stats["nulls_removed"] = before - len(df)
        df[qty] = df[qty].astype(int)

    before = len(df)
    df = df.drop_duplicates(subset=KEYS[name], keep="first")
    stats["duplicates_removed"] = before - len(df)
    stats["rows_out"] = len(df)
    return df, stats


def load(con: duckdb.DuckDBPyConnection, name: str, df: pd.DataFrame) -> None:
    con.register("incoming", df)
    con.execute(f"create or replace table raw.{name} as select * from incoming")
    con.unregister("incoming")


def main() -> None:
    WAREHOUSE.parent.mkdir(exist_ok=True)
    run_at = datetime.now(timezone.utc).replace(microsecond=0)
    log = []
    with duckdb.connect(str(WAREHOUSE)) as con:
        con.execute("create schema if not exists raw")
        for name in EXPECTED_COLUMNS:
            df, stats = clean(name, extract(name))
            load(con, name, df)
            log.append({"run_at": run_at, "table_name": name, **stats})
            print(f"{name:32s} in {stats['rows_in']:>7,}  out {stats['rows_out']:>7,}  "
                  f"dupes -{stats['duplicates_removed']:<4} nulls -{stats['nulls_removed']}")
        log_df = pd.DataFrame(log)
        con.register("log_df", log_df)
        con.execute("create table if not exists raw.etl_run_log as select * from log_df where false")
        con.execute("insert into raw.etl_run_log select * from log_df")
    print(f"\nLoaded {len(log)} tables into {WAREHOUSE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
