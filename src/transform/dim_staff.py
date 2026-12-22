"""
dim_staff - columns:

staff_id:           int
first_name:         varchar
last_name:          varchar
department_name:    varchar
location:           varchar
email_address:      email_address

Tables (csv files) required:

staff (staff_id, first_name, last_name, email_address)
department (department_name and location) - note: will need all departments not just most recently downloaded!

- load staff csv file to dataframe
- get load all department files to dataframe
- clean and join
- write to parquet
- save to processed s3 bucket

event: [{"table": "<table_1>", "filename": "<filename_1>"}
    , {"table": "<table_2>", "filename": "<filename_2>"}...]


"""

import pandas as pd
import boto3
import awswrangler as wr
import os
from src.connection import get_connection

# load staff file

def get_staff(staff_csv_filename):
    raw_s3_bucket = os.environ[S3_BUCKET_NAME]
    raw_staff_path = f"s3://{raw_s3_bucket}/staff/{staff_csv_filename}"

    raw_staff_df = wr.s3.read_csv(path=raw_staff_path)

    return raw_staff_df

# load all department files


def get_departments():
    raw_s3_bucket = os.environ[S3_BUCKET_NAME]
    raw_path_dir = "department/"

    raw_path = f"s3://{raw_s3_bucket}/{raw_path_dir}"

    raw_department_df = wr.s3.read_csv(path=raw_path, path_suffix = [".csv"])
    
    return raw_department_df



def transform_dim_staff(df_staff, df_department):    
    df_joined = df_staff.merge(df_department, on="department_id", how="left")
    df_dim_staff = df_joined[[
                                "staff_id"
                                , "first_name"
                                , "last_name"
                                , "department_name"
                                , "location"
                                , "email_address"
                            ]]
    
    # clean
    df_dim_staff["first_name"] = df_dim_staff["first_name"].str.title().str.strip()
    df_dim_staff["last_name"] = df_dim_staff["last_name"].str.title().str.strip()
    df_dim_staff["department_name"] = df_dim_staff["department_name"].str.title().str.strip()
    df_dim_staff["location"] = df_dim_staff["location"].str.title().str.strip()
    df_dim_staff["email_address"] = df_dim_staff["email_address"].str.strip()

    return df_dim_staff



def load_and_transform_dim_staff(staff_csv_filename):
    df_staff = get_staff(staff_csv_filename)
    df_department = get_departments()
    transform_dim_staff(df_staff, df_department)