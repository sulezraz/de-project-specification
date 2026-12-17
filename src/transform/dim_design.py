from datetime import date
from io import BytesIO
from typing import Any

import pandas as pd


DIM_DESIGN_COLUMNS = [
    "design_id",
    "design_name",
    "file_location",
    "file_name",
]


def transform_dim_design(design_df: pd.DataFrame) -> pd.DataFrame:
    """Select and format source design records for the warehouse dimension."""
    if not isinstance(design_df, pd.DataFrame):
        raise TypeError("design_df must be a pandas DataFrame")

    if design_df.empty:
        return pd.DataFrame(
            {
                "design_id": pd.Series(dtype="int64"),
                "design_name": pd.Series(dtype="object"),
                "file_location": pd.Series(dtype="object"),
                "file_name": pd.Series(dtype="object"),
            }
        )

    missing_columns = [
        column for column in DIM_DESIGN_COLUMNS if column not in design_df.columns
    ]
    if missing_columns:
        raise ValueError(f"Missing required design columns: {missing_columns}")

    dim_design = design_df.loc[:, DIM_DESIGN_COLUMNS].copy()
    if dim_design["design_id"].isna().any():
        raise ValueError("design_id cannot contain null values")

    try:
        dim_design["design_id"] = pd.to_numeric(
            dim_design["design_id"], errors="raise"
        ).astype("int64")
    except (TypeError, ValueError) as exc:
        raise ValueError("design_id must contain integer values") from exc

    if dim_design["design_id"].duplicated().any():
        raise ValueError("design_id values must be unique")

    for column in ("design_name", "file_location", "file_name"):
        if dim_design[column].isna().any():
            raise ValueError(f"{column} cannot contain null values")
        dim_design[column] = dim_design[column].astype("string").astype(object)

    return dim_design


def write_dim_design_to_s3(
    design_df: pd.DataFrame,
    processed_bucket: str,
    *,
    run_date: date | None = None,
    s3_client: Any | None = None,
) -> str:
    """Transform designs, write a dated parquet object, and return its S3 key."""
    if not processed_bucket or not processed_bucket.strip():
        raise ValueError("processed_bucket must be a non-empty bucket name")

    dim_design = transform_dim_design(design_df)
    partition_date = run_date or date.today()
    key = f"dim_design/dim_design_{partition_date:%Y%m%d}.parquet"

    if s3_client is None:
        import boto3

        s3_client = boto3.client("s3")

    parquet_buffer = BytesIO()
    dim_design.to_parquet(parquet_buffer, index=False)
    s3_client.put_object(
        Bucket=processed_bucket,
        Key=key,
        Body=parquet_buffer.getvalue(),
    )
    return key
