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
    render_panel_header,
    render_keyword_chips,
)

st.set_page_config(page_title="Prediksi Dokumen Baru", layout="wide")
inject_custom_css()
render_sidebar_brand()

render_hero(
    badge="Inferensi Model · Hold-Out 10% & Teks Baru",
    title="Prediksi Topik Dokumen Putusan",
    subtitle="Uji konsistensi model pada 1.071 dokumen hold-out 10% secara instan maupun live, atau masukkan teks pertimbangan hukum baru.",
    status="Inferensi Lokal Aktif",
)


def render_prediction_result(
    topic_id: int,
    label: str,
    keywords: list,
    strength: float,
    source_note: str,
):
    pct = max(0.0, min(100.0, float(strength) * 100.0))

    if topic_id == -1:
        bg, bd, title_fg, val_fg, fill = "#FFF1F2", "#FECDD3", "#BE123C", "#881337", "#E11D48"
        banner_kicker = "Outlier (-1) · Tidak Masuk Klaster Topik"
        banner_text = "Dokumen berada di luar wilayah kepadatan klaster HDBSCAN."
    elif strength < 0.35:
        bg, bd, title_fg, val_fg, fill = "#FFFBEB", "#FDE68A", "#B45309", "#78350F", "#D97706"
        banner_kicker = f"Prediksi Borderline · Topik {topic_id} (Kekuatan Rendah)"
        banner_text = label
    else:
        bg, bd, title_fg, val_fg, fill = "#ECFDF5", "#A7F3D0", "#047857", "#064E3B", "#059669"
        banner_kicker = f"Prediksi Topik Terklasifikasi · Topik {topic_id}"
        banner_text = label

    st.markdown(
        f"""
        <div class="pred-banner" style="background:{bg}; border-color:{bd};">
            <div class="pred-banner-title" style="color:{title_fg};">{banner_kicker}</div>
            <div class="pred-banner-value" style="color:{val_fg};">{banner_text}</div>
            <div class="meter-track">
                <div class="meter-fill" style="width:{pct:.1f}%; background:{fill};"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        render_kpi_card(
            "ID Topik",
            str(topic_id),
            source_note,
            accent="rose" if topic_id == -1 else "blue",
            icon="target",
        )
    with c2:
        render_kpi_card(
            "Membership Strength",
            f"{strength:.4f}",
            "Skor keanggotaan klaster HDBSCAN (0.0 – 1.0)",
            accent="amber" if strength < 0.35 else "emerald",
            icon="gauge",
        )

    st.caption(
        "Catatan: membership_strength adalah skor kekuatan keanggotaan cluster HDBSCAN, "
        "bukan probabilitas terkalibrasi dan tidak merepresentasikan persentase akurasi."
    )

    if keywords:
        st.markdown("**Kata Kunci MMR Topik (Top 10):**")
        render_keyword_chips(keywords)


mode = st.radio(
    "Pilih Mode Prediksi:",
    ["Pilih dari data demo 10%", "Tempel artikel baru"],
    horizontal=True,
)

st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

if mode == "Pilih dari data demo 10%":
    df_demo_meta = load_demo_texts()
    df_demo_pred = load_demo_assignments()

    df_merged = df_demo_meta.merge(
        df_demo_pred[["doc_id", "topic_final", "topic_label", "membership_strength"]],
        on="doc_id",
        how="inner",
    )

    with st.container(border=True):
        render_panel_header(
            "Pilih Sampel Hold-Out 10%",
            tag="1.071 Dokumen",
            desc="Pilih doc_id untuk memeriksa prediksi tersimpan dan membandingkannya dengan inferensi live.",
        )
        selected_id = st.selectbox(
            "Pilih doc_id dari data hold-out 10%:",
            df_merged["doc_id"].tolist(),
        )
        row = df_merged[df_merged["doc_id"] == selected_id].iloc[0]

        teks_bersih = load_demo_single_text(str(selected_id))
        saved_topic = int(row["topic_final"])
        saved_label = str(row["topic_label"])
        saved_strength = float(row["membership_strength"])
        saved_kw = get_mmr_keywords_for_topic(saved_topic)

        with st.expander("Lihat Metadata & Isi teks_bersih (tanpa cleaning ulang)", expanded=False):
            st.caption(
                f"Provinsi: {row.get('provinsi', '-')} | "
                f"Lembaga Peradilan: {row.get('lembaga_peradilan', '-')} | "
                f"Sub-Klasifikasi: {row.get('sub_klasifikasi', '-')} | "
                f"Lama Hukuman: {row.get('lama_hukuman', '-')} hari"
            )
            st.write(teks_bersih[:2500] + ("..." if len(teks_bersih) > 2500 else ""))

    st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_panel_header(
            "1. Hasil Tersimpan (Instan)",
            tag="Hold-Out Reference",
            desc="Hasil prediksi yang dibekukan pada tahap evaluasi tanpa melatih ulang model.",
        )
        render_prediction_result(
            saved_topic,
            saved_label,
            saved_kw,
            saved_strength,
            source_note="Sumber: topic_assignment_streamlit_10.parquet",
        )

    st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_panel_header(
            "2. Uji Pipeline Inferensi Penuh (Live)",
            tag="Real-Time Transform",
            desc="Chunking 512 token (overlap 32) -> prefix 'passage: ' -> multilingual-e5-base -> mean pooling + L2 -> BERTopic.transform().",
        )
        if st.button("Jalankan Ulang Prediksi", type="primary"):
            t0 = time.time()
            with st.spinner("Menjalankan pipeline inferensi penuh (chunking -> embedding -> transform)..."):
                try:
                    live = predict_document(teks_bersih)
                except Exception as exc:
                    st.error(f"Gagal menjalankan inferensi live: {exc}")
                    st.stop()
            elapsed = time.time() - t0

            st.markdown(f"**Hasil Prediksi Live ({elapsed:.1f} detik · {live['num_chunks']} chunk)**")
            render_prediction_result(
                live["topic_id"],
                live["topic_label"],
                live["keywords_mmr"],
                live["membership_strength"],
                source_note="Sumber: Inferensi live (pipeline penuh)",
            )

            if live["topic_id"] == saved_topic:
                st.success(
                    f"Konsisten: Topik prediksi live ({live['topic_id']}) sama "
                    f"dengan hasil tersimpan ({saved_topic})."
                )
            else:
                st.warning(
                    f"Berbeda: Topik prediksi live ({live['topic_id']}) tidak sama dengan "
                    f"hasil tersimpan ({saved_topic}). Perbedaan minor dapat muncul pada dokumen di perbatasan cluster."
                )

else:
    with st.container(border=True):
        render_panel_header(
            "Input Teks Pertimbangan Hukum Baru",
            tag="Min. 50 Kata",
            desc="Teks akan dibersihkan otomatis dengan clean_legal_text sebelum diekstrak vektornya.",
        )
        raw_text = st.text_area(
            "Masukkan teks mentah bagian pertimbangan hukum:",
            height=230,
            placeholder="Menimbang bahwa selanjutnya majelis hakim akan mempertimbangkan apakah berdasarkan fakta-fakta hukum...",
        )

        if st.button("Bersihkan & Prediksi Topik", type="primary"):
            cleaned = clean_legal_text(raw_text)
            is_valid, n_words = validate_cleaned_text(cleaned, MIN_WORDS)

            if not is_valid:
                st.error(
                    f"Teks terlalu pendek setelah dibersihkan ({n_words} kata). "
                    f"Minimal {MIN_WORDS} kata sesuai aturan Data Preparation."
                )
            else:
                st.caption(f"Validasi lolos: {n_words:,} kata bersih siap diproses.")
                with st.expander("Pratinjau Teks Setelah Cleaning", expanded=False):
                    st.write(cleaned[:2000] + ("..." if len(cleaned) > 2000 else ""))

                t0 = time.time()
                with st.spinner("Menjalankan inferensi penuh..."):
                    try:
                        res = predict_document(cleaned)
                    except Exception as exc:
                        st.error(f"Gagal menjalankan inferensi: {exc}")
                        st.stop()
                elapsed = time.time() - t0

                st.markdown(f"**Hasil Prediksi ({elapsed:.1f} detik · {res['num_chunks']} chunk)**")
                render_prediction_result(
                    res["topic_id"],
                    res["topic_label"],
                    res["keywords_mmr"],
                    res["membership_strength"],
                    source_note="Sumber: Artikel baru (clean_legal_text + pipeline penuh)",
                )
                if res["topic_id"] != -1 and res["membership_strength"] < 0.35:
                    st.info(
                        "Catatan Domain: Skor keanggotaan di bawah 0.35 menunjukkan teks ini berada di pinggiran klaster "
                        "atau kemungkinan berasal dari luar domain putusan pidana."
                    )
