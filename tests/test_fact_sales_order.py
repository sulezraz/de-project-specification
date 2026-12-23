import pandas as pd
import pytest

from src.transform.facts_sales_order import transform_fact_sales_order


@pytest.fixture
def sales_order_df():
    return pd.DataFrame({
        "sales_order_id": [1],
        "created_at": ["2026-12-20 09:30:00"],
        "last_updated": ["2026-12-21 14:45:00"],
        "staff_id": [5],
        "counterparty_id": [10],
        "units_sold": [3],
        "unit_price": [12.567],
        "currency_id": [1],
        "design_id": [2],
        "agreed_payment_date": ["2026-12-25"],
        "agreed_delivery_date": ["2026-12-28"],
        "agreed_delivery_location_id": [4],
    })


def test_splits_created_timestamp(sales_order_df):
    result = transform_fact_sales_order(sales_order_df)

    assert result.loc[0, "created_date"] == pd.Timestamp("2026-12-20").date()
    assert result.loc[0, "created_time"] == pd.Timestamp("09:30:00").time()


def test_rounds_unit_price(sales_order_df):
    result = transform_fact_sales_order(sales_order_df)

    assert result.loc[0, "unit_price"] == 12.57
