-- Forecast accuracy by customer and fiscal year.
-- net_error > 0 means AtliQ forecast more than it sold (excess inventory risk);
-- net_error < 0 means it forecast too little (out-of-stock risk).
with joined as (
    select
        coalesce(f.customer_code, s.customer_code) as customer_code,
        coalesce(f.fiscal_year, s.fiscal_year)     as fiscal_year,
        coalesce(f.forecast_quantity, 0)           as forecast_quantity,
        coalesce(s.sold_quantity, 0)               as sold_quantity
    from {{ ref('stg_forecast') }} f
    full outer join {{ ref('stg_sales') }} s
        on  f.customer_code = s.customer_code
        and f.product_code  = s.product_code
        and f.month_date    = s.month_date
),

agg as (
    select
        customer_code,
        fiscal_year,
        sum(forecast_quantity)                         as forecast_quantity,
        sum(sold_quantity)                             as sold_quantity,
        sum(forecast_quantity - sold_quantity)         as net_error,
        sum(abs(forecast_quantity - sold_quantity))    as abs_error
    from joined
    group by 1, 2
)

select
    a.*,
    c.customer,
    c.market,
    c.region,
    a.net_error * 1.0 / nullif(a.forecast_quantity, 0)                      as net_error_pct,
    greatest(0, 1 - a.abs_error * 1.0 / nullif(a.forecast_quantity, 0))     as forecast_accuracy
from agg a
join {{ ref('stg_customers') }} c on a.customer_code = c.customer_code
