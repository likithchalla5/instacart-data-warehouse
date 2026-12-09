import os
import boto3
import psycopg
from psycopg import sql
from dotenv import load_dotenv
from contextlib import closing

load_dotenv()

# Connect to SeaweedFS
s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("S3_ENDPOINT_URL"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name="us-east-1"
)

# Map CSV files to PostgreSQL tables
files = {
    "aisles": "Instacart/aisles.csv",
    "departments": "Instacart/departments.csv",
    "products": "Instacart/products.csv",
    "orders": "Instacart/orders-3.csv",
    "order_products": "Instacart/order_products.csv"
}

# Connect to PostgreSQL
with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
) as conn:

    with conn.cursor() as cur:

        for table, file in files.items():

            print(f"Loading {file} into {table}...")

            # Prevent accidentally loading into a populated table
            cur.execute(
                sql.SQL("SELECT EXISTS (SELECT 1 FROM {})")
                .format(sql.Identifier("public", table))
            )

            if cur.fetchone()[0]:
                raise ValueError(f"Table {table} is not empty.")

            # Retrieve CSV from SeaweedFS
            response = s3.get_object(
                Bucket=os.getenv("S3_BUCKET"),
                Key=file
            )

            # PostgreSQL bulk loading command
            copy_query = sql.SQL("""
                COPY {} FROM STDIN
                WITH (
                    FORMAT CSV,
                    HEADER TRUE,
                    DELIMITER ',',
                    QUOTE '"'
                )
            """).format(sql.Identifier("public", table))

            # Stream data into PostgreSQL
            with closing(response["Body"]) as body:
                with cur.copy(copy_query) as copy:

                    for chunk in body.iter_chunks(
                        chunk_size=1024 * 1024
                    ):
                        copy.write(chunk)

            print(f"{table} loaded successfully.")

print("All tables loaded and committed successfully!")