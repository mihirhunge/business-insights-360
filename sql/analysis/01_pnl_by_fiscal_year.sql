-- P&L by fiscal year with year-over-year growth.
-- Run against the warehouse after `dbt build`.
with fy as (
    select
        fiscal_year,
        sum(gross_sales)            as gross_sales,
        sum(pre_invoice_deduction)  as pre_invoice_deduction,
        sum(net_invoice_sales)      as net_invoice_sales,
        sum(post_invoice_deduction) as post_invoice_deduction,
        sum(net_sales)              as net_sales,
        sum(total_cogs)             as total_cogs,
        sum(gross_margin)           as gross_margin
    from marts.fct_pnl_monthly
    group by fiscal_year
)
select
    fiscal_year,
    round(gross_sales / 1e6, 2)                                       as gross_sales_m,
    round(net_sales / 1e6, 2)                                         as net_sales_m,
    round(gross_margin / 1e6, 2)                                      as gross_margin_m,
    round(100 * gross_margin / net_sales, 1)                          as gross_margin_pct,
    round(100 * (net_sales / lag(net_sales) over (order by fiscal_year) - 1), 1) as net_sales_yoy_pct
from fy
order by fiscal_year;
