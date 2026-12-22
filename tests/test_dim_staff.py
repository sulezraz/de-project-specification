import pytest
import pandas as pd
from src.transform.dim_staff import transform_dim_staff

@pytest.fixture
def df_staff():
    df_staff = pd.DataFrame(
        {
            "staff_id": [1, 2, 3, 4, 5]
            , "first_name": ["fn_a", "fn_b", "fn_c", "fn_d", "fn_e"]
            , "last_name": ["ln_a", "ln_b", "ln_c", "ln_d", "ln_e"]
            , "department_id": [3, 1, 2, 2, 3]
            , "email_address" : ["a@example.com", "b@example.com", "c@example.com", "d@example.com", "e@example.com"]
            , "created_at": [pd.to_datetime("2026-12-01"), pd.to_datetime("2026-12-02"), pd.to_datetime("2026-12-03"), pd.to_datetime("2026-12-04"), pd.to_datetime("2026-12-05")]
            , "last_updated": [pd.to_datetime("2026-12-01"), pd.to_datetime("2026-12-02"), pd.to_datetime("2026-12-03"), pd.to_datetime("2026-12-04"), pd.to_datetime("2026-12-05")]
         }
    )
    return df_staff

@pytest.fixture
def df_department():
    df_department = pd.DataFrame(
        {
            "department_id": [1, 2, 3]
            , "department_name": ["dept_1", "dept_2", "dept_3"]
            , "location": ["loc_1", "loc_1", "loc_2"]
            , "manager": ["manager_1", "manager_2", "manager_3"]
            , "created_at": [pd.to_datetime("2026-12-01"), pd.to_datetime("2026-12-02"), pd.to_datetime("2026-12-03")]
                        , "last_updated": [pd.to_datetime("2026-12-01"), pd.to_datetime("2026-12-01"), pd.to_datetime("2026-12-01")]
        }
    )
    return df_department

@pytest.fixture
def dim_staff(df_staff, df_department):
    return transform_dim_staff(df_staff, df_department)


def test_transform_dim_staff_returns_dataframe(dim_staff):
    assert isinstance(dim_staff, pd.DataFrame)