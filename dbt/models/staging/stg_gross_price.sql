select product_code, cast(fiscal_year as int) as fiscal_year, cast(gross_price as double) as gross_price
from {{ source('raw', 'fact_gross_price') }}
