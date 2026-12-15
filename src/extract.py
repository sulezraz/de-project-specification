from src.connection import get_connection
from psycopg import sql
import csv
import pandas as pd

def extract_data(table_name):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            query = sql.SQL("SELECT * FROM {}").format(
                sql.Identifier(table_name)
            )

            cursor.execute(query)
            columns = [col.name for col in cursor.description]
            records = cursor.fetchall()

            file_path = f"data/raw/{table_name}.csv"
            
            with open (file_path,"w",newline = "") as file:
                writer = csv.writer(file)
                writer.writerow(columns)
                writer.writerows(records)
            
            return file_path


if __name__ == "__main__":
    tables = ["sales_order","design","currency","staff","counterparty","address","department","purchase_order","payment_type","payment","transaction"]
    for table in tables:
        extract_data(table)