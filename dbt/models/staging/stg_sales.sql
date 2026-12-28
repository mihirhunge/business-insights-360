select
    cast(date as date)            as month_date,
    {{ fiscal_year('cast(date as date)') }} as fiscal_year,
    product_code,
    customer_code,
    cast(sold_quantity as int)    as sold_quantity
from {{ source('raw', 'fact_sales_monthly') }}
