-- Naive version: P&L by fiscal year and region, straight from the raw tables.
-- Looks up every price, cost and deduction with a separate correlated
-- subquery per sales row, and recomputes the fiscal year in every lookup.
select
    extract(year from s.date + interval 4 month) as fiscal_year,
    m.region,
    sum(s.sold_quantity * (select gp.gross_price from raw.fact_gross_price gp
         where gp.product_code = s.product_code
           and gp.fiscal_year = extract(year from s.date + interval 4 month))) as gross_sales,
    sum(
        s.sold_quantity
        * (select gp.gross_price from raw.fact_gross_price gp
           where gp.product_code = s.product_code
             and gp.fiscal_year = extract(year from s.date + interval 4 month))
        * (1 - (select pre.pre_invoice_discount_pct from raw.fact_pre_invoice_deductions pre
                where pre.customer_code = s.customer_code
                  and pre.fiscal_year = extract(year from s.date + interval 4 month)))
        * (1 - (select post.discounts_pct + post.other_deductions_pct
                from raw.fact_post_invoice_deductions post
                where post.customer_code = s.customer_code and post.date = s.date))
    ) as net_sales
from raw.fact_sales_monthly s
join raw.dim_customer c on c.customer_code = s.customer_code
join raw.dim_market m on m.market = c.market
group by 1, 2
order by 1, 2;
