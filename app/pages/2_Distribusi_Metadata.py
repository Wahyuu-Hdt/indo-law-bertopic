import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.loader import load_modeling_assignments

st.set_page_config(page_title="Distribusi Metadata", page_icon="📊", layout="wide")
from utils.style import inject_custom_css, render_sidebar_brand

inject_custom_css()
render_sidebar_brand()
st.title("📊 Distribusi Topik Berdasarkan Metadata Putusan")

df_raw = load_modeling_assignments().copy()

# Filter interaktif di sidebar
st.sidebar.header("Filter Metadata")
include_outlier = st.sidebar.checkbox("Sertakan Outlier (-1)", value=False)
df = df_raw if include_outlier else df_raw[df_raw["topic_final"] != -1].copy()

prov_list = sorted(df["provinsi"].dropna().unique().tolist())
selected_prov = st.sidebar.multiselect("Provinsi", prov_list, default=prov_list)

sub_list = sorted(df["sub_klasifikasi"].dropna().unique().tolist())
selected_sub = st.sidebar.multiselect("Sub-Klasifikasi (kosong = semua)", sub_list)

lemb_list = sorted(df["lembaga_peradilan"].dropna().unique().tolist())
selected_lemb = st.sidebar.multiselect("Lembaga Peradilan (kosong = semua)", lemb_list)

if selected_prov:
    df = df[df["provinsi"].isin(selected_prov)]
if selected_sub:
    df = df[df["sub_klasifikasi"].isin(selected_sub)]
if selected_lemb:
    df = df[df["lembaga_peradilan"].isin(selected_lemb)]

st.caption(f"Menampilkan **{len(df):,}** dokumen (dari {len(df_raw):,} dokumen latih) sesuai filter aktif.")

if df.empty:
    st.warning("Tidak ada dokumen yang cocok dengan kombinasi filter saat ini. Silakan longgarkan filter di sidebar.")
    st.stop()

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
fig_heat.update_layout(height=500)
st.plotly_chart(fig_heat, use_container_width=True)
st.caption(
    "**Alasan pemilihan visual:** *Heatmap* dipilih untuk memetakan tabulasi silang dua variabel kategorikal "
    "berkardinalitas tinggi (Topik × Sub-Klasifikasi) agar keselarasan dominan langsung terbaca dari gradasi warna dan angka sel."
)

st.divider()

# 2. Provinsi & 3. Lembaga Peradilan
col1, col2 = st.columns(2)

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
    )
    fig_prov.update_traces(textposition="outside")
    fig_prov.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig_prov, use_container_width=True)
    st.caption(
        "**Alasan pemilihan visual:** *Vertical bar chart* efektif untuk membandingkan kategori berjumlah sedikit (5 provinsi) "
        "dengan label sumbu X yang pendek."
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
    fig_lemb.update_layout(height=400, margin=dict(r=40))
    st.plotly_chart(fig_lemb, use_container_width=True)
    st.caption(
        "**Alasan pemilihan visual:** *Horizontal bar chart* menjaga nama pengadilan negeri (seperti `pn-sidoarjo`, "
        "`pn-bale-bandung`) tetap lurus dan mudah dibaca."
    )

st.divider()

# 4. Lama Hukuman (Boxplot per Topik)
st.subheader("4. Distribusi Lama Hukuman (Hari) pada Top 10 Topik")
df["lama_hukuman_num"] = pd.to_numeric(df["lama_hukuman"], errors="coerce")
df_huk = df[df["topic_label"].isin(top_topics) & df["lama_hukuman_num"].notna()]

fig_box = px.box(
    df_huk,
    x="lama_hukuman_num",
    y="topic_label",
    orientation="h",
    points=False,
    labels={"lama_hukuman_num": "Lama Hukuman (Hari)", "topic_label": ""},
)
fig_box.update_layout(height=480)
st.plotly_chart(fig_box, use_container_width=True)
st.caption(
    "**Alasan pemilihan visual:** *Boxplot* dipilih untuk `lama_hukuman` karena durasi vonis pidana memiliki sebaran "
    "menceng (*skewed*) dengan nilai ekstrem; boxplot merangkum median, kuartil (Q25–Q75), dan rentang variasi tanpa terdistorsi pencilan."
)
