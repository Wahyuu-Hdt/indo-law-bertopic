---
title: BERTopic Putusan Pidana MA RI
emoji: ⚖️
colorFrom: blue
colorTo: yellow
sdk: streamlit
python_version: 3.13.18
app_file: app/app.py
pinned: false
---
# Topic Modeling BERTopic — Putusan Pidana Mahkamah Agung RI (Indo-Law)

Aplikasi web interaktif berbasis **Streamlit** untuk eksplorasi topik, pemetaan distribusi metadata, audit evaluasi kualitas topik, serta prediksi topik dokumen baru pada kolom `pertimbangan_hukum` putusan pidana Mahkamah Agung RI (dataset Indo-Law).

## Arsitektur Pipeline
- **Embedding:** `intfloat/multilingual-e5-base` (prefix `"passage: "`, `max_seq_length=512`, `chunk_overlap=32`, mean pooling antar-chunk, normalisasi L2 768 dimensi)
- **Reduksi Dimensi:** UMAP (`n_neighbors=15`, `n_components=5`, `min_dist=0.0`, `metric="cosine"`, `random_state=42`)
- **Clustering:** HDBSCAN (`min_cluster_size=30`, `min_samples=10`, `metric="euclidean"`, `cluster_selection_method="eom"`, `prediction_data=True`)
- **Representasi Topik:** `CountVectorizer` n-gram (1,2) + stopword NLTK Indonesia & stopword hukum + c-TF-IDF (`reduce_frequent_words=True`) + MMR (`diversity=0.3`, `top_n_words=10`)

## Menjalankan di Lokal
1. Instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml` dan isi `HF_TOKEN`.
3. Jalankan aplikasi:
   ```bash
   streamlit run app/app.py
   ```
