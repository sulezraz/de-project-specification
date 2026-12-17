import pytest
import pandas as pd
from src.transform.dim_date import generate_dim_date

@pytest.fixture
def dim_date_df():
    return generate_dim_date()


def test_generate_dim_date_returns_dataframe(dim_date_df):
    assert isinstance(dim_date_df, pd.DataFrame)

def test_generate_dim_date_contains_correct_date_range(dim_date_df):
    assert dim_date_df["date_id"].min() == pd.to_datetime("1950-01-01")
    assert dim_date_df["date_id"].max() == pd.to_datetime("2100-12-31")
    assert dim_date_df["date_id"].agg("count") == 55152

def test_generate_dim_date_contains_correct_date_parts(dim_date_df):
    # index 18335 : date_id == 2000-03-14
    assert dim_date_df["year"].loc[18335] == 2000
    assert dim_date_df["month"].loc[18335] == 3
    assert dim_date_df["day"].loc[18335] == 14
    assert dim_date_df["day_of_week"].loc[18335] == 2
    assert dim_date_df["day_name"].loc[18335] == "Tuesday"
    assert dim_date_df["month_name"].loc[18335] == "March"
    assert dim_date_df["quarter"].loc[18335] == 1
    
