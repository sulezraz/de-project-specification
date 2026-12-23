#!/usr/bin/env bash
set -euo pipefail

: "${RDS_HOST:?Set RDS_HOST}"
: "${RDS_USER:=postgres}"
: "${RDS_DB:=postgres}"
: "${RDS_PORT:=5432}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

psql -h "$RDS_HOST" -p "$RDS_PORT" -U "$RDS_USER" -d "$RDS_DB" -v ON_ERROR_STOP=1 <<SQL
SET search_path TO public, warehouse;
\i ${SCRIPT_DIR}/init_db/02_views.sql
\i ${SCRIPT_DIR}/init_db/03_views_pareto_sales.sql
\i ${SCRIPT_DIR}/init_db/04_views_working_capital.sql
SQL

echo "All BI semantic views deployed to public (reading from warehouse) successfully."
