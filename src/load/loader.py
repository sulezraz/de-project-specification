"""
Load transformed data into the PostgreSQL data warehouse.

Prepare records from pandas DataFrames, construct parameterised SQL
UPSERT statements and insert or update dimension and fact tables.

Manage database transactions and roll back changes if loading fails.
"""

# ----------------IMPORTS----------------------
from functools import partial

import pandas as pd
from rich.pretty import pprint as rich_pprint

from .connection import get_connection

pprint = partial(rich_pprint, expand_all=True)


# ----------------FUNCTIONS--------------------
def prepare_records(currency_df: pd.DataFrame):
    """Prepare currency dimension records for loading into the data warehouse.
        Validate the input DataFrame, extract column names and convert rows
        into tuples suitable for parameterised SQL statements.

    Args:
        currency_df: DataFrame containing transformed currency records.
    Returns:
        A tuple containing a list of column names and a list of record
        tuples, or None if the DataFrame is empty.
    Raises:
        TypeError: If currency_df is not a pandas DataFrame.
    """

    # Check for empty records
    if currency_df.empty:
        return
    # Validate the input type
    if not isinstance(currency_df, pd.DataFrame):
        raise TypeError("currency_df must be a pandas DataFrame")

    # Extract column names as a list for constructing the SQL statement
    columns = currency_df.columns.tolist()

    # Convert rows into plain tuples, excluding the DataFrame index, for SQL insertion
    records = list(currency_df.itertuples(index=False, name=None))

    return columns, records


def build_upsert_query(df):
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.executemany(
            """--sql
                INSERT INTO test.dim_currency (
                    currency_id, currency_code, currency_name
                )
                VALUES (%s, %s, %s)
                ON CONFLICT (currency_id)
                DO UPDATE SET
                    currency_code = EXCLUDED.currency_code,
                    currency_name = EXCLUDED.currency_name
                """,
            df[["currency_id", "currency_code", "currency_name"]].itertuples(
                index=False, name=None
            ),
        )
