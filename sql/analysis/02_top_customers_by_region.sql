-- Top 3 customers by net sales in each region for the latest fiscal year,
-- with each customer's share of its region.
with latest as (select max(fiscal_year) as fy from marts.fct_pnl_monthly),
cust as (
    select c.region, c.customer, c.market, sum(p.net_sales) as net_sales
    from marts.fct_pnl_monthly p
    join marts.dim_customer c using (customer_code)
    where p.fiscal_year = (select fy from latest)
    group by 1, 2, 3
),
ranked as (
    select *,
        rank() over (partition by region order by net_sales desc)           as rnk,
        net_sales / sum(net_sales) over (partition by region)               as region_share
    from cust
)
select region, rnk, customer, market,
       round(net_sales / 1e6, 2) as net_sales_m,
       round(100 * region_share, 1) as pct_of_region
from ranked
where rnk <= 3
order by region, rnk;
