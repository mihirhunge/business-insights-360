-- Profit and loss at month x product x customer grain.
-- gross sales -> pre-invoice deductions -> net invoice sales
-- -> post-invoice deductions -> net sales -> COGS -> gross margin
with p as (
    select * from {{ ref('int_sales_priced') }}
)

select
    month_date,
    fiscal_year,
    product_code,
    customer_code,
    market,
    sold_quantity,
    gross_price,
    gross_sales,
    pre_invoice_deduction,
    net_invoice_sales,
    net_invoice_sales * post_invoice_pct                           as post_invoice_deduction,
    net_invoice_sales * (1 - post_invoice_pct)                     as net_sales,
    net_invoice_sales * (1 - post_invoice_pct) * freight_pct       as freight_cost,
    manufacturing_cost,
    manufacturing_cost
        + net_invoice_sales * (1 - post_invoice_pct) * freight_pct as total_cogs,
    net_invoice_sales * (1 - post_invoice_pct)
        - manufacturing_cost
        - net_invoice_sales * (1 - post_invoice_pct) * freight_pct as gross_margin
from p
