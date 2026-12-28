select * from {{ ref('fct_forecast_accuracy') }}
where forecast_accuracy < 0 or forecast_accuracy > 1
