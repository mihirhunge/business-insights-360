"""
Export the dbt marts to data/marts/*.csv so they can be loaded straight into
Power BI or Tableau (Get Data > Text/CSV).

Usage (after dbt build):
    python scripts/export_marts_csv.py
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "marts"
TABLES = ["fct_pnl_monthly", "fct_forecast_accuracy", "dim_customer", "dim_product", "dim_date"]

OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(ROOT / "warehouse" / "atliq.duckdb"), read_only=True)
for t in TABLES:
    path = OUT / f"{t}.csv"
    # round money and percentage columns so the files stay small
    cols = con.execute(f"describe marts.{t}").fetchall()
    select = ", ".join(f"round({c[0]}, 4) as {c[0]}" if c[1] == "DOUBLE" else c[0] for c in cols)
    con.execute(f"copy (select {select} from marts.{t}) to '{path}' (header, delimiter ',')")
    print(f"{t:24s} -> {path.relative_to(ROOT)}")
