import sys
import time
from pathlib import Path
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.loader import (
    load_demo_texts,
    load_demo_assignments,
    load_demo_single_text,
)
from utils.preprocessing import clean_legal_text, validate_cleaned_text, MIN_WORDS
from utils.inference import predict_document, get_mmr_keywords_for_topic
from utils.style import (
    inject_custom_css,
    render_sidebar_brand,
    render_hero,
    render_kpi_card,
    render_keyword_chips,
)

st.set_page_config(page_title="Prediksi Dokumen Baru", page_icon="🔮", layout="wide")
inject_custom_css()
render_sidebar_brand()

render_hero(
    badge="Inferensi Tanpa Fit Ulang • Hold-Out 10% & Teks Baru",
    title="🔮 Prediksi Topik Dokumen Putusan",
    subtitle="Uji konsistensi model pada 1.071 dokumen hold-out 10% secara instan maupun live via Hugging Face Inference API, atau masukkan teks pertimbangan hukum baru.",
)


def render_prediction_result(
    topic_id: int,
    label: str,
    keywords: list,
    strength: float,
    source_note: str,
):
    if topic_id == -1:
        st.warning(
            "⚠️ **Hasil: Outlier (-1) — Outlier (tidak masuk topik).** "
            "Dokumen ini berada di luar wilayah kepadatan cluster HDBSCAN sehingga tidak dimasukkan ke topik mana pun."
        )
    else:
        st.success(f"**{label}**")

    c1, c2 = st.columns(2)
    with c1:
        render_kpi_card("ID Topik", str(topic_id), source_note, accent="blue")
    with c2:
        render_kpi_card("Membership Strength", f"{strength:.4f}", "Kekuatan keanggotaan cluster HDBSCAN", accent="yellow")

    st.caption(
        "**Catatan Penting:** `membership_strength` adalah skor kekuatan keanggotaan cluster HDBSCAN, "
        "**bukan probabilitas terkalibrasi** dan **tidak merepresentasikan tingkat akurasi atau persentase keyakinan**."
    )

    if keywords:
        st.markdown("**Kata Kunci MMR Topik (Top 10):**")
        render_keyword_chips(keywords)


mode = st.radio(
    "Pilih Mode Prediksi:",
    ["Pilih dari data demo 10%", "Tempel artikel baru"],
    horizontal=True,
)
st.divider()

