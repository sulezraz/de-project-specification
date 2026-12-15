import boto3
import os
from datetime import datetime, timezone
from src.extract import extract_data

s3 = boto3.client("s3")


def lambda_handler(event, context):
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    tables = ["sales_order","design","currency","staff","counterparty","address","department","purchase_order","payment_type","payment","transaction"]
    for table in tables:
        s3.upload_file(
            Filename=f"data/raw/{table}.csv",
            Bucket=os.environ["DATA_BUCKET"],
            Key=f"{table}/{table}_{timestamp}.csv"
        )

