"""
Generate the synthetic AtliQ Hardware dataset (11 CSV files).

AtliQ Hardware is a fictional company. Every number here is made up and
seeded, so the same files come out every time you run this script.

A few data quality problems are added on purpose (duplicate rows, stray
spaces, mixed-case labels, missing quantities) so the ETL step has real
cleaning work to do.

Usage:
    python scripts/generate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 360
OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------- markets
MARKETS = [
    # market, sub_zone, region
    ("India", "India", "APAC"), ("Indonesia", "ROA", "APAC"), ("Philippines", "ROA", "APAC"),
    ("South Korea", "ROA", "APAC"), ("Japan", "ROA", "APAC"), ("Australia", "ANZ", "APAC"),
    ("New Zealand", "ANZ", "APAC"), ("Germany", "NE", "EU"), ("United Kingdom", "NE", "EU"),
    ("France", "SE", "EU"), ("Italy", "SE", "EU"), ("Spain", "SE", "EU"), ("Netherlands", "NE", "EU"),
    ("USA", "NA", "NA"), ("Canada", "NA", "NA"), ("Brazil", "LATAM", "LATAM"),
    ("Mexico", "LATAM", "LATAM"), ("Chile", "LATAM", "LATAM"),
]
# how much each region sells relative to the others
REGION_WEIGHT = {"APAC": 1.6, "NA": 1.2, "EU": 0.9, "LATAM": 0.25}

dim_market = pd.DataFrame(MARKETS, columns=["market", "sub_zone", "region"])

# -------------------------------------------------------------- customers
RETAILERS = ["Croma", "Ebay", "Amazon", "Flipkart", "Atliq Exclusive", "Atliq e Store",
             "Vijay Sales", "Ezone", "Synnex", "Electricalsocity", "Expert", "Digimarket",
             "Leader", "Viveks", "Staples", "Best Buy", "Sage", "Neptune", "Novus", "Path"]
rows = []
code = 70000001
for market, _, region in MARKETS:
    n = int(rng.integers(2, 5))
    for name in rng.choice(RETAILERS, size=n, replace=False):
        platform = "E-Commerce" if name in ("Amazon", "Ebay", "Flipkart", "Atliq e Store") else "Brick & Mortar"
        if name.startswith("Atliq"):
            channel = "Direct"
        elif name in ("Synnex", "Neptune", "Novus"):
            channel = "Distributor"
        else:
            channel = "Retailer"
        rows.append((str(code), name, platform, channel, market))
        code += 1
dim_customer = pd.DataFrame(rows, columns=["customer_code", "customer", "platform", "channel", "market"])

# --------------------------------------------------------------- products
CATALOG = {
    # division: {segment: [(category, price_low, price_high, [product names])]}
    "PC": {
        "Notebook": [("Personal Laptop", 650, 1100, ["AQ Aspiron", "AQ Velocity", "AQ Dazzle"]),
                     ("Business Laptop", 750, 1250, ["AQ Elite", "AQ Pro"]),
                     ("Gaming Laptop", 1000, 1600, ["AQ Gamer", "AQ Blade"])],
        "Desktop": [("Personal Desktop", 500, 850, ["AQ Home"]),
                    ("Business Desktop", 600, 950, ["AQ Workstation"])],
    },
    "P & A": {
        "Peripherals": [("Mouse", 12, 45, ["AQ Pro Mouse", "AQ Silent Mouse"]),
                        ("Keyboard", 20, 90, ["AQ Qwerty", "AQ Mechanical"]),
                        ("Graphic Card", 180, 650, ["AQ Mforce Gen X"]),
                        ("Monitor", 140, 420, ["AQ View 24", "AQ View 27"])],
        "Accessories": [("Mouse Pad", 4, 15, ["AQ Glide"]),
                        ("Batteries", 6, 25, ["AQ Charge"]),
                        ("Headphones", 25, 120, ["AQ Sound"])],
    },
    "N & S": {
        "Storage": [("USB Flash Drives", 6, 30, ["AQ Pen Drive"]),
                    ("External Solid State Drives", 60, 220, ["AQ Portable SSD"])],
        "Networking": [("Wi fi extender", 25, 90, ["AQ Wi Power"]),
                       ("Router", 45, 260, ["AQ Mesh"])],
    },
}
VARIANTS = ["Standard", "Plus", "Premium"]
prows, base_price = [], {}
pcode = 1
for division, segs in CATALOG.items():
    for segment, cats in segs.items():
        for category, lo, hi, names in cats:
            for name in names:
                p0 = rng.uniform(lo, hi * 0.8)
                for i, variant in enumerate(VARIANTS[: int(rng.integers(2, 4))]):
                    code_ = f"A{pcode:04d}{i + 1:02d}"
                    prows.append((code_, division, segment, category, name, variant))
                    base_price[code_] = p0 * (1 + 0.18 * i)
                pcode += 1
dim_product = pd.DataFrame(prows, columns=["product_code", "division", "segment", "category", "product", "variant"])

# ------------------------------------------------------------------ dates
# AtliQ's fiscal year runs September to August (FY2022 = Sep 2021 - Aug 2022)
months = pd.date_range("2021-09-01", "2025-08-01", freq="MS")
dim_date = pd.DataFrame({"date": months})
dim_date["fiscal_year"] = (dim_date["date"] + pd.DateOffset(months=4)).dt.year
dim_date["calendar_month"] = dim_date["date"].dt.strftime("%b")
fy_month = ((dim_date["date"].dt.month - 9) % 12) + 1
dim_date["fiscal_quarter"] = "Q" + ((fy_month - 1) // 3 + 1).astype(str)

# ------------------------------------------------------------------ sales
SEASON = {9: 1.15, 10: 1.25, 11: 1.45, 12: 1.4, 1: 0.85, 2: 0.8, 3: 0.9, 4: 0.85, 5: 0.9, 6: 0.95, 7: 1.0, 8: 1.05}
FY_GROWTH = {2022: 1.0, 2023: 1.28, 2024: 1.52, 2025: 1.71}

cust_region = dim_customer.merge(dim_market, on="market").set_index("customer_code")["region"]
cust_size = pd.Series(rng.lognormal(0, 0.6, len(dim_customer)), index=dim_customer["customer_code"])
prod_pop = pd.Series(rng.lognormal(0, 0.5, len(dim_product)), index=dim_product["product_code"])
seg_volume = {"Notebook": 6, "Desktop": 4, "Peripherals": 30, "Accessories": 60, "Storage": 45, "Networking": 20}
prod_seg = dim_product.set_index("product_code")["segment"]

# each customer carries a subset of the catalog
assort = {c: rng.choice(dim_product["product_code"], size=int(rng.integers(12, 30)), replace=False)
          for c in dim_customer["customer_code"]}
records = []
for d, fy in zip(dim_date["date"], dim_date["fiscal_year"]):
    season, growth = SEASON[d.month], FY_GROWTH[fy]
    for c, prods in assort.items():
        cw = cust_size[c] * REGION_WEIGHT[cust_region[c]]
        for p in prods:
            if rng.random() < 0.12:          # not every product ships every month
                continue
            lam = seg_volume[prod_seg[p]] * prod_pop[p] * cw * season * growth
            records.append((d, p, c, int(rng.poisson(lam)) + 1))
sales = pd.DataFrame(records, columns=["date", "product_code", "customer_code", "sold_quantity"])

# Scale FY2025 volume so the scenario lands at about 15% net sales growth over FY2024.
# Applied after the random draws, so every other year stays exactly the same.
FY2025_VOLUME_SCALE = 0.9763
fy25 = (sales["date"] >= "2024-09-01")
sales.loc[fy25, "sold_quantity"] = np.maximum(1, np.round(sales.loc[fy25, "sold_quantity"] * FY2025_VOLUME_SCALE)).astype(int)

# forecast: actuals plus noise, with some customers forecast too high or too low on purpose
bias = pd.Series(rng.normal(0.04, 0.12, len(dim_customer)), index=dim_customer["customer_code"])
noise = rng.normal(0, 0.22, len(sales))
forecast = sales[["date", "product_code", "customer_code"]].copy()
forecast["forecast_quantity"] = np.maximum(
    0, np.round(sales["sold_quantity"] * (1 + bias.reindex(sales["customer_code"]).values + noise))
).astype(int)

# ---------------------------------------------------- price and cost tables
fys = sorted(dim_date["fiscal_year"].unique())
gp, mc = [], []
for p, b in base_price.items():
    for k, fy in enumerate(fys):
        price = b * (1.03 ** k)
        gp.append((p, fy, round(price, 4)))
        mc.append((p, fy, round(price * rng.uniform(0.30, 0.37), 4)))
fact_gross_price = pd.DataFrame(gp, columns=["product_code", "fiscal_year", "gross_price"])
fact_manufacturing_cost = pd.DataFrame(mc, columns=["product_code", "cost_year", "manufacturing_cost"])

fact_pre_invoice = pd.DataFrame(
    [(c, fy, round(rng.uniform(0.12, 0.31), 4)) for c in dim_customer["customer_code"] for fy in fys],
    columns=["customer_code", "fiscal_year", "pre_invoice_discount_pct"])

fact_post_invoice = pd.DataFrame(
    [(c, d, round(rng.uniform(0.18, 0.30), 4), round(rng.uniform(0.04, 0.09), 4))
     for c in dim_customer["customer_code"] for d in months],
    columns=["customer_code", "date", "discounts_pct", "other_deductions_pct"])

fact_freight = pd.DataFrame(
    [(m, fy, round(rng.uniform(0.018, 0.035), 4), round(rng.uniform(0.002, 0.006), 4))
     for m in dim_market["market"] for fy in fys],
    columns=["market", "fiscal_year", "freight_pct", "other_cost_pct"])

# ----------------------------------------------- deliberate data problems
# 1) about 0.5% duplicate sales rows
dups = sales.sample(frac=0.005, random_state=SEED)
sales = pd.concat([sales, dups]).sample(frac=1, random_state=SEED).reset_index(drop=True)
# 2) some missing quantities
sales["sold_quantity"] = sales["sold_quantity"].astype("Int64")
sales.loc[sales.sample(frac=0.002, random_state=SEED + 1).index, "sold_quantity"] = pd.NA
# 3) stray spaces and inconsistent case in customer labels
idx = dim_customer.sample(frac=0.25, random_state=SEED).index
dim_customer.loc[idx, "customer"] = dim_customer.loc[idx, "customer"] + "  "
idx = dim_customer.sample(frac=0.2, random_state=SEED + 2).index
dim_customer.loc[idx, "platform"] = dim_customer.loc[idx, "platform"].str.lower()

# ------------------------------------------------------------------ write
OUT.mkdir(parents=True, exist_ok=True)
files = {
    "dim_market.csv": dim_market, "dim_customer.csv": dim_customer, "dim_product.csv": dim_product,
    "dim_date.csv": dim_date, "fact_sales_monthly.csv": sales, "fact_forecast_monthly.csv": forecast,
    "fact_gross_price.csv": fact_gross_price, "fact_manufacturing_cost.csv": fact_manufacturing_cost,
    "fact_pre_invoice_deductions.csv": fact_pre_invoice, "fact_post_invoice_deductions.csv": fact_post_invoice,
    "fact_freight_cost.csv": fact_freight,
}
for name, df in files.items():
    df.to_csv(OUT / name, index=False, date_format="%Y-%m-%d")
    print(f"{name:38s} {len(df):>8,} rows")
