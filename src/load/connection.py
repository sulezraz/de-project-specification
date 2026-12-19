# ----------------IMPORTS----------------------
import json
import os

import boto3
import psycopg
from dotenv import load_dotenv

# ------------------SETUP----------------------
load_dotenv(
    ".env.development"
)  # Enable local warehouse connections without AWS Secrets Manager

CONNECT_TIMEOUT = 5  # Prevent prolonged database connection attempts

SECRET_NAME = os.getenv(
    "DB_SECRET_NAME"
)  # Enable AWS Secrets Manager access when configured
if SECRET_NAME:
    client = boto3.client("secretsmanager")


# ----------------FUNCTIONS--------------------
def get_connection(database=None):
    if SECRET_NAME:
        secret = json.loads(
            client.get_secret_value(SecretId=SECRET_NAME)["SecretString"]
        )
        for key, value in secret.items():
            os.environ[key] = str(value)

    db_name = database or os.getenv("W_PGDATABASE")
    db_user = os.getenv("W_PGUSER")
    db_password = os.getenv("W_PGPASSWORD")
    db_host = os.getenv("W_PGHOST")
    db_port = os.getenv("W_PGPORT")

    if not db_name:
        raise RuntimeError("W_PGDATABASE NOT SET")

    connection = psycopg.connect(
        dbname=db_name,
        user=db_user,
        password=db_password,
        host=db_host,
        port=db_port,
        connect_timeout=CONNECT_TIMEOUT,
    )
    return connection


# ----------------LOCAL TESTING----------------
if __name__ == "__main__":
    pass
