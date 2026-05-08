-- olist_raw.v_top_products
-- Schema-on-read: lê três arquivos do landing JSON (order_items + products + translation)
-- e retorna unidades vendidas, receita e ticket médio por produto.
-- Filtra pela última ingestão de cada `tag` (max(unixtime)) para ser idempotente
-- frente a reingestões repetidas.

CREATE OR REPLACE VIEW olist_raw.v_top_products AS
WITH
    items AS (
        SELECT
            data.product_id::String  AS product_id,
            data.price::Float64      AS price
        FROM olist_raw.ingestion
        WHERE tag = 'olist_order_items_dataset.csv'
          AND unixtime = (
              SELECT max(unixtime) FROM olist_raw.ingestion
              WHERE tag = 'olist_order_items_dataset.csv'
          )
    ),
    products AS (
        SELECT
            data.product_id::String            AS product_id,
            data.product_category_name::String AS category_pt
        FROM olist_raw.ingestion
        WHERE tag = 'olist_products_dataset.csv'
          AND unixtime = (
              SELECT max(unixtime) FROM olist_raw.ingestion
              WHERE tag = 'olist_products_dataset.csv'
          )
    ),
    translations AS (
        SELECT
            data.product_category_name::String         AS category_pt,
            data.product_category_name_english::String AS category_en
        FROM olist_raw.ingestion
        WHERE tag = 'product_category_name_translation.csv'
          AND unixtime = (
              SELECT max(unixtime) FROM olist_raw.ingestion
              WHERE tag = 'product_category_name_translation.csv'
          )
    )
SELECT
    items.product_id                AS product_id,
    products.category_pt            AS product_category_pt,
    translations.category_en        AS product_category_en,
    count()                         AS units_sold,
    round(sum(items.price), 2)      AS revenue,
    round(avg(items.price), 2)      AS avg_price
FROM items
LEFT JOIN products     ON items.product_id    = products.product_id
LEFT JOIN translations ON products.category_pt = translations.category_pt
GROUP BY items.product_id, products.category_pt, translations.category_en
ORDER BY units_sold DESC;
