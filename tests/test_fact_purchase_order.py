from datetime import date, time

import pandas as pd
import pytest

from src.transform.fact_purchase_order import transform_fact_purchase_order


@pytest.fixture
def sample_purchase_order_df():
    """Sample raw purchase_order data matching totesys schema"""

    return pd.DataFrame(
        {
            "purchase_order_id": list(range(1, 3)),
            "created_at": [
                "2022-11-03 14:20:52.186",
                "2022-11-04 09:15:10.000",
            ],
            "last_updated": [
                "2022-11-03 14:20:52.186",
                "2022-11-05 16:45:00.500",
            ],
            "staff_id": list(range(10, 12)),
            "counterparty_id": list(range(4, 6)),
            "item_code": ("Z83920", "A10293"),
            "item_quantity": list(range(100, 102)),
            "item_unit_price": [12.50, 8.75],
            "currency_id": list(range(1, 3)),
            "agreed_delivery_date": ["2022-11-10", "2022-11-12"],
            "agreed_payment_date": ["2022-12-03", "2022-12-04"],
            "agreed_delivery_location_id": list(range(3, 5)),
        }
    )


def test_transform_fact_purchase_order_returns_expected_columns(
    sample_purchase_order_df: pd.DataFrame,
):

    # Arrange
    expected_columns = [
        "purchase_order_id",
        "created_date",
        "created_time",
        "last_updated_date",
        "last_updated_time",
        "staff_id",
        "counterparty_id",
        "item_code",
        "item_quantity",
        "item_unit_price",
        "currency_id",
        "agreed_delivery_date",
        "agreed_payment_date",
        "agreed_delivery_location_id",
    ]

    # Act
    result_df = transform_fact_purchase_order(sample_purchase_order_df)

    # Assert
    assert list(result_df.columns) == expected_columns
    assert len(result_df) == 2


def test_transform_fact_purchase_order_splits_timestamps_and_maps_types(
    sample_purchase_order_df: pd.DataFrame,
):

    # Arrange

    expected_df = pd.DataFrame(
        {
            "purchase_order_id": pd.Series(list(range(1, 3)), dtype="int64"),
            "created_date": [date(2022, 11, 3), date(2022, 11, 4)],
            "created_time": [time(14, 20, 52, 186000), time(9, 15, 10)],
            "last_updated_date": [date(2022, 11, 3), date(2022, 11, 5)],
            "last_updated_time": [time(14, 20, 52, 186000), time(16, 45, 0, 500000)],
            "staff_id": pd.Series(list(range(10, 12)), dtype="int64"),
            "counterparty_id": pd.Series(list(range(4, 6)), dtype="int64"),
            "item_code": ["Z83920", "A10293"],
            "item_quantity": pd.Series(list(range(100, 102)), dtype="int64"),
            "item_unit_price": pd.Series([12.50, 8.75], dtype="float64"),
            "currency_id": pd.Series(list(range(1, 3)), dtype="int64"),
            "agreed_delivery_date": [date(2022, 11, 10), date(2022, 11, 12)],
            "agreed_payment_date": [date(2022, 12, 3), date(2022, 12, 4)],
            "agreed_delivery_location_id": pd.Series(list(range(3, 5)), dtype="int64"),
        }
    )

    # Act

    result_df = transform_fact_purchase_order(sample_purchase_order_df)

    # Assert

    pd.testing.assert_frame_equal(result_df, expected_df)


def test_transform_fact_purchase_order_handles_empty_df(
    sample_purchase_order_df: pd.DataFrame,
):
    # Arrange
    empty_df = pd.DataFrame(
        columns=[
            "purchase_order_id",
            "created_at",
            "last_updated",
            "staff_id",
            "counterparty_id",
            "item_code",
            "item_quantity",
            "item_unit_price",
            "currency_id",
            "agreed_delivery_date",
            "agreed_payment_date",
            "agreed_delivery_location_id",
        ]
    )

    # Act
    result_df = transform_fact_purchase_order(empty_df)

    # Assert
    assert result_df.empty
    assert len(result_df.columns) == 14
