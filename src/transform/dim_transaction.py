from datetime import UTC, datetime
from io import BytesIO

import boto3
import pandas as pd


def transform_dim_transaction(transaction_df:pd.DataFrame) -> pd.DataFrame:
    """
    Transforms the raw transaction data to match the dim_transaction warehouse
    schema and enforcing nullable integer types
    
    Args: 
        transaction_df: Raw DataFrame extracted from totesys.transaction.
        
    Returns:
        a formatted Dataframe matching the dim_transaction schema
    
    
    """
    
    target_schema = {
        "transaction_id":"int64",
        "transaction_type":"str",
        "sales_order_id":"Int64",
        "purchase_order_id":"Int64"
    }
    

    if transaction_df.empty:
        return pd.DataFrame(columns=target_schema.keys()).astype(target_schema)
            
    
    return transaction_df[list(target_schema.keys())].astype(target_schema)

def write_dim_transaction_to_s3(dim_transaction_df:pd.DataFrame,
                                bucket_name:str,
                                s3_client=None,
                                run_date:datetime|None =None,) -> str:
    """ 
    Converts the transformed dim_transaction Dataframe to parquet file format in memory
    and uploads it to the processed s3 bucket

    Args:
        dim_transaction_df: Transformed Dataframe ready for the warehouse
        bucket_name: name of the destination processed s3 bucket
        s3_client:Optional boto3 client and can be created automatically if none
        run_date: Optional datetime of the filename

    Returns:
        The s3 object key where the parquet file was saved
        ( eg "/dim_transaction/dim_transaction_20261216.parquet)
    """
    
    if s3_client is None:
        s3_client = boto3.client("s3")
        
    if run_date is None:
        run_date = datetime.now(UTC)
        
    # 1. build the target s3 path using the YYYYMMDD naming convention
    date_str = run_date.strftime("%Y%m%d")
    s3_key = f"dim_transaction/dim_transaction_{date_str}.parquet"
    
    # 2. Write the Dataframe to a Parquet binary in memory(RAM)
    
    parquet_buffer = BytesIO()
    dim_transaction_df.to_parquet(parquet_buffer,index=False,engine="pyarrow")
    parquet_buffer.seek(0)
    
    # 3. Upload the binary Parquet directly to s3
    s3_client.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=parquet_buffer.getvalue(),
    )
    
    return s3_key