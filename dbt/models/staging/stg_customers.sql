select
    c.customer_code,
    c.customer,
    c.platform,
    c.channel,
    c.market,
    m.sub_zone,
    m.region
from {{ source('raw', 'dim_customer') }} c
left join {{ source('raw', 'dim_market') }} m on c.market = m.market
