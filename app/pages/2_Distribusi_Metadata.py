import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.loader import load_modeling_assignments
from utils.style import (
    inject_custom_css,
    render_sidebar_brand,
    render_hero,
    render_kpi_card,
    style_plotly,
)

st.set_page_config(page_title="Distribusi Metadata", page_icon="📊", layout="wide")
inject_custom_css()
render_sidebar_brand()

render_hero(
    badge="Analisis Silang • Metadata Perkara",
    title="📊 Distribusi Topik Berdasarkan Metadata Putusan",
    subtitle="Peta keterkaitan topik semantik terhadap sub-klasifikasi tindak pidana, sebaran wilayah provinsi, lembaga peradilan, dan durasi vonis hukuman.",
)

df_raw = load_modeling_assignments()

st.sidebar.header("Filter Metadata")
include_outlier = st.sidebar.checkbox("Sertakan Outlier (-1)", value=False)
mask = pd.Series(True, index=df_raw.index)
if not include_outlier:
    mask &= df_raw["topic_final"] != -1

prov_list = sorted(df_raw.loc[mask, "provinsi"].dropna().unique().tolist())
selected_prov = st.sidebar.multiselect("Provinsi", prov_list, default=prov_list)

sub_list = sorted(df_raw.loc[mask, "sub_klasifikasi"].dropna().unique().tolist())
selected_sub = st.sidebar.multiselect("Sub-Klasifikasi (kosong = semua)", sub_list)

lemb_list = sorted(df_raw.loc[mask, "lembaga_peradilan"].dropna().unique().tolist())
selected_lemb = st.sidebar.multiselect("Lembaga Peradilan (kosong = semua)", lemb_list)

if selected_prov:
    mask &= df_raw["provinsi"].isin(selected_prov)
if selected_sub:
    mask &= df_raw["sub_klasifikasi"].isin(selected_sub)
if selected_lemb:
    mask &= df_raw["lembaga_peradilan"].isin(selected_lemb)

df = df_raw.loc[mask]

if df.empty:
    st.warning("Tidak ada dokumen yang cocok dengan kombinasi filter saat ini. Silakan longgarkan filter di sidebar.")
    st.stop()

# Ringkasan Filter KPI
lama_num = pd.to_numeric(df["lama_hukuman"], errors="coerce")
med_huk = f"{lama_num.median():,.0f} hari" if lama_num.notna().any() else "-"

k1, k2, k3 = st.columns(3)
with k1:
    render_kpi_card("Dokumen Terfilter", f"{len(df):,}", f"Dari {len(df_raw):,} dokumen latih", accent="blue")
with k2:
    render_kpi_card("Pengadilan Tercakup", f"{df['lembaga_peradilan'].nunique()} PN", f"{df['provinsi'].nunique()} provinsi aktif", accent="yellow")
with k3:
    render_kpi_card("Median Lama Hukuman", med_huk, f"Sub-klasifikasi unik: {df['sub_klasifikasi'].nunique()}", accent="blue")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# 1. Topik x Sub-Klasifikasi (Heatmap)
st.subheader("1. Topik × Sub-Klasifikasi Tindak Pidana (Top 10 × Top 10)")
top_topics = df["topic_label"].value_counts().head(10).index
top_subs = df["sub_klasifikasi"].value_counts().head(10).index
ct_sub = pd.crosstab(
    df.loc[df["topic_label"].isin(top_topics), "topic_label"],
    df.loc[df["sub_klasifikasi"].isin(top_subs), "sub_klasifikasi"],
)
fig_heat = px.imshow(
    ct_sub,
    text_auto=True,
    aspect="auto",
    color_continuous_scale="YlGnBu",
    labels=dict(x="Sub-Klasifikasi", y="Topik", color="Jumlah Dokumen"),
)
fig_heat = style_plotly(fig_heat, height=500)
st.plotly_chart(fig_heat, width="stretch")
st.caption(
    "**Alasan pemilihan visual:** *Heatmap* dipilih untuk tabulasi silang dua variabel kategorikal berkardinalitas tinggi agar keselarasan dominan langsung terbaca dari gradasi warna."
)

st.divider()

col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("2. Distribusi per Provinsi")
    prov_counts = df["provinsi"].value_counts().reset_index()
    prov_counts.columns = ["Provinsi", "Jumlah Dokumen"]
    fig_prov = px.bar(
        prov_counts,
        x="Provinsi",
        y="Jumlah Dokumen",
        text="Jumlah Dokumen",
        color="Provinsi",
        color_discrete_sequence=["#1D4ED8", "#2563EB", "#3B82F6", "#FACC15", "#0EA5E9"],
    )
    fig_prov.update_traces(textposition="outside")
    fig_prov.update_layout(showlegend=False)
    fig_prov = style_plotly(fig_prov, height=400)
    st.plotly_chart(fig_prov, width="stretch")
    st.caption(
        "**Alasan pemilihan visual:** *Vertical bar chart* efektif untuk membandingkan kategori berjumlah sedikit (5 provinsi) dengan label pendek."
    )

with col2:
    st.subheader("3. Top 10 Lembaga Peradilan")
    lemb_counts = df["lembaga_peradilan"].value_counts().head(10).reset_index()
    lemb_counts.columns = ["Lembaga Peradilan", "Jumlah Dokumen"]
    fig_lemb = px.bar(
        lemb_counts.sort_values("Jumlah Dokumen", ascending=True),
        x="Jumlah Dokumen",
        y="Lembaga Peradilan",
        orientation="h",
        text="Jumlah Dokumen",
        color_discrete_sequence=["#2563EB"],
    )
    fig_lemb.update_traces(textposition="outside")
    fig_lemb = style_plotly(fig_lemb, height=400)
    st.plotly_chart(fig_lemb, width="stretch")
    st.caption(
        "**Alasan pemilihan visual:** *Horizontal bar chart* menjaga nama pengadilan negeri tetap lurus dan mudah dibaca."
    )

st.divider()

st.subheader("4. Distribusi Lama Hukuman (Hari) pada Top 10 Topik")
df_huk = df.loc[df["topic_label"].isin(top_topics) & lama_num.notna(), ["topic_label"]].copy()
df_huk["lama_hukuman_num"] = lama_num.loc[df_huk.index]

fig_box = px.box(
    df_huk,
    x="lama_hukuman_num",
    y="topic_label",
    orientation="h",
    points=False,
    color_discrete_sequence=["#1D4ED8"],
    labels={"lama_hukuman_num": "Lama Hukuman (Hari)", "topic_label": ""},
)
fig_box = style_plotly(fig_box, height=480)
st.plotly_chart(fig_box, width="stretch")
st.caption(
    "**Alasan pemilihan visual:** *Boxplot* merangkum median, kuartil (Q25–Q75), dan rentang variasi durasi vonis pidana tanpa terdistorsi nilai ekstrem."
)
