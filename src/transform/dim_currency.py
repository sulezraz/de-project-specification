from datetime import date
from io import BytesIO
from typing import Any

import pandas as pd


DIM_CURRENCY_COLUMNS = [
    "currency_id",
    "currency_code",
    "currency_name",
]

CURRENCY_NAMES = {
    "GBP": "Pound Sterling",
    "USD": "US Dollar",
    "EUR": "Euro",
}


def transform_dim_currency(currency_df: pd.DataFrame) -> pd.DataFrame:
    """Format source currency records for the warehouse currency dimension.

    The source file contains currency IDs and codes only, so names are derived
    from the ISO currency codes present in the project data.
    """
    if not isinstance(currency_df, pd.DataFrame):
        raise TypeError("currency_df must be a pandas DataFrame")

    if currency_df.empty:
        return pd.DataFrame(
            {
                "currency_id": pd.Series(dtype="int64"),
                "currency_code": pd.Series(dtype="object"),
                "currency_name": pd.Series(dtype="object"),
            }
        )

    source_columns = ("currency_id", "currency_code")
    missing_columns = [
        column for column in source_columns if column not in currency_df.columns
    ]
    if missing_columns:
        raise ValueError(f"Missing required currency columns: {missing_columns}")

    dim_currency = currency_df.loc[:, source_columns].copy()
    if dim_currency["currency_id"].isna().any():
        raise ValueError("currency_id cannot contain null values")
    if dim_currency["currency_code"].isna().any():
        raise ValueError("currency_code cannot contain null values")

    try:
        dim_currency["currency_id"] = pd.to_numeric(
            dim_currency["currency_id"], errors="raise"
        ).astype("int64")
    except (TypeError, ValueError) as exc:
        raise ValueError("currency_id must contain integer values") from exc

    if dim_currency["currency_id"].duplicated().any():
        raise ValueError("currency_id values must be unique")

    dim_currency["currency_code"] = (
        dim_currency["currency_code"].astype("string").str.upper()
    )
    unknown_codes = sorted(set(dim_currency["currency_code"]) - CURRENCY_NAMES.keys())
    if unknown_codes:
        raise ValueError(f"No currency names are defined for codes: {unknown_codes}")

    dim_currency["currency_name"] = dim_currency["currency_code"].map(CURRENCY_NAMES)
    dim_currency["currency_code"] = dim_currency["currency_code"].astype(object)
    dim_currency["currency_name"] = dim_currency["currency_name"].astype(object)

    return dim_currency.loc[:, DIM_CURRENCY_COLUMNS]


def write_dim_currency_to_s3(
    currency_df: pd.DataFrame,
    processed_bucket: str,
    *,
    run_date: date | None = None,
    s3_client: Any | None = None,
) -> str:
    """Transform currencies, write a dated parquet object, and return its S3 key."""
    if not processed_bucket or not processed_bucket.strip():
        raise ValueError("processed_bucket must be a non-empty bucket name")

    dim_currency = transform_dim_currency(currency_df)
    partition_date = run_date or date.today()
    key = f"dim_currency/dim_currency_{partition_date:%Y%m%d}.parquet"

    if s3_client is None:
        import boto3

        s3_client = boto3.client("s3")

    parquet_buffer = BytesIO()
    dim_currency.to_parquet(parquet_buffer, index=False)
    s3_client.put_object(
        Bucket=processed_bucket,
        Key=key,
        Body=parquet_buffer.getvalue(),
    )
    return key
