"""
Generate data for dim_date. Required columns:

- date_id       date
- year          int
- month         int
- day           int
- day_of_week   int
- day_name      varchar
- month_name    varchar
- quarter       int

"""


import pandas as pd
from datetime import datetime, timezone
import boto3
import os

def generate_dim_date() -> pd.DataFrame:
    # generate date range
    dates = pd.date_range(start="1950-01-01", end="2100-12-31", freq="D")
    dim_date_df = pd.DataFrame({"date_id": dates})

    # add columns
    dim_date_df["year"] = dim_date_df["date_id"].dt.year
    dim_date_df["month"] = dim_date_df["date_id"].dt.month
    dim_date_df["day"] = dim_date_df["date_id"].dt.day
    dim_date_df["day_of_week"] = dim_date_df["date_id"].dt.dayofweek + 1 # Mon = 1, Tue = 2, ... Sun = 7
    dim_date_df["day_name"] = dim_date_df["date_id"].dt.day_name()
    dim_date_df["month_name"] = dim_date_df["date_id"].dt.month_name()
    dim_date_df["quarter"] = dim_date_df["date_id"].dt.quarter

    return dim_date_df


def write_dim_date_to_parquet(dataframe: pd.DataFrame):
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    filename = f"dim_date_{today}.parquet"

    dataframe.to_parquet(path=f"data/processed/{filename}")

    return filename


def upload_parquet_to_s3(filename: str, bucket_name: str):
    s3 = boto3.client("s3")

    s3.upload_file(
        Filename=f"data/processed/{filename}"
        , Bucket=bucket_name
        , Key=f"dim_date/{filename}.csv"
    )



def generate_and_upload_dim_date(bucket_name: str):    
    df = generate_dim_date()
    filename = write_dim_date_to_parquet(df)
    upload_parquet_to_s3(filename, bucket_name)