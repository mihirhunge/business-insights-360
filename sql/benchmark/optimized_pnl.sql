-- Optimized version: the same result with set-based joins.
-- Fiscal year is computed once, each lookup table is joined once,
-- and the deduction rates are applied in a single pass.
with sales as (
    select
        s.*,
        extract(year from s.date + interval 4 month) as fiscal_year
    from raw.fact_sales_monthly s
)
select
    s.fiscal_year,
    m.region,
    sum(s.sold_quantity * gp.gross_price) as gross_sales,
    sum(s.sold_quantity * gp.gross_price
        * (1 - pre.pre_invoice_discount_pct)
        * (1 - post.discounts_pct - post.other_deductions_pct)) as net_sales
from sales s
join raw.dim_customer c                  on c.customer_code = s.customer_code
join raw.dim_market m                    on m.market = c.market
join raw.fact_gross_price gp             on gp.product_code = s.product_code and gp.fiscal_year = s.fiscal_year
join raw.fact_pre_invoice_deductions pre on pre.customer_code = s.customer_code and pre.fiscal_year = s.fiscal_year
join raw.fact_post_invoice_deductions post on post.customer_code = s.customer_code and post.date = s.date
group by 1, 2
order by 1, 2;
