select
    cast(date as date)       as month_date,
    cast(fiscal_year as int) as fiscal_year,
    fiscal_quarter,
    calendar_month
from {{ source('raw', 'dim_date') }}
