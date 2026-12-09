import os
import boto3
from dotenv import load_dotenv

# Load configuration from .env
load_dotenv()

# Connect to SeaweedFS
s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("S3_ENDPOINT_URL"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name="us-east-1"
)

# Retrieve files from the bucket
response = s3.list_objects_v2(
    Bucket=os.getenv("S3_BUCKET")
)

# Display file names
for obj in response.get("Contents", []):
    print(obj["Key"])