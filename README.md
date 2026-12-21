# ToteSys Sales Data Pipeline

This project will use Python, SQL and AWS to turn operational data from [ToteSys](https://dbdiagram.io/d/6332fecf7b3d2034ffcaaa92) into a sales data warehouse. The goal is to make source changes available for analysis within **30 minutes**.


## Installation

These setup instructions assume Ubuntu or Ubuntu running in WSL. After cloning, run project commands from the `de-project-specification` folder.

### Part 1: Setup

Clone the repository, install dependencies, create a Python virtual environment and configure database access for development and testing.

#### 1. Fork and clone
Open the `de-project-specification` repository on GitHub and select **Fork** to create a copy under your GitHub account.

Clone your fork, replacing `YOUR_USERNAME` with your GitHub username:
```bash
git clone https://github.com/YOUR_USERNAME/de-project-specification.git
cd de-project-specification
```

#### 2. Install system dependencies (Ubuntu/WSL)
```bash
sudo apt install zip
```

#### 3. Set up with Make
Run these **from the project's root directory**, in this order:
```bash
make requirements && source .venv/bin/activate  # Create .venv, install dependencies and activate it
make create-envs                               # Create .env.development and .env.test files
```

The Makefile temporarily activates `.venv` when running Python commands. Once Make finishes, the temporary shell closes, so you must activate `.venv` separately to keep it active in your terminal.

**Source database
Northcoders provides read-only access to ToteSys, a PostgreSQL database hosted on Amazon RDS in London (`eu-west-2`). You can connect directly without creating or seeding a local copy.

#### 4. Configure environment variables
Update `.env.development` with your read-only ToteSys database credentials:
```env
PGDATABASE=totesys
PGHOST=
PGPORT=
PGUSER=
PGPASSWORD=
```

Configure `.env.test` separately for the test database.

Ensure both environment files are included in `.gitignore` to prevent credentials from being committed to GitHub.

### Part 2: Checks

Verify the virtual environment and ToteSys connection, then run automated tests and code quality checks.

#### 1. Verify the virtual environment
```bash
python -c "import sys; print('Using a venv:', sys.prefix != sys.base_prefix); print('Python path:', sys.executable)"
```

Expected output:
```text
Using a venv: True
Python path: /path/to/de-project-specification/.venv/bin/python
```

#### 2. Check the ToteSys connection with psql
Run this command in your terminal and enter the ToteSys password when prompted.
```bash
psql -h nc-data-eng-totesys-production.chpsczt8h1nu.eu-west-2.rds.amazonaws.com -U project_team_01 -d totesys
```

At the `totesys=>` prompt, run these commands without semicolons.
```text
\conninfo
\dt
```

Check that `\conninfo` shows the `totesys` database and `\dt` lists all 11 source tables.

Optionally save the table list, `sales_order` structure and five sample rows. This overwrites `database_review.txt` if it exists.
```sql
\o database_review.txt
\dt
\d sales_order
SELECT * FROM sales_order LIMIT 5;
\o
```

The final `\o` restores terminal output.
Enter `\q` to return to the shell before running the project checks.

#### 3. Run project checks
Choose the command for the checks you want to run. Use `make run-checks-fix` only if you want to apply automatic fixes.
```bash
make run-tests      # Run tests with a minimum coverage requirement of 91%
make run-checks     # Run security, formatting, linting, SQL and test checks
make run-checks-fix # Automatically fix formatting and linting issues, then run all checks
```

### Part 3: AWS Infrastructure Setup

Use Terraform to set up the shared S3 buckets, ingestion Lambda, dependency layer and IAM permissions. If the team has already deployed the pipeline, skip to **Part 4** to run ingestion.

#### 1. Access the shared AWS Console
1. Sign in to your AWS account. In the top-right account menu, choose **Switch role** or **Add session → Switch role** if multi-session support is enabled.
2. Enter account ID `240837126900` and role `ETLPipelineTeamRole`, then choose **Switch Role**. Your AWS identity needs permission to assume this role.
3. Confirm the shared account is active and select **Europe (London) — `eu-west-2`**.

#### 2. Check AWS access and prerequisites
- Before deploying, check the following:
- AWS account and identity using `aws sts get-caller-identity`.
- **IAM role** permissions.
- Terraform state bucket and **Secrets Manager** access.

#### 3. Build the Lambda layer and review the plan
From the project root with `.venv` active, build `layer_build/ingestion_deps.zip` before validating Terraform.
```bash
chmod +x scripts/build_layer.sh
./scripts/build_layer.sh

cd tf-infra
terraform init
terraform fmt
terraform validate
terraform plan
```

#### 4. Deploy the reviewed changes
**Applying changes affects the whole team's AWS environment.** Stop if the plan shows unexpected changes, replacements or deletions, especially removal of the ingestion schedule or its IAM role.

If the team intends to deploy these changes, run the following from `tf-infra` and review the plan again before confirming.
```bash
terraform apply
cd ..
```





### Part 4: Data Extraction and Ingestion

AWS Lambda checks all 11 ToteSys tables for new or updated records since each table's last saved timestamp (checkpoint). It uploads one CSV per changed table to the shared S3 bucket. If nothing has changed, no new CSVs are created.

After processing all 11 tables successfully, Lambda updates `state/last_updated.json` in S3. Only tables with a new CSV get a new checkpoint.

#### 1. Extract data from ToteSys with brief test
Open **AWS Lambda → Functions → `etl-ingestion-lambda` → Test**. Enter `{}` as the event JSON and choose **Test**.

#### 2. Verify the uploads in S3
Open the `etl-ingestion-*` bucket in S3. Check the table folders for CSVs with the run's UTC timestamp, then check the corresponding timestamps in `state/last_updated.json`.

Example S3 bucket structure
```text
etl-ingestion-*/
├── currency/
│   ├── currency_20261215_080000.csv
│   └── currency_20261215_081500.csv
├── staff/
│   └── staff_20261215_080000.csv
├── sales_order/
│   └── sales_order_20261215_080000.csv
└── state/
    └── last_updated.json
```
