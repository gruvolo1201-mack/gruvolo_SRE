import boto3, pandas as pd, io, os

endpoint = os.getenv("S3_ENDPOINT_URL", "http://minio:9000")
bucket = os.getenv("S3_BUCKET_NAME", "olist")

s3 = boto3.client(
    "s3",
    endpoint_url=endpoint,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "minioadmin"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin"),
)

keys = [o["Key"] for o in s3.list_objects_v2(Bucket=bucket).get("Contents", [])]

for key in keys:
    obj = s3.get_object(Bucket=bucket, Key=key)
    df = pd.read_csv(io.BytesIO(obj["Body"].read()))
    print("=" * 80)
    print(f"FILE: {key}")
    print(f"shape: {df.shape[0]:,} rows x {df.shape[1]} cols")
    print("-- dtypes --")
    print(df.dtypes.to_string())
    print("-- head(3) --")
    print(df.head(3).to_string())
    nulls = df.isnull().sum()
    nulls = nulls[nulls > 0]
    print("-- nulls --")
    print(nulls.to_string() if len(nulls) else "(no nulls)")
    print()
