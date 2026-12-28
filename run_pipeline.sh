#!/usr/bin/env bash
# Rebuild everything from scratch: data -> warehouse -> dbt models and tests -> exports.
set -euo pipefail
cd "$(dirname "$0")"

python scripts/generate_data.py
rm -f warehouse/atliq.duckdb
python etl/etl.py
(cd dbt && dbt build --profiles-dir .)
python scripts/export_marts_csv.py
python scripts/export_dashboard_data.py
python scripts/benchmark_sql.py

echo
echo "Done. Open docs/index.html in a browser to see the dashboard."
