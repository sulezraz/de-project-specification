from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import Any

import pandas as pd


FACT_PAYMENT_COLUMNS = [
    "payment_id",
    "created_date",
    "created_time",
    "last_updated_date",
    "last_updated_time",
    "transaction_id",
    "counterparty_id",
    "payment_amount",
    "currency_id",
    "payment_type_id",
    "paid",
    "payment_date",
]


def transform_fact_payment(payment_df: pd.DataFrame) -> pd.DataFrame:

    if not isinstance(payment_df, pd.DataFrame):
        raise TypeError("payment_df must be a pandas DataFrame")

    if payment_df.empty:
        return pd.DataFrame(columns=FACT_PAYMENT_COLUMNS)

    required = [
        "payment_id",
        "created_at",
        "last_updated",
        "transaction_id",
        "counterparty_id",
        "payment_amount",
        "currency_id",
        "payment_type_id",
        "paid",
        "payment_date",
    ]
    missing = [column for column in required if column not in payment_df]
    if missing:
        raise ValueError(f"Missing required payment columns: {missing}")
    if payment_df[required].isna().any().any():
        raise ValueError("Required payment columns cannot contain null values")

    df = payment_df.copy()
    created = pd.to_datetime(df["created_at"], format="mixed", errors="raise")
    updated = pd.to_datetime(df["last_updated"], format="mixed", errors="raise")
    df["created_date"] = created.dt.date
    df["created_time"] = created.dt.time
    df["last_updated_date"] = updated.dt.date
    df["last_updated_time"] = updated.dt.time
    df["payment_date"] = pd.to_datetime(
        df["payment_date"], format="mixed", errors="raise"
    ).dt.date

    for column in ("payment_id", "transaction_id", "counterparty_id", "currency_id", "payment_type_id"):
        values = pd.to_numeric(df[column], errors="raise")
        if (values % 1 != 0).any():
            raise ValueError(f"{column} must contain integer values")
        df[column] = values.astype("int64")

    try:
        df["payment_amount"] = df["payment_amount"].map(lambda value: Decimal(str(value)))
    except InvalidOperation as exc:
        raise ValueError("payment_amount must contain decimal values") from exc
    if not df["payment_amount"].map(lambda value: value.is_finite()).all():
        raise ValueError("payment_amount must contain finite values")

    paid_values = df["paid"].astype("string").str.strip().str.lower()
    paid = paid_values.map({"true": True, "false": False, "1": True, "0": False})
    if paid.isna().any():
        raise ValueError("paid must contain boolean values")
    df["paid"] = paid.astype(bool)

    return df.loc[:, FACT_PAYMENT_COLUMNS]


def write_fact_payment_to_s3(
    payment_df: pd.DataFrame,
    bucket_name: str,
    *,
    run_date: datetime | None = None,
    s3_client: Any | None = None,
) -> str:
    """Transform payments and upload a timestamped Parquet file to S3."""
    if not bucket_name or not bucket_name.strip():
        raise ValueError("bucket_name must be a non-empty bucket name")

    fact_payment = transform_fact_payment(payment_df)
    timestamp = run_date or datetime.now(UTC)
    key = f"fact_payment/fact_payment_{timestamp:%Y%m%d_%H%M%S}.parquet"

    parquet_buffer = BytesIO()
    fact_payment.to_parquet(parquet_buffer, index=False, engine="pyarrow")
    if s3_client is None:
        import boto3

        s3_client = boto3.client("s3")
    s3_client.put_object(Bucket=bucket_name, Key=key, Body=parquet_buffer.getvalue())
    return key
