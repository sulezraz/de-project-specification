import json
import os

import boto3
import psycopg
from dotenv import load_dotenv

load_dotenv(".env.development")


def get_connection(database=None):
    """Establish a connection to the PostgreSQL data warehouse using Psycopg.
    Retrieve warehouse credentials from environment variables or AWS Secrets Manager when a secret name is configured.

    Returns:
        An active Psycopg connection to the data warehouse.
    Raises:
        RuntimeError: If no database name is provided or configured.
        psycopg.OperationalError: If the database connection fails.
    """
    secret_name = os.getenv("DB_SECRET_NAME")

    if secret_name:
        client = boto3.client("secretsmanager")
        secret = json.loads(
            client.get_secret_value(SecretId=secret_name)["SecretString"]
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
        connect_timeout=5,
    )
    return connection
