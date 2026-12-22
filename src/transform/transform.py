import boto3
import os
from datetime import datetime, timezone
from dim_staff import load_and_transform_dim_staff


def lambda_handler(event, context):
    
    ingest_bucket = os.environ["S3_BUCKET_NAME"]
    processed_bucket = os.environ["S3_PROCESSED_BUCKET_NAME"]

    now = datetime.now(timezone.utc)
    run_timestamp = now.strftime("%Y%m%d_%H%M%S")

    s3 = boto3.client("s3")

    parquet_files_added = []

    for datum in event:
        if datum["table_name"] == "staff":
            raw_staff_file = datum["s3_key"]
                      
            df_dim_staff = load_and_transform_dim_staff(raw_staff_file)

            dim_staff_filename = f"dim_staff_{run_timestamp}.parquet"  

            df_dim_staff.to_parquet(path=f"/tmp/{dim_staff_filename}")

            dim_staff_key = f"dim_staff/dim_staff_{run_timestamp}.parquet"  

            s3.upload_file(
                    Filename=dim_staff_filename
                    , Bucket=processed_bucket
                    , Key=dim_staff_key
            )

            parquet_files_added.append({
                "table": "dim_staff"
                , "s3_key": dim_staff_key
            })

    return parquet_files_added





    