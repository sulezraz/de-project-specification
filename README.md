# ToteSys Sales Data Pipeline

This project will use Python, SQL and AWS to turn operational data from [ToteSys](https://dbdiagram.io/d/6332fecf7b3d2034ffcaaa92) into a sales data warehouse. The goal is to make source changes available for analysis within **30 minutes**.


## Installation

These setup instructions assume Ubuntu or Ubuntu running in WSL. After cloning, run project commands from the `de-project-specification` folder.

### Part 1: Setup

#### 1. Fork and clone
Open the `de-project-specification` repository on GitHub and select **Fork** to create a copy under your GitHub account.

Clone your fork, replacing `YOUR_USERNAME` with your GitHub username:
```bash
git clone https://github.com/YOUR_USERNAME/de-project-specification.git
cd de-project-specification
```

#### #### 2. Set up with Make
Run these **from the project's root directory**, in this order:
```bash
make requirements && source .venv/bin/activate  # Create .venv, install dependencies and activate it
make create-envs                               # Create .env.development and .env.test files
```

The Makefile temporarily activates `.venv` when running Python commands. Once Make finishes, the temporary shell closes, so you must activate `.venv` separately to keep it active in your terminal.

Verify that the virtual environment is active:
```bash
python -c "import sys; print('Using a venv:', sys.prefix != sys.base_prefix); print('Python path:', sys.executable)"
```

Expected output:
```text
Using a venv: True
Python path: /path/to/de-project-specification/.venv/bin/python
```


#### 3. Configure environment variables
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

#### 4. Run project checks
Once the source code and tests are in place, run:
```bash
make run-tests      # Run tests with a minimum coverage requirement of 91%
make run-checks     # Run security, formatting, linting, SQL and test checks
make run-checks-fix # Automatically fix formatting and linting issues, then run all checks
```

### Part 2: Data Extraction and Ingestion

#### 1. Provision AWS infrastructure

Ensure your AWS credentials are configured before deploying the infrastructure.

From the project's root directory, run:

```bash
cd tf-infra
terraform init
terraform plan
terraform apply
cd ..
```

Terraform provisions the S3 ingestion and processed buckets required for the data pipeline.

#### 2. Extract data from ToteSys

From the project's root directory, run:

```bash
make extract
```

The extraction process connects to the ToteSys PostgreSQL database using Psycopg and extracts records from all 11 source tables.

The extracted data is stored in CSV format within the data/raw/ directory, with column headers dynamically retrieved from the database.

#### 3. Ingest data into S3

From the project's root directory, run:

```bash
make ingest
```

The Makefile automatically:

Activates the Python virtual environment.

Retrieves the ingestion bucket name from Terraform outputs.

Sets the DATA_BUCKET environment variable.

Executes the ingestion script.

There is no need to manually configure the bucket name or export the environment variable. This ensures the ingestion process remains compatible when AWS infrastructure is destroyed and recreated.

Files are uploaded using Boto3 and organised into folders corresponding to their source tables.

Each uploaded CSV file includes a UTC timestamp.

File naming convention:

<table_name>_YYYYMMDD_HHMMSS.csv

Example S3 bucket structure:

etl-ingestion-*/
├── currency/
│   ├── currency_20261215_080000.csv
│   └── currency_20261215_081500.csv
├── staff/
│   └── staff_20261215_080000.csv
└── sales_order/
    └── sales_order_20261215_080000.csv

Timestamped filenames allow historical extractions to be retained, provided each filename is unique.