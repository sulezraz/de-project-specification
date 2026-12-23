from typing import Any

import pandas as pd
import pytest

from src.transform.dim_counterparty import transform_dim_counterparty


@pytest.fixture
def sample_counterpary_df():
    """Sample raw counterparty data matching totesys schema"""

    return pd.DataFrame(
        {
            "counterparty_id": [1, 2, 3],
            "counterparty_legal_name": [
                "Nespresso Coffee Shop",
                "Starbucks Inc",
                "True Coffee sips",
            ],
            "legal_address_id": [1, 2, 3],
            "commercial_contact": ["Lucy Tolbert", "Mike Sanford", "Harry Hassle"],
            "delivery_contact": ["Troy Elba", "Mary Hoskins", "Ruth Tilde"],
            "created_at": [
                "2022-11-03 14:20:51.563",
                "2022-11-03 14:20:51.563",
                "2022-11-03 14:20:51.563",
            ],
            "last_updated": [
                "2022-11-03 14:20:51.563",
                "2022-11-03 14:20:51.563",
                "2022-11-03 14:20:51.563",
            ],
        }
    )


def test_transform_dim_counterparty_returns_expected_columns(
    sample_counterpary_df: dict[str, Any], sample_address_df: pd.DataFrame
):

    # Arrange

    expected_columns = [
        "counterparty_id",
        "counterparty_legal_name",
        "counterparty_legal_address_line_1",
        "counterparty_legal_address_line_2",
        "counterparty_legal_district",
        "counterparty_legal_city",
        "counterparty_legal_postal_code",
        "counterparty_legal_country",
        "counterparty_legal_phone_number",
    ]

    # Act

    result_df = transform_dim_counterparty(sample_counterpary_df, sample_address_df)

    # Assert

    assert list(result_df.columns) == expected_columns
    assert len(result_df) == 3


def test_transform_dim_counterparty_maps_values_correctly(
    sample_counterpary_df: dict[str, Any], sample_address_df: pd.DataFrame
):

    # Arrange

    expected_df = pd.DataFrame(
        {
            "counterparty_id": list(range(1, 4)),
            "counterparty_legal_name": [
                "Nespresso Coffee Shop",
                "Starbucks Inc",
                "True Coffee sips",
            ],
            "counterparty_legal_address_line_1": [
                "304 Derwent Close",
                "85 Keswick Drive",
                "386 Lake District Drive",
            ],
            "counterparty_legal_address_line_2": ["Lakeside Monster", None, None],
            "counterparty_legal_district": ["Beeston", "Toxteth", "Eastrider"],
            "counterparty_legal_city": ["Liverpool", "Sheffield", "Detroit"],
            "counterparty_legal_postal_code": ["L1 8JQ", "S1 2HH", "48201"],
            "counterparty_legal_country": [
                "United Kingdom",
                "Some sunny Islands",
                "Belgium",
            ],
            "counterparty_legal_phone_number": [
                "0151 000 000",
                "0010 0000 000",
                "+32 4200 000 00",
            ],
        }
    )

    # Act
    result_df = transform_dim_counterparty(sample_counterpary_df, sample_address_df)

    # Assert

    pd.testing.assert_frame_equal(result_df, expected_df)


def test_transform_dim_counterparty_handles_empty_counterparty_df(sample_address_df):
    # Arrange

    empty_counterparty_df = pd.DataFrame(
        columns=[
            "counterparty_id",
            "counterparty_legal_name",
            "legal_address_id",
            "commercial_contact",
            "delivery_contact",
            "created_at",
            "last_updated",
        ]
    )

    # Act

    result_df = transform_dim_counterparty(empty_counterparty_df, sample_address_df)

    # Assert

    assert result_df.empty
    assert "counterparty_legal_address_line_1" in result_df.columns
    assert len(result_df.columns) == 9
