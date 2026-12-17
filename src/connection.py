import os
import psycopg
from dotenv import load_dotenv

load_dotenv(".env.development")


def get_connection(database=None):
    db_name = database or os.getenv("PGDATABASE")
    db_user = os.getenv("PGUSER")
    db_password = os.getenv("PGPASSWORD")
    db_host = os.getenv("PGHOST")
    db_port = os.getenv("PGPORT")

    if not db_name:
        raise RuntimeError("PGDATABASE NOT SET")

    connection = psycopg.connect(
        dbname=db_name,
        user=db_user,
        password=db_password,
        host=db_host,
        port=db_port
    )

    return connection