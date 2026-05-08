"""Streamlit dashboard — Olist top products.

Lê `olist_raw.v_top_products` (ClickHouse) e oferece filtros por categoria,
métrica e Top N. Atualiza-se a cada nova ingestão (cache de 60s).
"""

import os
from datetime import datetime, timezone
from typing import Optional

import clickhouse_connect
import pandas as pd
import streamlit as st

CH_HOST     = os.getenv("CLICKHOUSE_HOST", "clickhouse")
CH_PORT     = int(os.getenv("CLICKHOUSE_PORT", "8123"))
CH_USER     = os.getenv("CLICKHOUSE_USER", "dashboard")
CH_PASSWORD = os.getenv("CLICKHOUSE_PASSWORD", "dashboard")

st.set_page_config(page_title="Olist — Top Produtos", layout="wide")


@st.cache_resource
def get_client():
    return clickhouse_connect.get_client(
        host=CH_HOST, port=CH_PORT,
        username=CH_USER, password=CH_PASSWORD,
    )


@st.cache_data(ttl=60)
def load_top_products() -> pd.DataFrame:
    return get_client().query_df("SELECT * FROM olist_raw.v_top_products")


@st.cache_data(ttl=60)
def load_last_ingest() -> Optional[int]:
    df = get_client().query_df(
        "SELECT max(unixtime) AS u FROM olist_raw.ingestion"
    )
    if df.empty or pd.isna(df["u"].iloc[0]):
        return None
    return int(df["u"].iloc[0])


st.title("Olist — Produtos mais vendidos")

last = load_last_ingest()
if last:
    when = datetime.fromtimestamp(last, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    st.caption(f"Fonte: `olist_raw.v_top_products` · última ingestão: `unixtime={last}` ({when})")
else:
    st.caption("Fonte: `olist_raw.v_top_products`")

df = load_top_products()
if df.empty:
    st.warning("A view não retornou dados. Rode o ingestor: `docker exec olist_ingestor python3 /app/ingest_minio.py`.")
    st.stop()

st.sidebar.header("Filtros")
top_n = st.sidebar.slider("Top N", min_value=5, max_value=100, value=20, step=5)
metric = st.sidebar.radio(
    "Ordenar por",
    options=["units_sold", "revenue", "avg_price"],
    format_func=lambda x: {
        "units_sold": "Unidades vendidas",
        "revenue":    "Receita total",
        "avg_price":  "Ticket médio",
    }[x],
)
all_categories = sorted({c for c in df["product_category_en"].dropna().unique() if c})
selected_cats = st.sidebar.multiselect("Categorias (EN)", all_categories)

filtered = df[df["product_category_en"].isin(selected_cats)] if selected_cats else df
top = filtered.sort_values(metric, ascending=False).head(top_n)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Produtos (recorte)", f"{len(filtered):,}")
c2.metric("Unidades vendidas",  f"{int(filtered['units_sold'].sum()):,}")
c3.metric("Receita total",      f"R$ {filtered['revenue'].sum():,.2f}")
units_sum = int(filtered["units_sold"].sum()) or 1
c4.metric("Ticket médio",       f"R$ {filtered['revenue'].sum() / units_sum:,.2f}")

st.subheader(f"Top {top_n} produtos — {metric}")
st.dataframe(top, use_container_width=True, height=420, hide_index=True)

left, right = st.columns(2)
with left:
    st.subheader(f"Top {top_n} — {metric} (barras)")
    st.bar_chart(top.set_index("product_id")[[metric]])
with right:
    st.subheader("Por categoria — unidades vendidas")
    by_cat = (
        filtered.groupby("product_category_en", dropna=False)
        .agg(units_sold=("units_sold", "sum"),
             revenue=("revenue", "sum"),
             products=("product_id", "count"))
        .sort_values("units_sold", ascending=False)
        .reset_index()
    )
    st.bar_chart(by_cat.set_index("product_category_en")[["units_sold"]].head(20))

with st.expander("Tabela completa por categoria"):
    st.dataframe(by_cat, use_container_width=True, hide_index=True)
