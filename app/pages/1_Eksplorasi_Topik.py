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
    load_mmr_detail,
    load_json,
)

st.set_page_config(page_title="Eksplorasi Topik", page_icon="📚", layout="wide")
from utils.style import inject_custom_css, render_sidebar_brand

inject_custom_css()
render_sidebar_brand()
st.title("📚 Eksplorasi Topik Hasil Pemodelan BERTopic")

df_info = load_topic_info()
df_mod = load_modeling_assignments()
df_mmr = load_mmr_detail()
labels_map = load_json("topic_labels.json")

df_view = df_info.copy()
if "Label_Final" not in df_view.columns:
    df_view["Label_Final"] = df_view["Topic"].apply(
        lambda t: "Outlier (tidak masuk topik)" if int(t) == -1 else labels_map.get(str(int(t)), f"Topik {int(t)}")
    )

# Visualisasi 1: Horizontal Bar Chart Top-15 Topik Non-Outlier
st.subheader("1. Proporsi & Jumlah Dokumen per Topik (Top 15 Non-Outlier)")
df_non_outlier = df_view[df_view["Topic"] != -1].sort_values("Count", ascending=False).head(15)

fig = px.bar(
    df_non_outlier.sort_values("Count", ascending=True),
    x="Count",
    y="Label_Final",
    orientation="h",
    text="Count",
    color="Count",
    color_continuous_scale="Blues",
    labels={"Count": "Jumlah Dokumen (Data Latih 90%)", "Label_Final": ""},
)
fig.update_traces(textposition="outside")
fig.update_layout(height=500, showlegend=False, coloraxis_showscale=False, margin=dict(r=40))
st.plotly_chart(fig, use_container_width=True)
st.caption(
    "**Alasan pemilihan visual:** *Horizontal bar chart* dipilih karena label topik hukum berbentuk frasa panjang; "
    "orientasi horizontal membuat label terbaca utuh tanpa miring/terpotong serta memudahkan perbandingan besaran antar-cluster."
)

st.divider()

# Tabel Seluruh Topik
st.subheader("2. Tabel Ringkasan Seluruh Topik & Outlier")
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
    use_container_width=True,
    hide_index=True,
)

st.divider()

# Inspeksi Detail Topik Terpilih
st.subheader("3. 🔍 Inspeksi Kata Kunci MMR & Contoh Dokumen")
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

c1, c2 = st.columns([1.05, 1.45])

with c1:
    st.markdown("**Kata Kunci Representatif (MMR vs c-TF-IDF Awal)**")
    if selected_topic == -1:
        st.warning(
            "Topik **-1** adalah kumpulan dokumen *outlier* (noise HDBSCAN) yang tidak cukup dekat "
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
        st.dataframe(sub_mmr, use_container_width=True, hide_index=True)
    else:
        row_info = df_view[df_view["Topic"] == selected_topic].iloc[0]
        st.write(row_info.get("Kata_Representatif_MMR", "Tidak tersedia"))

with c2:
    st.markdown("**Contoh Dokumen pada Topik Terpilih (Data Modeling 90%)**")
    sub_docs = df_mod[df_mod["topic_final"] == selected_topic].copy()
    if "membership_strength" in sub_docs.columns and selected_topic != -1:
        sub_docs = sub_docs.sort_values("membership_strength", ascending=False)

    st.caption(f"Menampilkan 5 contoh teratas dari total **{len(sub_docs):,}** dokumen.")
    for _, row in sub_docs.head(5).iterrows():
        doc_id = row.get("doc_id", "-")
        sub_klas = row.get("sub_klasifikasi", "-")
        prov = row.get("provinsi", "-")
        lembaga = row.get("lembaga_peradilan", "-")
        hukuman = row.get("lama_hukuman", "-")
        strength = row.get("membership_strength", None)

        header = f"Doc ID: `{doc_id}` | {sub_klas} | {prov.upper()}"
        if strength is not None and selected_topic != -1:
            header += f" | Strength: {float(strength):.3f}"

        with st.expander(header):
            st.caption(
                f"**Lembaga Peradilan:** `{lembaga}` | **Sub-Klasifikasi:** `{sub_klas}` | "
                f"**Lama Hukuman:** `{hukuman}` hari"
            )
            teks = str(row.get("teks_bersih", row.get("pertimbangan_hukum", "")))
            st.write(teks[:1500] + ("..." if len(teks) > 1500 else ""))
