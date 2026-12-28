select customer_code, cast(date as date) as month_date,
       cast(discounts_pct as double) as discounts_pct,
       cast(other_deductions_pct as double) as other_deductions_pct
from {{ source('raw', 'fact_post_invoice_deductions') }}
