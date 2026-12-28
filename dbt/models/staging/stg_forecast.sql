select
    cast(date as date)              as month_date,
    {{ fiscal_year('cast(date as date)') }} as fiscal_year,
    product_code,
    customer_code,
    cast(forecast_quantity as int)  as forecast_quantity
from {{ source('raw', 'fact_forecast_monthly') }}
