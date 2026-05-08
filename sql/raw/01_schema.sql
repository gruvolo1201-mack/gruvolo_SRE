-- Olist raw landing zone — schema-on-read.
-- Each row is one CSV record dropped as JSON, tagged with the source filename.
-- Append-only: every ingestion run adds fresh rows; lineage is preserved by `unixtime` + `tag`.

CREATE DATABASE IF NOT EXISTS olist_raw;

DROP TABLE IF EXISTS olist_raw.customers;
DROP TABLE IF EXISTS olist_raw.geolocation;
DROP TABLE IF EXISTS olist_raw.orders;
DROP TABLE IF EXISTS olist_raw.order_items;
DROP TABLE IF EXISTS olist_raw.order_payments;
DROP TABLE IF EXISTS olist_raw.order_reviews;
DROP TABLE IF EXISTS olist_raw.products;
DROP TABLE IF EXISTS olist_raw.sellers;
DROP TABLE IF EXISTS olist_raw.product_category_name_translation;

CREATE TABLE IF NOT EXISTS olist_raw.ingestion
(
    unixtime Int64,
    data     JSON,
    tag      LowCardinality(String)
)
ENGINE = MergeTree
ORDER BY (tag, unixtime);
