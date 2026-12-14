import pandas as pd


def transform_dim_counterparty(counterparty_df:pd.DataFrame,address_df)->pd.DataFrame:
    """ Joins counterparty and address dataframes on adress_id and formats to new dataframe to match dim_counterparty warehouse schema(star schema)"""
    
    target_columns = [
        "counterparty_id",
        "counterparty_legal_name",
        "counterparty_legal_address_line_1",
        "counterparty_legal_address_line_2",
        "counterparty_legal_district",
        "counterparty_legal_city",
        "counterparty_legal_postal_code",
        "counterparty_legal_country",
        "counterparty_legal_phone_number",
    ]
    
    if counterparty_df.empty:
        return pd.DataFrame(columns=target_columns)
    
    merged_df = pd.merge(
        counterparty_df,
        address_df,
        left_on= "legal_address_id",
        right_on="address_id",
        how = "left",
    )
    
    column_mapping = {
        "address_line_1": "counterparty_legal_address_line_1",
        "address_line_2": "counterparty_legal_address_line_2",
        "district": "counterparty_legal_district",
        "city": "counterparty_legal_city",
        "postal_code" : "counterparty_legal_postal_code",
        "country":"counterparty_legal_country",
        "phone":"counterparty_legal_phone_number",
    }
    
    merged_df = merged_df.rename(columns=column_mapping)
    
    return merged_df[target_columns]