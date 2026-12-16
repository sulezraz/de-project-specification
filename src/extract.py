from src.connection import get_connection
from psycopg import sql
import csv
import pandas as pd
from raw_ingest import ingest

def lambda_handler(event,context):
    tables = ["sales_order","design","currency","staff","counterparty","address","department","purchase_order","payment_type","payment","transaction"]
    for table in tables:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                query = sql.SQL("SELECT * FROM {}").format(
                    sql.Identifier(table)
                )

                cursor.execute(query)
                columns = [col.name for col in cursor.description]
                records = cursor.fetchall()

                file_path = f"/tmp/data/raw/{table}.csv"
            
                with open (file_path,"w",newline = "") as file:
                    writer = csv.writer(file)
                    writer.writerow(columns)
                    writer.writerows(records)
                ingest(file)
