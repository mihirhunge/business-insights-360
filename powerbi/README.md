# Power BI build kit

Everything you need to rebuild the Business Insights 360 report in Power BI Desktop.
The web version in `docs/` shows the same four views.

## 1. Load the data (5 min)

1. Run `run_pipeline.sh` from the repo root (or use the CSVs already in `data/marts/`).
2. Power BI Desktop: **Get Data > Text/CSV**, load all five files in `data/marts/`.
3. In Power Query, set `month_date` to Date and `customer_code` / `product_code` to Text.

## 2. Model (5 min)

Model view, create these relationships (many-to-one, single direction):

| From | To |
|---|---|
| `fct_pnl_monthly[customer_code]` | `dim_customer[customer_code]` |
| `fct_pnl_monthly[product_code]` | `dim_product[product_code]` |
| `fct_pnl_monthly[month_date]` | `dim_date[month_date]` |
| `fct_forecast_accuracy[customer_code]` | `dim_customer[customer_code]` |

Mark `dim_date` as the date table (using `month_date`). Sort `dim_date[calendar_month]` by `month_date`.

## 3. Measures and theme (10 min)

1. **Home > Enter data**, create an empty table named `_Measures`.
2. Add each measure from `measures.dax`.
3. **View > Themes > Browse for themes**, pick `atliq_theme.json`.

## 4. Pages (30 to 40 min)

Put a **fiscal year** slicer (`dim_date[fiscal_year]`, single select, tile style) and a
**region** slicer (`dim_customer[region]`) at the top of every page, and sync them across pages.

**Executive**
- 4 cards: Net Sales, Gross Margin %, Units Sold, Forecast Accuracy (subtitle: YoY measure)
- Line chart: `dim_date[calendar_month]` on axis, Net Sales and Net Sales LY
- Bar chart: Net Sales by `dim_customer[region]`
- Two tables: top 5 products and top 5 customers (Top N filter on Net Sales)

**Finance**
- Matrix P&L: rows from a small disconnected table of line items, or one row per measure
  (Gross Sales down to Gross Margin), columns: value, LY, change, change %
- Bar chart: Net Sales by `dim_product[segment]`
- Line chart: Gross Margin % and Gross Margin % LY by month

**Sales**
- Table: customer, market, platform, channel, Net Sales, Net Sales YoY %, Gross Margin %
  (conditional formatting: data bars on Gross Margin %)
- Bar chart: top 12 markets by Net Sales

**Supply chain**
- 4 cards: Forecast Accuracy, Net Error, Abs Error, Forecast Qty
- Table: customer, market, Forecast Qty, Sold Qty, Net Error %, Forecast Accuracy, Risk
  (sort by Forecast Accuracy ascending)

## 5. Screenshots

Export each page (**File > Export > PDF**, or take screenshots) and save them to
`powerbi/screenshots/` as `executive.png`, `finance.png`, `sales.png`, `supply_chain.png`.
Then add them to the main README under "Power BI version".
