import sys
from pathlib import Path
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.loader import (
    load_topic_info,
    load_modeling_assignments,
    load_modeling_texts_by_ids,
    load_mmr_detail,
    load_json,
)
from utils.style import (
    inject_custom_css,
    render_sidebar_brand,
    render_hero,
    render_kpi_card,
    render_panel_header,
    render_keyword_chips,
    style_plotly,
)

st.set_page_config(page_title="Eksplorasi Topik", layout="wide")
inject_custom_css()
render_sidebar_brand()

df_info = load_topic_info()
df_mod = load_modeling_assignments()
df_mmr = load_mmr_detail()
labels_map = load_json("topic_labels.json")

df_view = df_info.copy()
if "Label_Final" not in df_view.columns:
    df_view["Label_Final"] = df_view["Topic"].apply(
        lambda t: "Outlier (tidak masuk topik)" if int(t) == -1 else labels_map.get(str(int(t)), f"Topik {int(t)}")
    )

df_valid_topics = df_view[df_view["Topic"] != -1]
top_row = df_valid_topics.sort_values("Count", ascending=False).iloc[0]
avg_docs = int(df_valid_topics["Count"].mean())

render_hero(
    badge="Eksplorasi Klaster · BERTopic",
    title="Eksplorasi Topik Hasil Pemodelan",
    subtitle="Bandingkan besaran klaster perkara, telusuri perbandingan kata kunci sebelum vs sesudah MMR, dan baca cuplikan dokumen representatif tiap topik.",
    status=f"{len(df_valid_topics)} Klaster Non-Outlier",
)

# Baris KPI Ringkas
k1, k2, k3 = st.columns(3)
with k1:
    render_kpi_card(
        "Klaster Terbentuk",
        f"{len(df_valid_topics)} Topik",
        "Rentang ID: Topik 0 s.d. Topik 30",
        accent="blue",
        icon="layers",
    )
with k2:
    render_kpi_card(
        "Topik Terbesar (Topik 0)",
        f"{int(top_row['Count']):,} dok",
        str(top_row["Label_Final"])[:45],
        accent="teal",
        icon="chart",
    )
with k3:
    render_kpi_card(
        "Rata-rata Ukuran Klaster",
        f"{avg_docs:,} dok",
        f"Minimum klaster HDBSCAN: {int(df_valid_topics['Count'].min())} dok",
        accent="violet",
        icon="target",
    )

st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

# 1. Bar Chart Top 15 di dalam Dashboard Card
with st.container(border=True):
    render_panel_header(
        "1. Proporsi & Jumlah Dokumen per Topik (Top 15 Non-Outlier)",
        tag="Horizontal Bar",
        desc="Label topik hukum ditampilkan horizontal agar terbaca utuh tanpa terpotong.",
    )
    df_non_outlier = df_valid_topics.sort_values("Count", ascending=False).head(15)

    fig = px.bar(
        df_non_outlier.sort_values("Count", ascending=True),
        x="Count",
        y="Label_Final",
        orientation="h",
        text="Count",
        color="Count",
        color_continuous_scale=["#93C5FD", "#2563EB", "#0D9488"],
        labels={"Count": "Jumlah Dokumen (Data Latih 90%)", "Label_Final": ""},
    )
    fig.update_traces(texttemplate="%{text:,}", textposition="outside", marker_line_width=0)
    fig.update_layout(showlegend=False, coloraxis_showscale=False)
    fig = style_plotly(fig, height=490)
    st.plotly_chart(fig, width="stretch")

st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

# 2. Tabel Ringkasan Seluruh Topik
with st.container(border=True):
    render_panel_header(
        "2. Tabel Ringkasan Seluruh Topik & Outlier",
        tag=f"{len(df_view)} Baris",
        desc="Daftar lengkap ID topik, label interpretatif, volume dokumen, serta 10 kata kunci MMR.",
    )
    cols_show = [
        c
        for c in ["Topic", "Label_Final", "Count", "Kata_Representatif_MMR", "Name"]
        if c in df_view.columns
    ]
    st.dataframe(
        df_view[cols_show].rename(
            columns={
                "Topic": "ID Topik",
                "Label_Final": "Label Topik",
                "Count": "Jumlah Dokumen",
                "Kata_Representatif_MMR": "Kata Kunci MMR (Top 10)",
                "Name": "Nama Otomatis BERTopic",
            }
        ),
        width="stretch",
        hide_index=True,
    )

