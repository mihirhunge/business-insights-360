-- Role-based access for the AtliQ warehouse on Snowflake.
-- Not run by the local DuckDB build; apply it once when deploying to Snowflake.
--
--   LOADER        writes raw data (used by etl/etl.py)
--   TRANSFORMER   builds dbt models (staging, intermediate, marts)
--   ANALYST       reads marts only, for dashboards and ad hoc SQL
--   FINANCE       ANALYST plus the full P&L table
--   SALES_APAC    reads P&L rows for the APAC region only (row access policy)

use role securityadmin;

create role if not exists loader;
create role if not exists transformer;
create role if not exists analyst;
create role if not exists finance;
create role if not exists sales_apac;

grant role analyst to role finance;
grant role analyst to role sales_apac;

use role sysadmin;
create database if not exists atliq;
create schema if not exists atliq.raw;
create schema if not exists atliq.staging;
create schema if not exists atliq.intermediate;
create schema if not exists atliq.marts;

grant usage on warehouse analytics_wh to role loader;
grant usage on warehouse analytics_wh to role transformer;
grant usage on warehouse analytics_wh to role analyst;

grant usage on database atliq to role loader;
grant usage on database atliq to role transformer;
grant usage on database atliq to role analyst;

-- loader: raw only
grant all on schema atliq.raw to role loader;

-- transformer: read raw, own the modeled schemas
grant usage on schema atliq.raw to role transformer;
grant select on all tables in schema atliq.raw to role transformer;
grant select on future tables in schema atliq.raw to role transformer;
grant all on schema atliq.staging to role transformer;
grant all on schema atliq.intermediate to role transformer;
grant all on schema atliq.marts to role transformer;

-- analyst: marts only
grant usage on schema atliq.marts to role analyst;
grant select on all tables in schema atliq.marts to role analyst;
grant select on future tables in schema atliq.marts to role analyst;

-- regional sales teams only see their own region's P&L rows
create or replace row access policy atliq.marts.region_policy
as (market varchar) returns boolean ->
    current_role() in ('FINANCE', 'TRANSFORMER', 'SYSADMIN')
    or (current_role() = 'SALES_APAC'
        and market in (select market from atliq.marts.dim_customer where region = 'APAC'));

alter table atliq.marts.fct_pnl_monthly add row access policy atliq.marts.region_policy on (market);
