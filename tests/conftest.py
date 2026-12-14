import pandas as pd
import pytest


@pytest.fixture
def sample_address_df():
    """Shared raw sample address matching totesys schema"""
    return pd.DataFrame(
        {
            "address_id":[1,2,3],
            "address_line_1": [
                "304 Derwent Close",
                "85 Keswick Drive",
                "386 Lake District Drive",
            ],
            "address_line_2": ["Lakeside Monster", None, None],
            "district": ["Beeston", "Toxteth", "Eastrider"],
            "city": ["Liverpool", "Sheffield", "Detroit"],
            "postal_code": ["L1 8JQ", "S1 2HH", "48201"],
            "country": ["United Kingdom", "Some sunny Islands", "Belgium"],
            "phone": ["0151 000 000", "0010 0000 000", "+32 4200 000 00"],
            "created_at": [
                "2022-11-03 14:20:49.962",
                "2022-11-03 14:20:49.962",
                "2022-11-03 14:20:49.962",
            ],
            "last_updated": [
                "2022-11-03 14:20:49.962",
                "2022-11-03 14:20:49.962",
                "2022-11-03 14:20:49.962",
            ],
        }
    )
