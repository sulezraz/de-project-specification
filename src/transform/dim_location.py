import pandas as pd

def transform_dim_location(address_df):

    dim_location = address_df.rename(columns={"address_id":"location_id"})

    