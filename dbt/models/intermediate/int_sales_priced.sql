-- Price every sales row and apply the full deduction and cost waterfall.
-- Grain: month x product x customer.
with sales as (
    select * from {{ ref('stg_sales') }}
),

priced as (
    select
        s.month_date,
        s.fiscal_year,
        s.product_code,
        s.customer_code,
        c.market,
        s.sold_quantity,
        gp.gross_price,
        s.sold_quantity * gp.gross_price                     as gross_sales,
        pre.pre_invoice_discount_pct,
        post.discounts_pct + post.other_deductions_pct       as post_invoice_pct,
        fr.freight_pct + fr.other_cost_pct                   as freight_pct,
        s.sold_quantity * mc.manufacturing_cost              as manufacturing_cost
    from sales s
    join {{ ref('stg_customers') }} c
        on s.customer_code = c.customer_code
    join {{ ref('stg_gross_price') }} gp
        on s.product_code = gp.product_code and s.fiscal_year = gp.fiscal_year
    join {{ ref('stg_manufacturing_cost') }} mc
        on s.product_code = mc.product_code and s.fiscal_year = mc.fiscal_year
    join {{ ref('stg_pre_invoice_deductions') }} pre
        on s.customer_code = pre.customer_code and s.fiscal_year = pre.fiscal_year
    join {{ ref('stg_post_invoice_deductions') }} post
        on s.customer_code = post.customer_code and s.month_date = post.month_date
    join {{ ref('stg_freight_cost') }} fr
        on c.market = fr.market and s.fiscal_year = fr.fiscal_year
)

select
    *,
    gross_sales * pre_invoice_discount_pct                          as pre_invoice_deduction,
    gross_sales * (1 - pre_invoice_discount_pct)                    as net_invoice_sales
from priced
