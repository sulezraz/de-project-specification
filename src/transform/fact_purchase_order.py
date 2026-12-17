import pandas as pd


def transform_fact_purchase_order(purchase_order_df: pd.DataFrame) -> pd.DataFrame:
    """Transforms raw purchase order data to match the fact_purchase_order warehouse
    schemaa and splitting timestamps into separate date and time and enforcing types

    Args:
        purchase_order_df: Raw DataFrame extracted from totesys.purchase_order

    Returns:
        A formatted DataFrame matching the fact_purchase_order_schema
    """
    target_schema = {
        "purchase_order_id": "int64",
        "created_date": "object",
        "created_time": "object",
        "last_updated_date": "object",
        "last_updated_time": "object",
        "staff_id": "int64",
        "counterparty_id": "int64",
        "item_code": "str",
        "item_quantity": "int64",
        "item_unit_price": "float64",
        "currency_id": "int64",
        "agreed_delivery_date": "object",
        "agreed_payment_date": "object",
        "agreed_delivery_location_id": "int64",
    }

    if purchase_order_df.empty:
        return pd.DataFrame(columns=target_schema.keys()).astype(target_schema)

    df = purchase_order_df.copy()

    # 1. Parse timestamp strings and split into date and time objects

    created_dt = pd.to_datetime(df["created_at"])
    last_updated_dt = pd.to_datetime(df["last_updated"])

    df["created_date"] = created_dt.dt.date
    df["created_time"] = created_dt.dt.time
    df["last_updated_date"] = last_updated_dt.dt.date
    df["last_updated_time"] = last_updated_dt.dt.time

    # 2 Parse date only columns into datetime.date objects

    df["agreed_delivery_date"] = pd.to_datetime(df["agreed_delivery_date"]).dt.date
    df["agreed_payment_date"] = pd.to_datetime(df["agreed_payment_date"]).dt.date

    # Select target columns in ERD order and enforce types

    return df[list(target_schema.keys())].astype(target_schema)
