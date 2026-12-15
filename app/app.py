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

st.set_page_config(
    page_title="BERTopic Putusan Pidana MA RI",
    page_icon="⚖️",
    layout="wide",
)

st.title("⚖️ Topic Modeling Putusan Pidana Mahkamah Agung RI")
st.caption(
    "Pemodelan Topik Semantik pada Kolom `pertimbangan_hukum` Dataset Indo-Law "
    "Menggunakan Multilingual-E5-Base, UMAP, HDBSCAN, c-TF-IDF, dan MMR"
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

# KPI Utama
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Total Dokumen Valid",
    f"{total_all:,}",
    f"90% Latih: {total_mod:,} | 10% Demo: {total_demo:,}",
)
c2.metric(
    "Jumlah Topik Terbentuk",
    f"{n_topics} Topik",
    "Topik 0 s.d. Topik 30",
)
c3.metric(
    "Outlier (-1) Data Latih",
    f"{n_outlier_mod:,} dok",
    f"{pct_outlier_mod:.2f}% (Demo 10%: {n_outlier_demo:,} dok)",
)
c4.metric(
    "Encoder & Dimensi",
    "768-D",
    "multilingual-e5-base (L2-norm)",
)

st.divider()

col_left, col_right = st.columns([1.35, 1])

with col_left:
    st.subheader("🎯 Latar Belakang & Tujuan Penelitian")
    st.markdown(
        """
        Dokumen putusan pidana Mahkamah Agung Republik Indonesia memuat bagian **pertimbangan hukum** (`pertimbangan_hukum`)
        yang menjelaskan penilaian hakim terhadap fakta persidangan, alat bukti, serta penerapan pasal pidana.
        Karena jumlah putusan mencapai ribuan dokumen dengan panjang teks bervariasi, identifikasi tema secara manual sangat memakan waktu.

        **Tujuan utama penelitian ini:**
        1. **Pemetaan Tema Semantik:** Mengelompokkan dokumen pertimbangan hukum berdasarkan kesamaan makna semantik menggunakan **BERTopic** serta mengekstrak 10 kata/frasa representatif tiap topik melalui **Maximal Marginal Relevance (MMR)**.
        2. **Evaluasi & Analisis Metadata:** Mengukur kualitas topik (*Topic Coherence* $C_v$, *Topic Diversity*, DBCV, *Silhouette*, DBI), mengaudit dokumen outlier (`-1`), memetakan sebaran topik berdasarkan metadata putusan (`sub_klasifikasi`, `provinsi`, `lembaga_peradilan`, `lama_hukuman`), dan menyediakan pengujian prediksi dokumen baru.
        """
    )

    st.subheader("⚙️ Ringkasan Konfigurasi Pipeline")
    st.markdown(
        f"""
        - **Embedding:** `{cfg.get('embedding_model', 'intfloat/multilingual-e5-base')}` (prefix `"passage: "`, maks. `512` token, *overlap* `32` token, *mean pooling* + L2-normalisasi)
        - **Reduksi Dimensi (UMAP):** `n_neighbors=15`, `n_components=5`, `min_dist=0.0`, `metric="cosine"`, `random_state=42`
        - **Clustering (HDBSCAN):** `min_cluster_size=30`, `min_samples=10`, `metric="euclidean"`, `cluster_selection_method="eom"`
        - **Representasi Topik:** `CountVectorizer` n-gram `(1, 2)` + stopword Indonesia & hukum, c-TF-IDF (`reduce_frequent_words=True`), MMR (`diversity=0.3`, `top_n_words=10`)
        """
    )

with col_right:
    st.subheader("🧭 Panduan Halaman Aplikasi")
    st.info(
        """
        Pilih halaman pada menu **sidebar sebelah kiri**:

        1. **📚 Eksplorasi Topik**
           Lihat perbandingan ukuran 31 topik, tabel kata kunci MMR, serta inspeksi contoh dokumen pada tiap topik.
        2. **📊 Distribusi Metadata**
           Analisis hubungan topik dengan *sub-klasifikasi* perkara, *provinsi*, *lembaga peradilan*, dan *lama hukuman* (dengan filter interaktif).
        3. **🔮 Prediksi Dokumen**
           Uji prediksi topik menggunakan dokumen hold-out 10% (instan maupun pipeline penuh) atau tempel teks pertimbangan hukum baru.
        4. **📈 Evaluasi**
           Tinjau skor *Coherence* ($C_v$), *Topic Diversity*, perbandingan sebelum vs sesudah MMR, validasi clustering, audit outlier, dan konsistensi hold-out.
        """
    )
