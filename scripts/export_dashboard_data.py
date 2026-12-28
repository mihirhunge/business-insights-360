"""
Export small, pre-aggregated tables from the dbt marts to docs/data.js.
The web dashboard in docs/ loads this file, so it needs no server or database
and opens straight from disk or from GitHub Pages.

Usage (after etl/etl.py and dbt build):
    python scripts/export_dashboard_data.py
"""
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
WAREHOUSE = ROOT / "warehouse" / "atliq.duckdb"
OUT = ROOT / "docs" / "data.js"

QUERIES = {
    # month x region P&L
    "monthly": """
        select strftime(p.month_date, '%Y-%m') as month, p.fiscal_year as fy, c.region,
               sum(p.gross_sales) as gross_sales, sum(p.pre_invoice_deduction) as pre_inv,
               sum(p.net_invoice_sales) as net_invoice_sales, sum(p.post_invoice_deduction) as post_inv,
               sum(p.net_sales) as net_sales, sum(p.manufacturing_cost) as mfg_cost,
               sum(p.freight_cost) as freight, sum(p.gross_margin) as gross_margin,
               sum(p.sold_quantity) as units
        from marts.fct_pnl_monthly p join marts.dim_customer c using (customer_code)
        group by all order by month, region""",
    "customers": """
        select p.fiscal_year as fy, c.region, c.customer_code as code, c.customer, c.market,
               c.platform, c.channel, sum(p.net_sales) as net_sales, sum(p.gross_margin) as gross_margin
        from marts.fct_pnl_monthly p join marts.dim_customer c using (customer_code)
        group by all order by all""",
    "products": """
        select p.fiscal_year as fy, c.region, d.product_name as product, d.segment, d.division,
               sum(p.net_sales) as net_sales, sum(p.gross_margin) as gross_margin, sum(p.sold_quantity) as units
        from marts.fct_pnl_monthly p
        join marts.dim_customer c using (customer_code)
        join marts.dim_product d using (product_code)
        group by all order by all""",
    "markets": """
        select p.fiscal_year as fy, c.region, c.market,
               sum(p.net_sales) as net_sales, sum(p.gross_margin) as gross_margin
        from marts.fct_pnl_monthly p join marts.dim_customer c using (customer_code)
        group by all order by all""",
    "forecast": """
        select fiscal_year as fy, region, customer_code as code, customer, market,
               forecast_quantity as forecast, sold_quantity as sold, net_error, abs_error
        from marts.fct_forecast_accuracy order by all""",
    # month x region forecast error, computed at product x customer grain first
    "forecast_monthly": """
        select strftime(coalesce(f.month_date, s.month_date), '%Y-%m') as month,
               coalesce(f.fiscal_year, s.fiscal_year) as fy, c.region,
               sum(coalesce(f.forecast_quantity, 0)) as forecast,
               sum(coalesce(s.sold_quantity, 0)) as sold,
               sum(abs(coalesce(f.forecast_quantity, 0) - coalesce(s.sold_quantity, 0))) as abs_error
        from staging.stg_forecast f
        full outer join staging.stg_sales s
          on f.customer_code = s.customer_code and f.product_code = s.product_code
         and f.month_date = s.month_date
        join marts.dim_customer c on c.customer_code = coalesce(f.customer_code, s.customer_code)
        group by all order by month, region""",
}


def main() -> None:
    con = duckdb.connect(str(WAREHOUSE), read_only=True)
    out = {}
    for name, sql in QUERIES.items():
        rel = con.sql(sql)
        cols = rel.columns
        rows = [[round(v, 2) if isinstance(v, float) else v for v in r] for r in rel.fetchall()]
        out[name] = {"columns": cols, "rows": rows}
        print(f"{name:18s} {len(rows):>6} rows")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("window.BI360_DATA = " + json.dumps(out, separators=(",", ":")) + ";\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
