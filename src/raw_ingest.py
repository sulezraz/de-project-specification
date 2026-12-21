import boto3
import os
from datetime import datetime, timezone
from extract import extract_data
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client("s3")

tables = [
    "sales_order","design","currency","staff","counterparty","address",
          "department","purchase_order","payment_type","payment","transaction"
          ]

STATE_KEY = "state/last_updated.json"

def get_last_updated_state(bucket: str) -> dict: # returns the most recent last_updated file
    try:
        response = s3.get_object(Bucket=bucket, Key=STATE_KEY)
        return json.loads(response["Body"].read().decode("utf-8"))
    except s3.exceptions.NoSuchKey:
        return {}

def save_last_updated_state(bucket: str, state: dict): # creates or updates the s3 last_updated file
    s3.put_object(
        Bucket=bucket, Key=STATE_KEY, Body=json.dumps(state)
    )

    
def lambda_handler(event, context):
    bucket = os.environ["S3_BUCKET_NAME"]
    now = datetime.now(timezone.utc)
    run_timestamp = now.strftime("%Y%m%d_%H%M%S")
    next_checkpoint = now.strftime("%Y-%m-%d %H:%M:%S")

    state_dict = get_last_updated_state(bucket)

    most_recent_update = []

    for table in tables:
        
        try:
            last_updated = state_dict.get(table, "1970-01-01 00:00:00")
            file_path = extract_data(table, last_updated)

            if file_path:
                s3_key = f"{table}/{table}_{run_timestamp}.csv"
                s3.upload_file(
                    Filename=file_path,
                    Bucket=bucket,
                    Key=s3_key,
                )
                state_dict[table] = next_checkpoint

                most_recent_update.append({
                                "table_name": table,
                                "s3_key": s3_key
                                })
            else:
                pass

        except Exception as e:
            logger.error(f"Error processing {table}: {e}", exc_info=True)
            raise

       


    save_last_updated_state(bucket, state_dict)

    return most_recent_update

   


    
     



