select product_code, cast(cost_year as int) as fiscal_year, cast(manufacturing_cost as double) as manufacturing_cost
from {{ source('raw', 'fact_manufacturing_cost') }}
