from datetime import UTC, datetime

import boto3
import pandas as pd
import pytest
from moto import mock_aws

from src.transform.dim_transaction import (
    transform_dim_transaction,
    write_dim_transaction_to_s3,
)


@pytest.fixture
def sample_transaction_df():
    """"Sample raw transaction matching totesys schema"""
    return pd.DataFrame({
        "transaction_id":list(range(1,4)),
        "transaction_type":["PURCHASE","SALE","SALE"],
        "sales_order_id":[None,101,102],
        "purchase_order_id":[202,None,None],
        "created_at": [
                "2022-11-03 14:20:52.186",
                "2022-11-03 14:20:52.186",
                "2022-11-03 14:20:52.186",
            ],
            "last_updated": [
                "2022-11-03 14:20:52.186",
                "2022-11-03 14:20:52.186",
                "2022-11-03 14:20:52.186",
            ],
    })
    

def test_returns_dataframe_with_expected_columns(sample_transaction_df:pd.DataFrame,):
    
    
    # Arrange 
    expected_columns= [
        "transaction_id",
        "transaction_type",
        "sales_order_id",
        "purchase_order_id",
        
    ]

    # Act
    result_df= transform_dim_transaction(sample_transaction_df)
    
    # assert
    assert list(result_df.columns) == expected_columns
    assert len(result_df) == 3
    
def test_transform_dim_transaction_maps_values_and_types_correctly(sample_transaction_df:pd.DataFrame):
    
    # Arrange
    expected_df= pd.DataFrame(
        {
            "transaction_id":pd.Series(list(range(1,4)),dtype="int64"),
            "transaction_type":["PURCHASE","SALE","SALE"],
            "sales_order_id": pd.Series([None,101,102],dtype="Int64"),
            "purchase_order_id":pd.Series([202,None,None],dtype="Int64"),
        })
    
    # Act 
    
    result_df = transform_dim_transaction(sample_transaction_df)
        
    # Assert
    
    pd.testing.assert_frame_equal(result_df,expected_df)
    
    
def test_transform_dim_transaction_handles_empty_df():
    
    # Arrange 
    empty_transaction_df = pd.DataFrame(
        columns=[
            "transaction_id",
            "transaction_type",
            "sales_order_id",
            "purchase_order_id",
            "created_at",
            "last_updated",
        ]
    )
    
    # Act 
    result_df = transform_dim_transaction(empty_transaction_df)
    
    # Assert
    assert result_df.empty
    assert list(result_df.columns)==[
        "transaction_id",
        "transaction_type",
        "sales_order_id",
        "purchase_order_id",
    ]    
    
@mock_aws
def test_write_dim_transaction_to_s3_saves_parquet_with_expected_key(sample_transaction_df:pd.DataFrame):
     
     # Arrange 
      
      bucket_name="test_processed_bucket"
      s3_client = boto3.client("s3",region_name ="eu-west-2")
      s3_client.create_bucket(
          Bucket=bucket_name,
          CreateBucketConfiguration={"LocationConstraint":"eu-west-2"},
      )
      
      transformed_df = transform_dim_transaction(sample_transaction_df)
      run_date = datetime(2026,12,15,tzinfo=UTC)
      
      # Act
      
      s3_key = write_dim_transaction_to_s3(
          transformed_df,
          bucket_name=bucket_name,
          s3_client=s3_client,
          run_date=run_date,
      )
      
      # Assert
      assert s3_key == "dim_transaction/dim_transaction_20261215.parquet"
      objects = s3_client.list_objects_v2(
          Bucket=bucket_name,Prefix="dim_transaction/")
      
      assert objects["KeyCount"] ==1