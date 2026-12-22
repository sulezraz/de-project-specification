from datetime import UTC, date, datetime
from io import BytesIO
from typing import Any

import pandas as pd


DIM_PAYMENT_TYPE_COLUMNS = ["payment_type_id", "payment_type_name"]


def transform_dim_payment_type(payment_type_df: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(payment_type_df, pd.DataFrame):
        raise TypeError("payment_type_df must be a pandas DataFrame")

    if payment_type_df.empty:
        return pd.DataFrame(
            {
                "payment_type_id": pd.Series(dtype="int64"),
                "payment_type_name": pd.Series(dtype="object"),
            }
        )

    missing = [c for c in DIM_PAYMENT_TYPE_COLUMNS if c not in payment_type_df]
    if missing:
        raise ValueError(f"Missing required payment type columns: {missing}")

    dim_payment_type = payment_type_df.loc[:, DIM_PAYMENT_TYPE_COLUMNS].copy()
    if dim_payment_type.isna().any().any():
        raise ValueError("Payment type IDs and names cannot be null")

    ids = pd.to_numeric(dim_payment_type["payment_type_id"], errors="raise")
    if (ids % 1 != 0).any():
        raise ValueError("payment_type_id must contain integer values")
    dim_payment_type["payment_type_id"] = ids.astype("int64")
    if dim_payment_type["payment_type_id"].duplicated().any():
        raise ValueError("payment_type_id values must be unique")
    dim_payment_type["payment_type_name"] = (
        dim_payment_type["payment_type_name"].astype("string").astype(object)
    )
    return dim_payment_type


def write_dim_payment_type_to_s3(
    payment_type_df: pd.DataFrame,
    processed_bucket: str,
    *,
    run_date: date | None = None,
    s3_client: Any | None = None,
) -> str:
    """Transform payment types and upload a dated Parquet file to S3."""
    if not processed_bucket or not processed_bucket.strip():
        raise ValueError("processed_bucket must be a non-empty bucket name")

    dim_payment_type = transform_dim_payment_type(payment_type_df)
    partition_date = run_date or datetime.now(UTC).date()
    key = f"dim_payment_type/dim_payment_type_{partition_date:%Y%m%d}.parquet"
    parquet_buffer = BytesIO()
    dim_payment_type.to_parquet(parquet_buffer, index=False, engine="pyarrow")

    if s3_client is None:
        import boto3

        s3_client = boto3.client("s3")
    s3_client.put_object(Bucket=processed_bucket, Key=key, Body=parquet_buffer.getvalue())
    return key
