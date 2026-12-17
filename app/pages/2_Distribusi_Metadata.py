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
    BI_PALETTE,
    inject_custom_css,
    render_sidebar_brand,
    render_hero,
    render_kpi_card,
    render_panel_header,
    style_plotly,
)

st.set_page_config(page_title="Distribusi Metadata", layout="wide")
inject_custom_css()
render_sidebar_brand()

df_raw = load_modeling_assignments()

st.sidebar.markdown("**Filter Metadata**")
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

render_hero(
    badge="Analisis Silang · Metadata Perkara",
    title="Distribusi Topik Berdasarkan Metadata Putusan",
    subtitle="Peta keterkaitan topik semantik terhadap sub-klasifikasi tindak pidana, sebaran wilayah provinsi, lembaga peradilan, dan durasi vonis hukuman.",
    status="Outlier Disertakan" if include_outlier else "Khusus 31 Topik Aktif",
)

if df.empty:
    st.warning("Tidak ada dokumen yang cocok dengan kombinasi filter saat ini. Silakan longgarkan filter di sidebar.")
    st.stop()

lama_num = pd.to_numeric(df["lama_hukuman"], errors="coerce")
med_huk = f"{lama_num.median():,.0f} hari" if lama_num.notna().any() else "-"

k1, k2, k3 = st.columns(3)
with k1:
    sub_note = (
        f"Dari {len(df_raw):,} data latih (termasuk outlier)"
        if include_outlier
        else f"Dari {len(df_raw):,} data latih (tanpa 1.333 outlier)"
    )
    render_kpi_card("Dokumen Terfilter", f"{len(df):,}", sub_note, accent="blue", icon="docs")
with k2:
    render_kpi_card(
        "Pengadilan Tercakup",
        f"{df['lembaga_peradilan'].nunique()} PN",
        f"{df['provinsi'].nunique()} provinsi aktif",
        accent="teal",
        icon="court",
    )
with k3:
    render_kpi_card(
        "Median Lama Hukuman",
        med_huk,
        f"Sub-klasifikasi unik: {df['sub_klasifikasi'].nunique()}",
        accent="amber",
        icon="clock",
    )

st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

# 1. Heatmap
with st.container(border=True):
    render_panel_header(
        "1. Topik × Sub-Klasifikasi Tindak Pidana (Top 10 × Top 10)",
        tag="Cross-Tab Heatmap",
        desc="Gradasi warna memperlihatkan konsentrasi dominan antara klaster semantik dan kategori perkara MA.",
    )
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
        color_continuous_scale=[
            [0.0, "#F8FAFC"],
            [0.15, "#CCFBF1"],
            [0.45, "#2DD4BF"],
            [0.75, "#2563EB"],
            [1.0, "#1E3A8A"],
        ],
        labels=dict(x="Sub-Klasifikasi", y="Topik", color="Jumlah Dokumen"),
    )
    fig_heat = style_plotly(fig_heat, height=480)
    st.plotly_chart(fig_heat, width="stretch")

st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="medium")

with col1:
    with st.container(border=True):
        render_panel_header(
            "2. Distribusi per Provinsi",
            tag="Wilayah",
            desc="Jumlah putusan terfilter pada masing-masing provinsi.",
        )
        prov_counts = df["provinsi"].str.upper().value_counts().reset_index()
        prov_counts.columns = ["Provinsi", "Jumlah Dokumen"]
        fig_prov = px.bar(
            prov_counts,
            x="Provinsi",
            y="Jumlah Dokumen",
            text="Jumlah Dokumen",
            color="Provinsi",
            color_discrete_sequence=BI_PALETTE,
        )
        fig_prov.update_traces(texttemplate="%{text:,}", textposition="outside", marker_line_width=0)
        fig_prov.update_layout(showlegend=False)
        fig_prov = style_plotly(fig_prov, height=370)
        st.plotly_chart(fig_prov, width="stretch")

with col2:
    with st.container(border=True):
        render_panel_header(
            "3. Top 10 Lembaga Peradilan",
            tag="Pengadilan Negeri",
            desc="Sepuluh pengadilan negeri dengan volume putusan tertinggi.",
        )
        lemb_counts = df["lembaga_peradilan"].value_counts().head(10).reset_index()
        lemb_counts.columns = ["Lembaga Peradilan", "Jumlah Dokumen"]
        fig_lemb = px.bar(
            lemb_counts.sort_values("Jumlah Dokumen", ascending=True),
            x="Jumlah Dokumen",
            y="Lembaga Peradilan",
            orientation="h",
            text="Jumlah Dokumen",
            color="Jumlah Dokumen",
            color_continuous_scale=["#5EEAD4", "#0D9488", "#0F766E"],
        )
        fig_lemb.update_traces(texttemplate="%{text:,}", textposition="outside", marker_line_width=0)
        fig_lemb.update_layout(showlegend=False, coloraxis_showscale=False)
        fig_lemb = style_plotly(fig_lemb, height=370)
        st.plotly_chart(fig_lemb, width="stretch")

st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

with st.container(border=True):
    render_panel_header(
        "4. Distribusi Lama Hukuman (Hari) pada Top 10 Topik",
        tag="Boxplot Vonis",
        desc="Merangkum median, rentang kuartil (Q25–Q75), dan variasi durasi vonis pidana per klaster.",
    )
    df_huk = df.loc[df["topic_label"].isin(top_topics) & lama_num.notna(), ["topic_label"]].copy()
    df_huk["lama_hukuman_num"] = lama_num.loc[df_huk.index]

    fig_box = px.box(
        df_huk,
        x="lama_hukuman_num",
        y="topic_label",
        orientation="h",
        points=False,
        color="topic_label",
        color_discrete_sequence=BI_PALETTE,
        labels={"lama_hukuman_num": "Lama Hukuman (Hari)", "topic_label": ""},
    )
    fig_box.update_layout(showlegend=False)
    fig_box = style_plotly(fig_box, height=460)
    st.plotly_chart(fig_box, width="stretch")
