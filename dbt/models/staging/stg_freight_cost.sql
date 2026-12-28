select market, cast(fiscal_year as int) as fiscal_year,
       cast(freight_pct as double) as freight_pct,
       cast(other_cost_pct as double) as other_cost_pct
from {{ source('raw', 'fact_freight_cost') }}
