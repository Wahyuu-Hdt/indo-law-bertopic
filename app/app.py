import sys
from pathlib import Path
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.loader import (
    load_modeling_assignments,
    load_demo_assignments,
    load_topic_info,
    load_json,
)
from utils.style import (
    BI_PALETTE,
    inject_custom_css,
    render_sidebar_brand,
    render_hero,
    render_kpi_card,
    render_panel_header,
    style_plotly,
)

st.set_page_config(
    page_title="BERTopic Putusan Pidana MA RI",
    layout="wide",
)

inject_custom_css()
render_sidebar_brand()

df_mod = load_modeling_assignments()
df_demo = load_demo_assignments()
df_info = load_topic_info()
cfg = load_json("model_config.json")
labels_map = load_json("topic_labels.json")

total_mod = len(df_mod)
total_demo = len(df_demo)
total_all = total_mod + total_demo
n_topics = int((df_info["Topic"] != -1).sum())
n_outlier_mod = int((df_mod["topic_final"] == -1).sum())
n_clustered_mod = total_mod - n_outlier_mod
pct_outlier_mod = (n_outlier_mod / total_mod * 100) if total_mod else 0.0
pct_clustered_mod = 100.0 - pct_outlier_mod
n_outlier_demo = int((df_demo["topic_final"] == -1).sum())

render_hero(
    badge="Executive Overview · Dataset Indo-Law",
    title="Dashboard Topic Modeling Putusan Pidana MA RI",
    subtitle=(
        "Pemetaan tema semantik pada bagian pertimbangan hukum menggunakan Multilingual-E5-Base, "
        "UMAP, HDBSCAN, c-TF-IDF, dan Maximal Marginal Relevance (MMR)."
    ),
    status=f"{total_all:,} Dokumen · {n_topics} Topik Aktif",
)

# 1. Baris KPI Utama (4 kartu dengan aksen warna semantik)
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card(
        "Total Dokumen Valid",
        f"{total_all:,}",
        f"Latih 90%: {total_mod:,} · Demo 10%: {total_demo:,}",
        accent="blue",
        icon="docs",
    )
with c2:
    render_kpi_card(
        "Klaster Topik Aktif",
        f"{n_topics} Topik",
        f"Cakupan terklaster: {pct_clustered_mod:.2f}% ({n_clustered_mod:,})",
        accent="teal",
        icon="layers",
    )
with c3:
    render_kpi_card(
        "Outlier (-1) Data Latih",
        f"{n_outlier_mod:,} dok",
        f"{pct_outlier_mod:.2f}% · Hold-out 10%: {n_outlier_demo:,} dok",
        accent="amber",
        icon="alert",
    )
with c4:
    render_kpi_card(
        "Vektor Embedding",
        "768-D",
        "multilingual-e5-base (L2-norm)",
        accent="violet",
        icon="cpu",
    )

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# 2. Baris Visualisasi Utama (Ala Executive BI Dashboard)
chart_left, chart_right = st.columns([1.45, 1], gap="medium")

with chart_left:
    with st.container(border=True):
        render_panel_header(
            "Top 8 Klaster Topik Terbesar",
            tag="Data Latih 90%",
            desc="Distribusi jumlah dokumen pada delapan klaster pidana paling dominan.",
        )
        df_top8 = df_info[df_info["Topic"] != -1].copy()
        if "Label_Final" not in df_top8.columns:
            df_top8["Label_Final"] = df_top8["Topic"].apply(
                lambda t: labels_map.get(str(int(t)), f"Topik {int(t)}")
            )
        df_top8 = df_top8.sort_values("Count", ascending=False).head(8)
        df_top8["Label_Short"] = df_top8["Label_Final"].apply(
            lambda s: s if len(str(s)) <= 42 else str(s)[:39] + "..."
        )

        fig_top = px.bar(
            df_top8.sort_values("Count", ascending=True),
            x="Count",
            y="Label_Short",
            orientation="h",
            text="Count",
            color="Count",
            color_continuous_scale=["#60A5FA", "#2563EB", "#0D9488"],
            labels={"Count": "Jumlah Dokumen", "Label_Short": ""},
            hover_data={"Label_Final": True, "Label_Short": False, "Count": ":,d"},
        )
        fig_top.update_traces(texttemplate="%{text:,}", textposition="outside", marker_line_width=0)
        fig_top.update_layout(showlegend=False, coloraxis_showscale=False)
        fig_top = style_plotly(fig_top, height=340)
        st.plotly_chart(fig_top, width="stretch")

