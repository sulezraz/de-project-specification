import pandas as pd
import pytest
from src.transform.dim_location import transform_dim_location


@pytest.fixture
def sample_address_df():
 
    return pd.DataFrame(
        {
            "address_id": [1, 2],
            "address_line_1": ["10 Downing Street", "221B Baker Street"],
            "address_line_2": ["Westminster", None],
            "district": [None, "Marylebone"],
            "city": ["London", "London"],
            "postal_code": ["SW1A 2AA", "NW1 6XE"],
            "country": ["United Kingdom", "United Kingdom"],
            "phone": ["02079250918", "02072243688"],
            "created_at": ["2026-12-01 10:00:00", "2026-12-01 11:00:00"],
            "last_updated": ["2026-12-01 10:00:00", "2026-12-01 11:00:00"],
        }
    )


def test_renames_address_id_to_location_id(sample_address_df):
    """Checks that address_id is renamed to location_id."""
    result = transform_dim_location(sample_address_df)

    assert "location_id" in result.columns
    assert "address_id" not in result.columns
    assert list(result["location_id"]) == [1, 2]


def test_drops_unwanted_columns(sample_address_df):

    result = transform_dim_location(sample_address_df)

    expected_columns = [
        "location_id",
        "address_line_1",
        "address_line_2",
        "district",
        "city",
        "postal_code",
        "country",
        "phone",
    ]

    assert list(result.columns) == expected_columns


def test_preserves_row_values(sample_address_df):

    result = transform_dim_location(sample_address_df)

    assert result.loc[0, "address_line_1"] == "10 Downing Street"
    assert result.loc[0, "city"] == "London"
    assert result.loc[0, "phone"] == "02079250918"


def test_drops_duplicate_location_ids():

    duplicate_df = pd.DataFrame(
        {
            "address_id": [5, 5],
            "address_line_1": ["1 High Street", "1 High Street"],
            "address_line_2": [None, None],
            "district": ["Hackney", "Hackney"],
            "city": ["London", "London"],
            "postal_code": ["E9 5EN", "E9 5EN"],
            "country": ["United Kingdom", "United Kingdom"],
            "phone": ["02011112222", "02011112222"],
            "created_at": ["2026-12-01 09:00:00", "2026-12-01 10:00:00"],
            "last_updated": ["2026-12-01 09:00:00", "2026-12-01 10:00:00"],
        }
    )

    result = transform_dim_location(duplicate_df)

    assert len(result) == 1
    assert result.loc[0, "location_id"] == 5


def test_does_not_mutate_original_dataframe(sample_address_df):

    original_columns = list(sample_address_df.columns)

    transform_dim_location(sample_address_df)

    assert list(sample_address_df.columns) == original_columns

