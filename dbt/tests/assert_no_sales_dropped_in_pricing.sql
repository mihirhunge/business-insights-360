-- Every sales row must survive the price and deduction joins.
-- A missing price or deduction would silently drop revenue.
select
    (select count(*) from {{ ref('stg_sales') }})       as sales_rows,
    (select count(*) from {{ ref('fct_pnl_monthly') }}) as pnl_rows
where (select count(*) from {{ ref('stg_sales') }})
   <> (select count(*) from {{ ref('fct_pnl_monthly') }})
