-- Each step of the P&L must add up. Returns rows where it doesn't.
select *
from {{ ref('fct_pnl_monthly') }}
where abs(gross_sales - pre_invoice_deduction - net_invoice_sales) > 0.01
   or abs(net_invoice_sales - post_invoice_deduction - net_sales) > 0.01
   or abs(net_sales - total_cogs - gross_margin) > 0.01
