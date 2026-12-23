# ToteSys Executive BI Dashboard (Apache Superset + IBCS 2.0)

This directory contains the semantic SQL views, local Docker Compose sandbox, and exported Apache Superset dashboard bundle for the **ToteSys Executive Dashboard**, styled to **IBCS 2.0** standards.

---

## Dashboard Overview

* **Global Controls:** Single-currency selector (`GBP`, `USD`, `EUR` — prevents mixed-currency aggregation per IBCS `UN 2.2`) and interactive `Reporting Period` date range filter.
* **Executive KPIs & Period Banner:** Dynamic reporting period header (`Reporting Period`), `Cumulative Gross Contribution (kGBP)`, `Latest MoM Variance (Δ kGBP)`, and `Period Variance (Δ%)`.
* **Monthly Gross Contribution Bridge:** Stacked MoM relative variance (`ΔPM%` in IBCS Green `#008E46` / Red `#E00000`) over a monthly Gross Contribution Waterfall bridge (`monthly_contribution`).
* **Salesperson & Delivery Location Performance:** 3-tier Zebra BI layout (`AC vs. PM` horizontal bars + `ΔPM` absolute variance + `ΔPM%` relative variance) powered by `vw_top_salespeople` and `vw_location_pareto`.
* **Working Capital & Cash Collection:** Open accounts receivable aging buckets (`vw_aged_receivables`) and 2-tier Weighted Days to Collection / DSO (`vw_days_to_collection`) with inverted IBCS variance colors (`< 0` faster collection = Green, `> 0` slower collection = Red).

---

## Directory Structure

```text
superset_local/
├── docker-compose.yml              # Local PostgreSQL + Apache Superset stack
├── superset_config.py              # Custom IBCS 2.0 color palettes & security config
├── deploy_rds_views.sh             # One-command deployment script for AWS RDS
├── init_db/
│   ├── 01_schema.sql               # Local star-schema DDL & sample seed data
│   ├── 02_views.sql                # monthly_contribution semantic view
│   ├── 03_views_pareto_sales.sql   # vw_location_pareto & vw_top_salespeople
│   └── 04_views_working_capital.sql # vw_aged_receivables & vw_days_to_collection
└── dashboards/
    └── totesys_executive/          # Unzipped Superset dashboard export bundle
```

---

## 1. Quick Start (Local Docker Sample Warehouse)

1. **Start PostgreSQL and Apache Superset:**

   ```bash
   cd superset_local
   docker compose up -d
   ```

2. **Open Superset:** Navigate to **`http://localhost:8088`** and sign in (`admin` / `admin`).
3. **Import the Dashboard Bundle (first-time setup):**
   * Zip the exported folder (`zip -r totesys_executive.zip dashboards/totesys_executive/`).
   * In Superset, go to **Dashboards → Import** (top right) and upload `totesys_executive.zip`.
   * Open **`ToteSys Executive Dashboard`**.

---

## 2. Connecting to Live AWS RDS PostgreSQL (`warehouse` Schema)

The production OLAP tables on AWS RDS live under the **`warehouse`** schema (`warehouse.fact_sales_order`, `warehouse.fact_purchase_order`, `warehouse.fact_payment`, and `warehouse.dim_*`), while Superset datasets query semantic views in **`public`**.

1. **Deploy the Semantic Views to RDS:**
   Ensure your IP is whitelisted on port `5432` in the RDS Security Group, then run `deploy_rds_views.sh` (which sets `search_path TO public, warehouse` so all views build in `public` while reading from `warehouse`):

   ```bash
   cd superset_local
   chmod +x deploy_rds_views.sh
   export RDS_HOST="https://amazonaws.com"
   export RDS_USER="postgres"
   export RDS_DB="postgres"
   export PGPASSWORD="<YOUR_RDS_PASSWORD>"
   ./deploy_rds_views.sh
   ```

2. **Point Superset's `totesys_dw` Connection to RDS:**
   * In Superset, go to **Settings (`⚙`) → Database Connections → Edit `totesys_dw`**.
   * Update the **SQLAlchemy URI** to:

     ```text
     postgresql+psycopg2://<RDS_USER>:<RDS_PASSWORD>@<RDS_HOST>:5432/postgres?sslmode=require
     ```

   * Click **Test Connection** → **Finish**, then click **`...` → Force refresh** on **`ToteSys Executive Dashboard`**.
