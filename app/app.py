import sys
from pathlib import Path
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
    inject_custom_css,
    render_sidebar_brand,
    render_hero,
    render_kpi_card,
)

st.set_page_config(
    page_title="BERTopic Putusan Pidana MA RI",
    page_icon="⚖️",
    layout="wide",
)

inject_custom_css()
render_sidebar_brand()

render_hero(
    badge="Topic Modeling Semantik • Dataset Indo-Law",
    title="⚖️ Putusan Pidana Mahkamah Agung RI",
    subtitle=(
        "Eksplorasi tema semantik pada kolom pertimbangan_hukum menggunakan "
        "Multilingual-E5-Base, UMAP, HDBSCAN, c-TF-IDF, dan Maximal Marginal Relevance (MMR)."
    ),
)

df_mod = load_modeling_assignments()
df_demo = load_demo_assignments()
df_info = load_topic_info()
cfg = load_json("model_config.json")

total_mod = len(df_mod)
total_demo = len(df_demo)
total_all = total_mod + total_demo
n_topics = int((df_info["Topic"] != -1).sum())
n_outlier_mod = int((df_mod["topic_final"] == -1).sum())
pct_outlier_mod = (n_outlier_mod / total_mod * 100) if total_mod else 0.0
n_outlier_demo = int((df_demo["topic_final"] == -1).sum())

# 4 Kartu KPI Modern
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card(
        "Total Dokumen Valid",
        f"{total_all:,}",
        f"Latih 90%: {total_mod:,} • Demo 10%: {total_demo:,}",
        accent="blue",
    )
with c2:
    render_kpi_card(
        "Topik Terbentuk",
        f"{n_topics} Topik",
        "Klaster Aktif: Topik 0 s.d. Topik 30",
        accent="yellow",
    )
with c3:
    render_kpi_card(
        "Outlier (-1) Data Latih",
        f"{n_outlier_mod:,} dok",
        f"{pct_outlier_mod:.2f}% • Demo 10%: {n_outlier_demo:,} dok",
        accent="blue",
    )
with c4:
    render_kpi_card(
        "Encoder & Dimensi",
        "768-D",
        "multilingual-e5-base (L2-norm)",
        accent="yellow",
    )

st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

col_left, col_right = st.columns([1.4, 1], gap="large")

with col_left:
    st.markdown(
        """
        <div class="content-card">
            <h3>🎯 Latar Belakang & Tujuan Penelitian</h3>
            <p style="color:#334155; font-size:0.93rem; line-height:1.65;">
                Dokumen putusan pidana Mahkamah Agung RI memuat bagian <strong>pertimbangan hukum</strong>
                (<code>pertimbangan_hukum</code>) yang merangkum penilaian majelis hakim atas fakta persidangan,
                alat bukti, dan penerapan pasal. Skala ribuan dokumen membuat pemetaan tema secara manual
                sangat memakan waktu.
            </p>
            <div class="pipe-item">
                <strong>1. Pemetaan Tema Semantik:</strong> Mengelompokkan dokumen berdasarkan kesamaan makna
                dengan BERTopic serta mengekstrak 10 kata/frasa representatif tiap topik melalui MMR.
            </div>
            <div class="pipe-item">
                <strong>2. Audit Kualitas & Metadata:</strong> Mengukur <em>Coherence</em> (C<sub>v</sub>),
                <em>Topic Diversity</em>, DBCV, <em>Silhouette</em>, DBI, menganalisis outlier (<code>-1</code>),
                memetakan distribusi metadata, serta menguji prediksi dokumen baru.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="content-card">
            <h3>⚙️ Arsitektur Pipeline</h3>
            <div class="pipe-item"><strong>Embedding:</strong> <code>{cfg.get('embedding_model', 'intfloat/multilingual-e5-base')}</code> — prefix <code>"passage: "</code>, maks. 512 token, overlap 32, mean pooling + L2-norm.</div>
            <div class="pipe-item"><strong>Reduksi Dimensi (UMAP):</strong> <code>n_neighbors=15</code>, <code>n_components=5</code>, <code>min_dist=0.0</code>, <code>metric="cosine"</code>.</div>
            <div class="pipe-item"><strong>Clustering (HDBSCAN):</strong> <code>min_cluster_size=30</code>, <code>min_samples=10</code>, <code>metric="euclidean"</code>, <code>method="eom"</code>.</div>
            <div class="pipe-item"><strong>Representasi Topik:</strong> n-gram (1,2) + stopword Indonesia & hukum, c-TF-IDF, MMR (<code>diversity=0.3</code>, <code>top_n=10</code>).</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_right:
    st.markdown(
        """
        <div class="content-card">
            <h3>🧭 Jelajahi Modul Aplikasi</h3>
            <p style="color:#64748B; font-size:0.88rem; margin-bottom:0.6rem;">
                Klik modul di bawah atau pilih dari menu sidebar sebelah kiri:
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link(
        "pages/1_Eksplorasi_Topik.py",
        label="📚 Eksplorasi Topik — Ukuran 31 topik, kata kunci MMR & contoh dokumen",
        use_container_width=True,
    )
    st.page_link(
        "pages/2_Distribusi_Metadata.py",
        label="📊 Distribusi Metadata — Sub-klasifikasi, provinsi, pengadilan & hukuman",
        use_container_width=True,
    )
    st.page_link(
        "pages/3_Prediksi_Dokumen.py",
        label="🔮 Prediksi Dokumen — Uji hold-out 10% (instan/live) & teks baru",
        use_container_width=True,
    )
    st.page_link(
        "pages/4_Evaluasi.py",
        label="📈 Evaluasi Model — Coherence, Diversity, HDBSCAN, Outlier & Hold-Out",
        use_container_width=True,
    )