if mode == "Pilih dari data demo 10%":
    df_demo_meta = load_demo_texts()
    df_demo_pred = load_demo_assignments()

    df_merged = df_demo_meta.merge(
        df_demo_pred[["doc_id", "topic_final", "topic_label", "membership_strength"]],
        on="doc_id",
        how="inner",
    )

    selected_id = st.selectbox(
        "Pilih `doc_id` dari data hold-out 10% (1.071 dokumen):",
        df_merged["doc_id"].tolist(),
    )
    row = df_merged[df_merged["doc_id"] == selected_id].iloc[0]

    # Kolom teks_bersih diambil lazy hanya untuk 1 doc_id terpilih (hemat RAM)
    teks_bersih = load_demo_single_text(str(selected_id))
    saved_topic = int(row["topic_final"])
    saved_label = str(row["topic_label"])
    saved_strength = float(row["membership_strength"])
    saved_kw = get_mmr_keywords_for_topic(saved_topic)

    with st.expander("Lihat Metadata & Isi `teks_bersih` (tanpa cleaning ulang)", expanded=False):
        st.caption(
            f"**Provinsi:** `{row.get('provinsi', '-')}` | "
            f"**Lembaga Peradilan:** `{row.get('lembaga_peradilan', '-')}` | "
            f"**Sub-Klasifikasi:** `{row.get('sub_klasifikasi', '-')}` | "
            f"**Lama Hukuman:** `{row.get('lama_hukuman', '-')}` hari"
        )
        st.write(teks_bersih[:2500] + ("..." if len(teks_bersih) > 2500 else ""))

    st.subheader("1. Hasil Tersimpan (Instan)")
    render_prediction_result(
        saved_topic,
        saved_label,
        saved_kw,
        saved_strength,
        source_note="Sumber: topic_assignment_streamlit_10.parquet",
    )

    st.divider()
    st.subheader("2. Uji Pipeline Inferensi Penuh (Live)")
    st.info(
        "Tombol di bawah memproses `teks_bersih` melalui alur penuh: "
        "**chunking token (512, overlap 32) → prefix `passage: ` → encode `multilingual-e5-base` → "
        "mean pooling → L2-normalize → `topic_model.transform()`**. "
        "Estimasi waktu proses: **5–20 detik** (tergantung panjang dokumen & jumlah chunk)."
    )

    if st.button("🚀 Jalankan ulang prediksi", type="primary"):
        t0 = time.time()
        with st.spinner("Menjalankan pipeline inferensi penuh (chunking -> embedding -> transform)..."):
            try:
                live = predict_document(teks_bersih)
            except Exception as exc:
                st.error(f"Gagal menjalankan inferensi live: {exc}")
                st.stop()
        elapsed = time.time() - t0

        st.subheader(f"Hasil Prediksi Live ({elapsed:.1f} detik | {live['num_chunks']} chunk)")
        render_prediction_result(
            live["topic_id"],
            live["topic_label"],
            live["keywords_mmr"],
            live["membership_strength"],
            source_note="Sumber: Inferensi live (pipeline penuh)",
        )

        if live["topic_id"] == saved_topic:
            st.success(
                f"✅ **Konsisten!** Topik prediksi live (`{live['topic_id']}`) **SAMA** "
                f"dengan hasil tersimpan (`{saved_topic}`)."
            )
        else:
            st.warning(
                f"⚠️ **Berbeda:** Topik prediksi live (`{live['topic_id']}`) tidak sama dengan "
                f"hasil tersimpan (`{saved_topic}`). Perbedaan minor dapat muncul pada dokumen di perbatasan cluster."
            )

else:
    st.subheader("Tempel Teks Pertimbangan Hukum Baru")
    raw_text = st.text_area(
        "Masukkan teks mentah bagian pertimbangan hukum (akan dibersihkan dengan `clean_legal_text` & divalidasi minimal 50 kata):",
        height=240,
        placeholder="Menimbang bahwa selanjutnya majelis hakim akan mempertimbangkan apakah berdasarkan fakta-fakta hukum...",
    )

    if st.button("🔍 Bersihkan & Prediksi Topik", type="primary"):
        cleaned = clean_legal_text(raw_text)
        is_valid, n_words = validate_cleaned_text(cleaned, MIN_WORDS)

        if not is_valid:
            st.error(
                f"Teks terlalu pendek setelah dibersihkan (**{n_words} kata**). "
                f"Minimal **{MIN_WORDS} kata** sesuai aturan Data Preparation."
            )
        else:
            st.caption(f"Validasi lolos: **{n_words:,} kata** bersih siap diproses.")
            with st.expander("Pratinjau Teks Setelah Cleaning", expanded=False):
                st.write(cleaned[:2000] + ("..." if len(cleaned) > 2000 else ""))

            t0 = time.time()
            with st.spinner("Menjalankan inferensi penuh (estimasi 5–20 detik)..."):
                try:
                    res = predict_document(cleaned)
                except Exception as exc:
                    st.error(f"Gagal menjalankan inferensi: {exc}")
                    st.stop()
            elapsed = time.time() - t0

            st.subheader(f"Hasil Prediksi ({elapsed:.1f} detik | {res['num_chunks']} chunk)")
            render_prediction_result(
                res["topic_id"],
                res["topic_label"],
                res["keywords_mmr"],
                res["membership_strength"],
                source_note="Sumber: Artikel baru (clean_legal_text + pipeline penuh)",
            )
