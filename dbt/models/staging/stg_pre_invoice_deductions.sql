select customer_code, cast(fiscal_year as int) as fiscal_year,
       cast(pre_invoice_discount_pct as double) as pre_invoice_discount_pct
from {{ source('raw', 'fact_pre_invoice_deductions') }}
