-- AtliQ's fiscal year starts in September: Sep 2021 belongs to FY2022.
{% macro fiscal_year(date_column) -%}
    extract(year from {{ dbt.dateadd('month', 4, date_column) }})
{%- endmacro %}
