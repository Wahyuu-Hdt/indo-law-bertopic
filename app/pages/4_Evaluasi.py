import sys
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.loader import EVAL_DIR
from utils.style import (
    inject_custom_css,
    render_sidebar_brand,
    render_hero,
    render_kpi_card,
    render_panel_header,
)

st.set_page_config(page_title="Evaluasi Model", layout="wide")
inject_custom_css()
render_sidebar_brand()

render_hero(
    badge="Audit Kualitas · Metrik Kuantitatif & Kualitatif",
    title="Evaluasi Kualitas Topik & Audit Model",
    subtitle="Ringkasan performa koherensi topik (Cv & CNPMI), Topic Diversity sebelum vs sesudah MMR, validasi clustering HDBSCAN, audit outlier, serta stabilitas hold-out 10%.",
    status="Audit Terverifikasi",
)

if not EVAL_DIR.exists():
    st.error(f"Folder evaluasi tidak ditemukan di `{EVAL_DIR}`.")
    st.stop()


def show_csv_if_exists(filename: str, title: str):
    path = EVAL_DIR / filename
    if path.exists():
        st.markdown(f"**{title}**")
        st.dataframe(pd.read_csv(path), width="stretch", hide_index=True)


def show_img_if_exists(filename: str, title: str, rationale: str):
    path = EVAL_DIR / filename
    if path.exists():
        st.markdown(f"**{title}**")
        st.image(str(path), width="stretch")
        st.caption(rationale)


q_path = EVAL_DIR / "evaluasi_kualitas_topik_ringkasan.csv"
c_path = EVAL_DIR / "evaluasi_clustering_ringkasan.csv"
if q_path.exists() and c_path.exists():
    df_q = pd.read_csv(q_path)
    df_c = pd.read_csv(c_path)
    before = df_q[df_q["Tahap"] == "Sebelum MMR"].iloc[0]
    after = df_q[df_q["Tahap"] == "Sesudah MMR"].iloc[0]
    sil_val = df_c.loc[df_c["Metrik"] == "Silhouette Score", "Nilai"].iloc[0]
    dbi_val = df_c.loc[df_c["Metrik"] == "Davies-Bouldin Index", "Nilai"].iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Topic Coherence (Cv)",
            f"{after['Coherence_Cv']:.4f}",
            f"+{after['Coherence_Cv'] - before['Coherence_Cv']:.4f} vs sebelum MMR ({before['Coherence_Cv']:.4f})",
            accent="emerald",
            icon="check",
        )
    with k2:
        render_kpi_card(
            "Topic Diversity (MMR)",
            f"{after['Topic_Diversity']:.4f}",
            f"+{after['Topic_Diversity'] - before['Topic_Diversity']:.4f} ({after['Kata_Unik']} kata unik)",
            accent="blue",
            icon="layers",
        )
    with k3:
        render_kpi_card(
            "Silhouette (UMAP 5D)",
            f"{sil_val:.4f}",
            "Mendekati 1 = pemisahan kuat",
            accent="violet",
            icon="target",
        )
    with k4:
        render_kpi_card(
            "Davies-Bouldin (DBI)",
            f"{dbi_val:.4f}",
            "Mendekati 0 = klaster kompak",
            accent="amber",
            icon="gauge",
        )

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Kualitas Topik & MMR",
    "Clustering & Sensitivitas",
    "Audit Outlier (-1)",
    "Konsistensi Hold-Out 10%",
    "Keselarasan Metadata & Sampel",
])

with tab1:
    with st.container(border=True):
        render_panel_header(
            "Perbandingan Kualitas Representasi Sebelum vs Sesudah MMR",
            tag="Coherence & Diversity",
        )
        show_csv_if_exists("evaluasi_kualitas_topik_ringkasan.csv", "Ringkasan Metrik Koherensi & Keberagaman Kata")
        show_img_if_exists(
            "evaluasi_kualitas_topik_mmr.png",
            "Grafik Perbandingan Skor Sebelum vs Sesudah MMR",
            "Grouped bar chart membandingkan langsung 4 metrik evaluasi (Cv, CNPMI, Topic Diversity, Mean Pairwise Jaccard) sebelum dan sesudah MMR.",
        )
        c1, c2 = st.columns(2)
        with c1:
            show_csv_if_exists("evaluasi_coherence_per_topik.csv", "Skor Coherence (Cv & CNPMI) per Topik")
        with c2:
            show_csv_if_exists("evaluasi_topik_overlap_jaccard.csv", "Pasangan Topik dengan Overlap Kata Tertinggi (Jaccard)")

