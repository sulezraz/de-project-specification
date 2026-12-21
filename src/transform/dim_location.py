import pandas as pd

def transform_dim_location(address_df: pd.DataFrame) -> pd.DataFrame:
    dim_location = address_df.rename(columns={"address_id": "location_id"})

    columns = [
        "location_id",
        "address_line_1",
        "address_line_2",
        "district",
        "city",
        "postal_code",
        "country",
        "phone",
    ]

    dim_location = (
        dim_location[columns]
        .drop_duplicates(subset=["location_id"], keep="last")
        .reset_index(drop=True))

    return dim_location

