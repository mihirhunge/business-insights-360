-- Customers whose forecasts were furthest off in the latest fiscal year,
-- tagged by the kind of supply risk the error creates.
select
    customer,
    market,
    forecast_quantity,
    sold_quantity,
    round(100 * net_error_pct, 1)       as net_error_pct,
    round(100 * forecast_accuracy, 1)   as forecast_accuracy_pct,
    case
        when abs(net_error_pct) < 0.03 then 'On target'
        when net_error_pct > 0         then 'Excess inventory'
        else 'Out of stock risk'
    end                                 as risk
from marts.fct_forecast_accuracy
where fiscal_year = (select max(fiscal_year) from marts.fct_forecast_accuracy)
order by forecast_accuracy
limit 10;
