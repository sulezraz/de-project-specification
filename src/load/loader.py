"""
RUN FILE: `AWS_PROFILE=team python -m src.load.loader`

Load transformed currency data into the PostgreSQL data warehouse.

Prepare records from pandas DataFrames and execute parameterised SQL
UPSERT statements using Psycopg to insert new records and update existing
records in the test.dim_currency table.

Manage database connections and transactions using context managers,
automatically committing successful operations and rolling back failures.
"""

# ----------------IMPORTS----------------------
import pandas as pd

from .connection import get_connection


# ----------------FUNCTIONS--------------------
def prepare_records(currency_df: pd.DataFrame):
    """Prepare currency dimension records for loading into the data warehouse.
        Validate the input DataFrame, select required columns and convert rows
        into tuples suitable for parameterised SQL statements.

    Args:
        currency_df: DataFrame containing transformed currency records.
    Returns:
        A list of record tuples, or None if the DataFrame is empty.
    Raises:
        TypeError: If currency_df is not a pandas DataFrame.
        KeyError: If required DataFrame columns are missing.
    """

    # Validate the input type
    if not isinstance(currency_df, pd.DataFrame):
        raise TypeError("currency_df must be a pandas DataFrame")

    # Check for empty records
    if currency_df.empty:
        return

    # Select required columns in the correct SQL insertion order
    currency_df = currency_df[["currency_id", "currency_code", "currency_name"]]

    # Convert rows into plain tuples, excluding the DataFrame index, for SQL insertion
    records = list(currency_df.itertuples(index=False, name=None))

    return records


def upsert_currency(df: pd.DataFrame):
    """Insert or update currency records in the PostgreSQL data warehouse.
        Establish a warehouse connection and execute a parameterised UPSERT
        statement against test.dim_currency. Insert new records and update
        existing records when a currency_id conflict occurs.

    Args:
        df: DataFrame containing currency_id, currency_code and currency_name.
    Raises:
        TypeError: If df is not a pandas DataFrame.
        KeyError: If required DataFrame columns are missing.
        psycopg.Error: If the database connection or SQL execution fails.
    """

    # Prepare records for SQL insertion
    records = prepare_records(df)

    # Skip database connection if there are no records to load
    if not records:
        return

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
            records,
        )


# ----------------LOCAL TESTING----------------
if __name__ == "__main__":
    upsert_currency