st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

# 3. Inspeksi Mendalam
with st.container(border=True):
    render_panel_header(
        "3. Inspeksi Kata Kunci MMR & Contoh Dokumen",
        tag="Drill-Down",
        desc="Pilih satu topik untuk membandingkan bobot c-TF-IDF sebelum/sesudah MMR dan membaca sampel putusan.",
    )
    topic_options = df_view["Topic"].astype(int).tolist()
    selected_topic = st.selectbox(
        "Pilih Topik:",
        options=topic_options,
        format_func=lambda t: (
            "Topik -1 — Outlier (tidak masuk topik)"
            if t == -1
            else labels_map.get(str(t), f"Topik {t}")
        ),
    )

    c1, c2 = st.columns([1.05, 1.45], gap="large")

    with c1:
        st.markdown("**Kata Kunci Representatif (MMR vs c-TF-IDF Awal)**")
        if selected_topic == -1:
            st.warning(
                "Topik -1 adalah kumpulan dokumen outlier (noise HDBSCAN) yang tidak cukup dekat "
                "dengan kepadatan cluster topik mana pun sehingga tidak memiliki representasi topik tersendiri."
            )
        elif not df_mmr.empty and {"tahap", "topic", "peringkat", "kata", "bobot_ctfidf"}.issubset(df_mmr.columns):
            tahap_pilihan = st.radio(
                "Tahap Representasi:",
                ["Sesudah MMR (Akhir)", "Sebelum MMR (c-TF-IDF Awal)"],
                horizontal=True,
            )
            tahap_key = "sesudah" if "Sesudah" in tahap_pilihan else "sebelum"
            sub_mmr = (
                df_mmr[(df_mmr["topic"] == selected_topic) & (df_mmr["tahap"] == tahap_key)]
                .sort_values("peringkat")[["peringkat", "kata", "bobot_ctfidf"]]
                .rename(
                    columns={
                        "peringkat": "Peringkat",
                        "kata": "Kata / Frasa",
                        "bobot_ctfidf": "Bobot c-TF-IDF",
                    }
                )
            )
            render_keyword_chips(sub_mmr["Kata / Frasa"].tolist())
            st.dataframe(sub_mmr, width="stretch", hide_index=True)
        else:
            row_info = df_view[df_view["Topic"] == selected_topic].iloc[0]
            st.write(row_info.get("Kata_Representatif_MMR", "Tidak tersedia"))

    with c2:
        st.markdown("**Contoh Dokumen pada Topik Terpilih (Data Modeling 90%)**")
        sub_docs = df_mod[df_mod["topic_final"] == selected_topic]
        if "membership_strength" in sub_docs.columns and selected_topic != -1:
            sub_docs = sub_docs.sort_values("membership_strength", ascending=False)

        top5 = sub_docs.head(5)
        top5_ids = tuple(top5["doc_id"].astype(str).tolist())
        texts_map = load_modeling_texts_by_ids(top5_ids, max_chars=1500)

        st.caption(f"Menampilkan 5 contoh teratas dari total {len(sub_docs):,} dokumen.")
        for _, row in top5.iterrows():
            doc_id = str(row.get("doc_id", "-"))
            sub_klas = row.get("sub_klasifikasi", "-")
            prov = str(row.get("provinsi", "-"))
            lembaga = row.get("lembaga_peradilan", "-")
            hukuman = row.get("lama_hukuman", "-")
            strength = row.get("membership_strength", None)

            header = f"Doc ID: {doc_id} · {sub_klas} · {prov.upper()}"
            if strength is not None and selected_topic != -1:
                header += f" · Strength: {float(strength):.3f}"

            with st.expander(header):
                st.caption(
                    f"Lembaga Peradilan: {lembaga} | Sub-Klasifikasi: {sub_klas} | "
                    f"Lama Hukuman: {hukuman} hari"
                )
                st.write(texts_map.get(doc_id, "(Cuplikan teks tidak tersedia)"))
