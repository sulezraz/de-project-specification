import pandas as pd


def transform_fact_sales_order(
    sales_order_df: pd.DataFrame,
) -> pd.DataFrame:
    df = sales_order_df.copy()

    
    created = pd.to_datetime(df["created_at"])
    updated = pd.to_datetime(df["last_updated"])

    df["created_date"] = created.dt.date
    df["created_time"] = created.dt.time
    df["last_updated_date"] = updated.dt.date
    df["last_updated_time"] = updated.dt.time

    
    df["agreed_payment_date"] = pd.to_datetime(
        df["agreed_payment_date"]
    ).dt.date
    df["agreed_delivery_date"] = pd.to_datetime(
        df["agreed_delivery_date"]
    ).dt.date

    
    df["unit_price"] = df["unit_price"].round(2)

    
    df = df.rename(columns={"staff_id": "sales_staff_id"})

    
    return df[[
        "sales_order_id",
        "created_date",
        "created_time",
        "last_updated_date",
        "last_updated_time",
        "sales_staff_id",
        "counterparty_id",
        "units_sold",
        "unit_price",
        "currency_id",
        "design_id",
        "agreed_payment_date",
        "agreed_delivery_date",
        "agreed_delivery_location_id",
    ]]
