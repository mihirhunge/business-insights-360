-- Monthly net sales with a fiscal-year-to-date running total
-- and a 3-month moving average.
with m as (
    select month_date, fiscal_year, sum(net_sales) as net_sales
    from marts.fct_pnl_monthly
    group by 1, 2
)
select
    month_date,
    fiscal_year,
    round(net_sales / 1e6, 2) as net_sales_m,
    round(sum(net_sales) over (partition by fiscal_year order by month_date) / 1e6, 2) as fytd_net_sales_m,
    round(avg(net_sales) over (order by month_date rows between 2 preceding and current row) / 1e6, 2) as moving_avg_3m_m
from m
order by month_date;
