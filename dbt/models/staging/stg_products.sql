select
    product_code,
    division,
    segment,
    category,
    product,
    variant,
    product || ' (' || variant || ')' as product_name
from {{ source('raw', 'dim_product') }}
