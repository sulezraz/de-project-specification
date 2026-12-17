from src.connection import get_connection
from psycopg import sql
import csv
import pandas as pd
from raw_ingest import ingest

def extract_data(table_name,last_updated):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            query = sql.SQL("""
                SELECT *
                FROM {}
                WHERE last_updated > %s
            """).format(
                sql.Identifier(table_name)
            )

            cursor.execute(query, (last_updated,))
            
            records = cursor.fetchall()

            if not records: # If nothing has been updated stop and return None
                return None 

            columns = [col.name for col in cursor.description]

        file_path = f"/tmp/{table_name}.csv"
            
        with open (file_path,"w",newline = "") as file:
            writer = csv.writer(file)
            writer.writerow(columns)
            writer.writerows(records)
            
        return file_path