with chart_right:
    with st.container(border=True):
        render_panel_header(
            "Proporsi Putusan per Provinsi",
            tag="5 Wilayah",
            desc="Sebaran geografis putusan pidana dalam korpus pemodelan.",
        )
        prov_df = df_mod["provinsi"].fillna("lainnya").str.upper().value_counts().reset_index()
        prov_df.columns = ["Provinsi", "Jumlah"]
        fig_donut = px.pie(
            prov_df,
            names="Provinsi",
            values="Jumlah",
            hole=0.58,
            color_discrete_sequence=BI_PALETTE,
        )
        fig_donut.update_traces(
            textposition="inside",
            textinfo="percent+label",
            textfont_size=11,
            marker=dict(line=dict(color="#FFFFFF", width=2)),
        )
        fig_donut.update_layout(
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.16, xanchor="center", x=0.5),
            annotations=[
                dict(
                    text=f"<b>{total_mod:,}</b><br><span style='font-size:11px;color:#64748B'>Dokumen</span>",
                    x=0.5,
                    y=0.5,
                    font_size=15,
                    showarrow=False,
                )
            ],
        )
        fig_donut = style_plotly(fig_donut, height=340)
        st.plotly_chart(fig_donut, width="stretch")

st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

# 3. Baris Bawah: Arsitektur Pipeline & Akses Cepat Modul
info_left, info_right = st.columns([1.45, 1], gap="medium")

with info_left:
    with st.container(border=True):
        render_panel_header(
            "Arsitektur Pipeline & Ruang Lingkup",
            tag="BERTopic v0.17",
            desc="Ringkasan tahapan pemrosesan teks pertimbangan hukum dari embedding hingga representasi MMR.",
        )
        st.markdown(
            f"""
            <div class="pipe-grid">
                <div class="pipe-box" style="border-top: 3px solid #2563EB;">
                    <span class="pipe-badge" style="background:#DBEAFE; color:#1E40AF;">01 · Embedding</span>
                    <p class="pipe-text"><strong>{cfg.get('embedding_model', 'intfloat/multilingual-e5-base')}</strong> — prefix <code>passage:</code>, maks. 512 token, overlap 32, mean pooling + L2-norm.</p>
                </div>
                <div class="pipe-box" style="border-top: 3px solid #0D9488;">
                    <span class="pipe-badge" style="background:#CCFBF1; color:#115E59;">02 · Reduksi UMAP</span>
                    <p class="pipe-text"><code>n_neighbors=15</code>, <code>n_components=5</code>, <code>min_dist=0.0</code>, metrik <code>cosine</code> (seed 42).</p>
                </div>
                <div class="pipe-box" style="border-top: 3px solid #D97706;">
                    <span class="pipe-badge" style="background:#FEF3C7; color:#92400E;">03 · Klaster HDBSCAN</span>
                    <p class="pipe-text"><code>min_cluster_size=30</code>, <code>min_samples=10</code>, metrik <code>euclidean</code>, metode <code>eom</code>.</p>
                </div>
                <div class="pipe-box" style="border-top: 3px solid #7C3AED;">
                    <span class="pipe-badge" style="background:#EDE9FE; color:#5B21B6;">04 · Representasi MMR</span>
                    <p class="pipe-text">n-gram (1,2) + stopword hukum Indonesia, c-TF-IDF, MMR <code>diversity=0.3</code>, <code>top_n=10</code>.</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with info_right:
    with st.container(border=True):
        render_panel_header(
            "Navigasi Modul Analitik",
            tag="4 Halaman",
            desc="Akses langsung fitur eksplorasi, filter metadata, prediksi live, dan audit evaluasi.",
        )
        st.page_link(
            "pages/1_Eksplorasi_Topik.py",
            label="Eksplorasi Topik — 31 klaster, kata kunci MMR & sampel putusan",
        )
        st.page_link(
            "pages/2_Distribusi_Metadata.py",
            label="Distribusi Metadata — Sub-klasifikasi, wilayah, pengadilan & vonis",
        )
        st.page_link(
            "pages/3_Prediksi_Dokumen.py",
            label="Prediksi Dokumen — Hold-out 10% (instan/live) & teks baru",
        )
        st.page_link(
            "pages/4_Evaluasi.py",
            label="Evaluasi Model — Coherence, Diversity, HDBSCAN & Audit Outlier",
        )
