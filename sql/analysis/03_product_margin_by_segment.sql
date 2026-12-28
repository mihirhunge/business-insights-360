-- Net sales and gross margin % by segment and division, latest fiscal year.
select
    d.division,
    d.segment,
    round(sum(p.net_sales) / 1e6, 2)                       as net_sales_m,
    round(100 * sum(p.gross_margin) / sum(p.net_sales), 1) as gross_margin_pct,
    sum(p.sold_quantity)                                   as units
from marts.fct_pnl_monthly p
join marts.dim_product d using (product_code)
where p.fiscal_year = (select max(fiscal_year) from marts.fct_pnl_monthly)
group by 1, 2
order by net_sales_m desc;
