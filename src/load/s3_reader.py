"""
RUN FILE: `AWS_PROFILE=team python -m src.load.s3_reader`

List Parquet files in the processed S3 bucket and read individual files
into pandas DataFrames using Boto3 and PyArrow.

Running this module directly lists Parquet keys under the test/ prefix.
It does not download the files or write to the warehouse.
"""

# ----------------IMPORTS----------------------
from functools import partial
from io import BytesIO

import boto3
import pandas as pd
from dotenv import load_dotenv
from rich.pretty import pprint as rich_pprint

pprint = partial(rich_pprint, expand_all=True)

# ------------------SETUP----------------------
s3 = boto3.client("s3")  # Enable S3 access and client reuse across Lambda invocations

load_dotenv(".env.development")

DIMENSION_TABLES = [
    "dim_currency",
    "dim_date",
    "dim_staff",
    "dim_location",
    "dim_design",
    "dim_counterparty",
]

FACT_TABLES = [
    "fact_sales_order",
]


# ----------------FUNCTIONS--------------------
def discover_parquet_files(
    bucket_name: str,
    tables: list[str],
) -> dict[str, list[str]]:
    """Discover available Parquet files for each specified table.

    Args:
        bucket_name: Name of the processed S3 bucket.
        tables: List of warehouse table names to search for.
    Returns:
        A dictionary mapping each table name to its list of Parquet
        object keys, or an empty list for tables without matching files.
    """
    parquet_keys = {}
    for table in tables:
        
        # Identify where to search
        prefix = f"test/{table}/"

        # Discover available Parquet files
        parquet_keys[table] = list_parquet_files(bucket_name, prefix)
    pprint(parquet_keys)
    return parquet_keys


def list_parquet_files(bucket_name: str, prefix: str) -> list[str]:
    """Retrieve Parquet object keys from the processed S3 bucket.

    Args:
        bucket_name: Name of the processed S3 bucket.
        prefix: Object key prefix used to filter the search.
    Returns:
        A list of Parquet object keys from the first page of results,
        or an empty list if no matching files are found.
    """

    # Retrieve available objects from S3
    response = s3.list_objects_v2(
        Bucket=bucket_name,
        Prefix=prefix,
    )

    return [
        obj["Key"]
        for obj in response.get("Contents", [])
        if obj["Key"].endswith(".parquet")
    ]


def get_parquet_file_from_processed_s3(
    bucket_name: str,
    object_key: str,
) -> pd.DataFrame:
    """Download one Parquet file from S3 and read it into memory with PyArrow.

    Args:
        bucket_name: Name of the processed S3 bucket.
        object_key: Full S3 key, including the prefix and Parquet filename.

    Returns:
        A pandas DataFrame containing the records from the file.
    """
    response = s3.get_object(Bucket=bucket_name, Key=object_key)
    raw_bytes = response["Body"].read()

    return pd.read_parquet(BytesIO(raw_bytes), engine="pyarrow")


import os

# ----------------LOCAL TESTING----------------
if __name__ == "__main__":
    bucket_name = os.environ["S3_PROCESSED_BUCKET_NAME"]

    # Discover dimension table files
    discover_parquet_files(bucket_name, DIMENSION_TABLES)

    # Discover fact table files
    discover_parquet_files(bucket_name, FACT_TABLES)