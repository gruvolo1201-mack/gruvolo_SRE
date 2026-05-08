"""
Ingestor MinIO -> ClickHouse landing zone.

Lê todos os CSVs do bucket S3 (MinIO) e insere cada linha como uma linha em
`olist_raw.ingestion`:
    - unixtime: epoch (segundos) compartilhado por todas as linhas desta run
    - data:     o registro do CSV serializado como JSON
    - tag:      nome do arquivo de origem (ex: 'olist_orders_dataset.csv')

Reexecutar é seguro: cada run grava um novo `unixtime`, e a view
`olist_raw.v_top_products` filtra pelo max(unixtime) por tag.
"""

import io
import json
import os
import sys
import time

import boto3
import clickhouse_connect
import pandas as pd

S3_ENDPOINT = os.getenv("S3_ENDPOINT_URL", "http://minio:9000")
BUCKET      = os.getenv("S3_BUCKET_NAME", "olist")
S3_KEY      = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
S3_SECRET   = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")

CH_HOST     = os.getenv("CLICKHOUSE_HOST", "clickhouse")
CH_PORT     = int(os.getenv("CLICKHOUSE_PORT", "8123"))
CH_USER     = os.getenv("CLICKHOUSE_USER", "ingest")
CH_PASSWORD = os.getenv("CLICKHOUSE_PASSWORD", "ingest")
CH_DATABASE = os.getenv("CLICKHOUSE_DATABASE", "olist_raw")
CH_TABLE    = os.getenv("CLICKHOUSE_TABLE", "ingestion")

BATCH_SIZE  = int(os.getenv("INGEST_BATCH_SIZE", "50000"))


def build_ndjson(rows: list[dict], unixtime: int, tag: str) -> bytes:
    return b"\n".join(
        json.dumps(
            {"unixtime": unixtime, "data": row, "tag": tag},
            ensure_ascii=False,
        ).encode("utf-8")
        for row in rows
    )


def ingest_file(s3, ch, key: str, unixtime: int) -> int:
    obj = s3.get_object(Bucket=BUCKET, Key=key)
    df = pd.read_csv(io.BytesIO(obj["Body"].read()), dtype=str)
    df = df.where(df.notna(), None)
    rows = df.to_dict(orient="records")

    for i in range(0, len(rows), BATCH_SIZE):
        chunk = rows[i:i + BATCH_SIZE]
        ch.raw_insert(
            table=f"{CH_DATABASE}.{CH_TABLE}",
            column_names=["unixtime", "data", "tag"],
            insert_block=build_ndjson(chunk, unixtime, key),
            fmt="JSONEachRow",
        )
    return len(rows)


def main() -> int:
    s3 = boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id=S3_KEY,
        aws_secret_access_key=S3_SECRET,
    )
    ch = clickhouse_connect.get_client(
        host=CH_HOST, port=CH_PORT,
        username=CH_USER, password=CH_PASSWORD,
    )

    listing = s3.list_objects_v2(Bucket=BUCKET).get("Contents", [])
    keys = sorted(o["Key"] for o in listing if o["Key"].lower().endswith(".csv"))
    if not keys:
        print(f"[ingest] no .csv keys in s3://{BUCKET}/", file=sys.stderr)
        return 1

    unixtime = int(time.time())
    print(f"[ingest] run unixtime={unixtime}  bucket={BUCKET}  files={len(keys)}")

    total_rows = 0
    t_start = time.time()
    for key in keys:
        t0 = time.time()
        n = ingest_file(s3, ch, key, unixtime)
        total_rows += n
        print(f"[ingest]   {key:<55s} {n:>9,} rows  ({time.time()-t0:5.1f}s)")

    print(f"[ingest] DONE  total_rows={total_rows:,}  elapsed={time.time()-t_start:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
