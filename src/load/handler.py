"""
Coordinate the loading stage of the ETL pipeline.

Retrieve transformed Parquet files from the processed S3 bucket using Boto3
and convert them into pandas DataFrames using PyArrow.

Planned functionality includes managing the table loading order and
coordinating warehouse loading through AWS Lambda.
"""

# ----------------IMPORTS----------------------
from functools import partial
from io import BytesIO

import boto3
import pandas as pd
from rich.pretty import pprint as rich_pprint

pprint = partial(rich_pprint, expand_all=True)
from .loader import build_upsert_query

# ------------------SETUP----------------------
s3 = boto3.client("s3")


# ----------------FUNCTIONS--------------------
def get_parquet_file_from_processed_s3(
    bucket_name: str,
    object_key: str,
) -> pd.DataFrame:
    """Retrieve a Parquet file from the processed S3 bucket as a pandas DataFrame.

    Args:
        bucket_name: Name of the processed S3 bucket.
        object_key: Full path to the Parquet file within the bucket.
    Returns:
        A pandas DataFrame containing the transformed records.
    """
    response = s3.get_object(Bucket=bucket_name, Key=object_key)
    raw_bytes = response["Body"].read()

    return pd.read_parquet(BytesIO(raw_bytes), engine="pyarrow")


if __name__ == "__main__":
    bucket_name = "etl-processed-c987216ff249ac8544bb1fa7ea"
    object_key = "test/dim_currency/dim_currency_20261215.parquet"

    df = get_parquet_file_from_processed_s3(bucket_name, object_key)

    build_upsert_query(df)
