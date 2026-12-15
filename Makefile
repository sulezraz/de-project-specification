# ── Project configuration ────────────────────────────────────────
PROJECT_NAME = totesys-data-pipeline
REGION = eu-west-2
PYTHON_INTERPRETER = python3
WD = $(shell pwd)
PYTHONPATH = ${WD}:${WD}/src
SHELL := /bin/bash
PROFILE = default
PIP := pip

# Minimum test coverage required to pass (MVP requires over 90%).
COVERAGE_MIN ?= 91

SQL_DIALECT ?= postgres
SQL_PATH ?= .
SQL_RULES ?= layout,capitalisation,RF06,AM05,AL01,AL02,RF02

# ------------------------------------------------------------------------------------------------------------------------------
# VIRTUAL ENVIRONMENT & REQUIREMENTS
# ── Create the virtual environment and install requirements ───────
.PHONY: create-environment requirements

# Create the .venv virtual environment only if it does not already exist.
create-environment:
	@echo ">>> Checking Python version"
	$(PYTHON_INTERPRETER) --version
	@if [ ! -f .venv/bin/activate ]; then \
		echo ">>> Creating virtual environment..."; \
		$(PYTHON_INTERPRETER) -m venv .venv; \
	else \
		echo ">>> Virtual environment already exists."; \
	fi

# Store the command used to activate the virtual environment.
ACTIVATE_ENV := source .venv/bin/activate

# Temporarily activate .venv and execute the command passed as $1.
define execute_in_env
	$(ACTIVATE_ENV) && $1
endef

# Create .venv, temporarily activate it, install dependencies and verify activation.
requirements: create-environment
	@$(ACTIVATE_ENV) && \
	python -m pip install -r ./requirements.txt

# ------------------------------------------------------------------------------------------------------------------------------


# ── Create development and test environment files ────────────────
# Only create missing files so existing credentials are preserved.
create-dev-env: .env.development

.env.development:
	@echo ">>> Creating .env.development for the totesys database..."
	@umask 077; printf '%s\n' 'PGDATABASE=totesys' 'PGHOST=' 'PGPORT=' 'PGUSER=' 'PGPASSWORD=' > $@

create-test-env: .env.test

.env.test:
	@echo ">>> Creating .env.test for the totesys_test database..."
	@umask 077; printf '%s\n' 'PGDATABASE=totesys_test' 'PGHOST=localhost' 'PGPORT=' 'PGUSER=' 'PGPASSWORD=' > $@

create-envs: create-dev-env create-test-env

# ── Data extraction and ingestion ───────────────────────────────
.PHONY: extract ingest

# Extract records from ToteSys and save them locally as CSV files.
extract:
	$(call execute_in_env, python -m src.extract)

# Retrieve the ingestion bucket name and upload CSV files to S3.
ingest:
	$(call execute_in_env, DATA_BUCKET=$$(terraform -chdir=tf-infra output -raw ingestion_bucket_name) && export DATA_BUCKET && python -m src.raw_ingest)


# ── Run security scanning and Python formatting ──────────────────
.PHONY: security-test audit check-black run-black run-ruff run-ruff-fix

# Scan Python source code for high-severity security vulnerabilities.
security-test:
	$(call execute_in_env, bandit -lll -r src)

# Check installed dependencies for known security vulnerabilities.
audit:
	$(call execute_in_env, pip-audit)

# Check Python formatting without modifying files.
check-black:
	$(call execute_in_env, black --check .)

# Automatically format Python files using Black.
run-black:
	$(call execute_in_env, black .)

# Check Python files for linting violations without modifying files.
run-ruff:
	$(call execute_in_env, ruff check .)

# Automatically correct fixable Python linting violations.
run-ruff-fix:
	$(call execute_in_env, ruff check --fix-only .)


# ── Lint and fix SQL ────────────────────────────────────────────
.PHONY: run-sql-lint run-sql-format

# Check SQL files against SQL_RULES without modifying files.
run-sql-lint:
	$(call execute_in_env, sqlfluff lint --dialect $(SQL_DIALECT) --rules $(SQL_RULES) "$(SQL_PATH)")

# Automatically correct fixable SQL_RULES violations, including formatting and unnecessary quotes.
run-sql-format:
	$(call execute_in_env, sqlfluff fix --dialect $(SQL_DIALECT) --rules $(SQL_RULES) "$(SQL_PATH)")


# ── Run tests and check code coverage ───────────────────────────
.PHONY: unit-test check-coverage run-tests

# Run all unit tests and display individual test results.
unit-test:
	$(call execute_in_env, PYTHONPATH="${PYTHONPATH}" pytest -v)

# Run tests, display uncovered lines and enforce the minimum coverage threshold.
check-coverage:
	$(call execute_in_env, PYTHONPATH="${PYTHONPATH}" pytest -v --cov=src --cov-report=term-missing --cov-fail-under=$(COVERAGE_MIN))

# Run all tests with coverage reporting.
run-tests: check-coverage


# ── Run all project checks ──────────────────────────────────────
.PHONY: run-checks run-checks-fix

# Run security, formatting, linting, SQL and test checks without modifying source files.
run-checks: security-test audit check-black run-ruff run-sql-lint run-tests

# Automatically fix Python and SQL formatting and linting issues, then run all checks.
run-checks-fix:
	$(MAKE) run-ruff-fix
	$(MAKE) run-black
	$(MAKE) run-sql-format
	$(MAKE) run-checks