"""
RUN FILE: `AWS_PROFILE=team python -m src.load.s3_reader`

List Parquet files in the processed S3 bucket and read individual files
into pandas DataFrames using Boto3 and PyArrow.

Running this module directly lists Parquet keys under the test/ prefix.
It does not download the files or write to the warehouse.
"""

# ----------------IMPORTS----------------------
import os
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
bucket_name = os.environ["S3_PROCESSED_BUCKET_NAME"]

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


# -------------------FUNCTIONS--------------------

# ---------------- FILE DISCOVERY ----------------
def discover_parquet_from_s3(
    bucket_name: str,
    tables: list[str],
) -> dict[str, list[str]]:
    """Discover available Parquet files for each specified table from S3 bucket.

    Args:
        bucket_name: Name of the processed S3 bucket.
        tables: List of warehouse table names to search for.
    Returns:
        A dictionary mapping each table name to a list of Parquet
        file paths (S3 object keys). Tables without matching files
        have an empty list.
    """
    parquet_files = {}
    for table in tables:
        # Generate the S3 folder path for the current table
        folder_path = f"test/{table}/"

        # Retrieve and store Parquet file paths for the current table
        parquet_files[table] = list_parquet_files(bucket_name, folder_path)
    return parquet_files


def list_parquet_files(bucket_name: str, folder_path: str) -> list[str]:
    """Retrieve Parquet file paths from the processed S3 bucket.

    Args:
        bucket_name: Name of the processed S3 bucket.
        folder_path: S3 folder path (prefix) used to filter the search.
    Returns:
        A list of Parquet file paths from the first page of results,
        or an empty list if no matching files are found.
    """

    # Retrieve available objects from S3
    folder_response = s3.list_objects_v2(
        Bucket=bucket_name,
        Prefix=folder_path,
    )

    return [
        file_metadata["Key"]
        for file_metadata in folder_response.get("Contents", [])
        if file_metadata["Key"].endswith(".parquet")
    ]


# ---------------- FILE RETRIEVAL ----------------
def read_parquet_files_from_s3(
    bucket_name: str,
    files_by_table: dict[str, list[str]],
) -> dict[str, list[pd.DataFrame]]:
    """Retrieve Parquet files from S3 and group DataFrames by table.

    Download each discovered Parquet file using Boto3, convert its binary
    contents into a pandas DataFrame using PyArrow and organise the
    resulting DataFrames by warehouse table.

    Args:
        bucket_name: Name of the processed S3 bucket.
        files_by_table: Dictionary mapping table names to S3 object keys.

    Returns:
        A dictionary mapping each table name to a list of DataFrames.
        Tables without matching files retain an empty list.
    """

    # Initialise the dictionary to store DataFrames
    dataframes_by_table: dict[str, list[pd.DataFrame]] = {}

    # Iterate through each table and its corresponding file paths
    for table_name, file_paths in files_by_table.items():
        dataframes_by_table[table_name] = []

        # Retrieve each individual Parquet file from S3
        for file_path in file_paths:
            file_response = s3.get_object(Bucket=bucket_name, Key=file_path)

            # Retrieve the Parquet file from S3 using the bucket name and object key
            file_response = s3.get_object(Bucket=bucket_name, Key=file_path)

            # Read the file's response stream into memory as binary data
            file_bytes = file_response["Body"].read()

            # Convert the binary data into a pandas DataFrame
            df = pd.read_parquet(BytesIO(file_bytes), engine="pyarrow")

            # Append the DataFrame to the corresponding table
            dataframes_by_table[table_name].append(df)

    return dataframes_by_table

# ----------------LOCAL TESTING----------------
if __name__ == "__main__":
    tables = DIMENSION_TABLES + FACT_TABLES

    # Discover available Parquet files
    files_by_table = discover_parquet_from_s3(bucket_name, tables)

    # Retrieve and convert Parquet files into DataFrames
    dataframes_by_table = read_parquet_files_from_s3(bucket_name, files_by_table)
    
    pprint(files_by_table)
    pprint(dataframes_by_table)