with tab2:
    with st.container(border=True):
        render_panel_header(
            "Evaluasi Struktur Cluster HDBSCAN & Uji Sensitivitas Parameter",
            tag="Internal Validation",
        )
        show_csv_if_exists("evaluasi_clustering_ringkasan.csv", "Ringkasan Metrik Validasi Internal Clustering (DBCV, Silhouette, DBI)")
        c1, c2 = st.columns(2)
        with c1:
            show_csv_if_exists("evaluasi_clustering_per_topik.csv", "DBCV & Silhouette Score per Topik")
        with c2:
            show_csv_if_exists("evaluasi_sensitivitas_hdbscan.csv", "Uji Sensitivitas Parameter HDBSCAN (ARI vs Model Final)")

with tab3:
    with st.container(border=True):
        render_panel_header(
            "Audit Dokumen Outlier (-1)",
            tag="Noise Analysis",
        )
        col_a, col_b = st.columns(2)
        with col_a:
            show_img_if_exists(
                "evaluasi_distribusi_outlier.png",
                "Proporsi Dokumen Outlier (-1) vs Masuk Topik",
                "Bar chart dua kategori menonjolkan perbandingan proporsi dokumen terklaster (86,16%) vs noise HDBSCAN (13,84%).",
            )
        with col_b:
            show_img_if_exists(
                "evaluasi_outlier_cosine_hist.png",
                "Distribusi Cosine Similarity ke Centroid Topik",
                "Histogram overlapping density memperlihatkan pergeseran distribusi kemiripan semantik antara dokumen ber-topik dan dokumen outlier.",
            )
        show_csv_if_exists("evaluasi_outlier_ringkasan.csv", "Ringkasan Jumlah Outlier")
        show_csv_if_exists("evaluasi_outlier_cosine_stats.csv", "Statistik Cosine Similarity ke Centroid")
        show_csv_if_exists("evaluasi_outlier_panjang_teks.csv", "Perbandingan Panjang Teks Outlier vs Non-Outlier")
        show_csv_if_exists("evaluasi_outlier_thresholds.csv", "Simulasi Ambang Batas Reduksi Outlier")
        show_csv_if_exists("evaluasi_outlier_metadata.csv", "Rasio Outlier per Kategori Metadata")
        show_csv_if_exists("evaluasi_outlier_sampel.csv", "Sampel 10 Dokumen Outlier (-1)")

with tab4:
    with st.container(border=True):
        render_panel_header(
            "Stabilitas Distribusi Topik: Modeling 90% vs Hold-Out 10%",
            tag="Hold-Out Stability",
        )
        show_csv_if_exists("evaluasi_konsistensi_ringkasan.csv", "Ringkasan Konsistensi Hold-Out 10%")
        show_img_if_exists(
            "evaluasi_konsistensi_distribusi.png",
            "Perbandingan Proporsi Topik pada Modeling 90% vs Hold-Out 10%",
            "Grouped bar chart antar-ID topik memverifikasi apakah proporsi tema pada data uji hold-out 10% mengikuti pola data latih 90%.",
        )
        show_csv_if_exists("evaluasi_konsistensi_per_topik.csv", "Rincian Proporsi & Selisih Persentase per Topik")

with tab5:
    with st.container(border=True):
        render_panel_header(
            "Keselarasan Topik dengan Sub-Klasifikasi & Inspeksi Kualitatif",
            tag="External Alignment",
        )
        show_csv_if_exists("evaluasi_alignment_subklasifikasi.csv", "Metrik Keselarasan Eksternal (NMI, ARI, Homogeneity, Completeness, V-Measure)")
        show_img_if_exists(
            "evaluasi_heatmap_topik_subklasifikasi.png",
            "Heatmap Keselarasan Top-15 Topik terhadap Top-12 Sub-Klasifikasi",
            "Heatmap beranotasi persentase menunjukkan kemurnian pemetaan topik semantik terhadap kategori perkara resmi Mahkamah Agung.",
        )
        show_csv_if_exists("evaluasi_purity_per_topik.csv", "Purity Sub-Klasifikasi Dominan per Topik")
        show_csv_if_exists("evaluasi_pemetaan_tidak_diketahui.csv", "Pemetaan Dokumen Berlabel 'tidak-diketahui' ke Topik")
        show_csv_if_exists("evaluasi_inspeksi_kualitatif_top3.csv", "Inspeksi Kualitatif Top-3 Dokumen Terdekat Centroid per Topik")
