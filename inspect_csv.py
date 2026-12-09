import os
import boto3
from dotenv import load_dotenv
from contextlib import closing

# Load environment variables
load_dotenv()

# Connect to SeaweedFS
s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("S3_ENDPOINT_URL"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name="us-east-1"
)

# List of CSV files in SeaweedFS
files = [
    "Instacart/aisles.csv",
    "Instacart/departments.csv",
    "Instacart/products.csv",
    "Instacart/orders-3.csv",
    "Instacart/order_products.csv"
]

# Inspect each CSV file
for file in files:

    response = s3.get_object(
        Bucket=os.getenv("S3_BUCKET"),
        Key=file
    )

    print("\nFile:", file)

    with closing(response["Body"]) as body:
        lines = body.iter_lines()

        # Print column names
        header = next(lines).decode("utf-8-sig")
        print("Columns:", header)

        # Print first three data lines
        for _ in range(3):
            print(next(lines, b"").decode("utf-8"))