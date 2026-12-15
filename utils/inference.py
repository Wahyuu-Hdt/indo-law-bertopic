import numpy as np
from typing import Dict, List, Tuple
from huggingface_hub import InferenceClient
from utils.loader import (
    MODEL_NAME,
    MAX_SEQ_LENGTH,
    CHUNK_OVERLAP,
    get_hf_token,
    load_tokenizer,
    load_bertopic_model,
    load_json,
    load_mmr_detail,
)


def split_document_into_chunks(
    text: str,
    tokenizer,
    max_length: int = MAX_SEQ_LENGTH,
    overlap: int = CHUNK_OVERLAP,
) -> List[str]:
    """Membagi dokumen panjang menjadi potongan token ber-overlap dengan prefix 'passage: '."""
    prefix = "passage: "
    prefix_tokens = len(tokenizer.encode(prefix, add_special_tokens=False))
    token_limit = max_length - prefix_tokens - 2
    token_ids = tokenizer.encode(str(text), add_special_tokens=False)

    if len(token_ids) <= token_limit:
        return [prefix + str(text)]

    step = max(1, token_limit - overlap)
    chunks = []
    for start in range(0, len(token_ids), step):
        part_ids = token_ids[start : start + token_limit]
        part = tokenizer.decode(part_ids, skip_special_tokens=True).strip()
        if part:
            chunks.append(prefix + part)
        if start + token_limit >= len(token_ids):
            break
    return chunks if chunks else ["passage: "]


def normalize_l2(matrix: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """Normalisasi L2 pada vektor embedding dokumen."""
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return (matrix / np.maximum(norms, eps)).astype(np.float32)


def encode_single_document_api(clean_text: str) -> Tuple[np.ndarray, int]:
    """
    Menghitung embedding dokumen (1, 768) melalui Hugging Face Inference API
    agar aplikasi hemat RAM saat deploy di Streamlit Community Cloud.
    """
    token = get_hf_token()
    if not token:
        raise ValueError(
            "HF_TOKEN belum diatur. Tambahkan HF_TOKEN di .streamlit/secrets.toml (lokal) "
            "atau Settings -> Secrets (Streamlit Community Cloud)."
        )

    tokenizer = load_tokenizer()
    chunks = split_document_into_chunks(clean_text, tokenizer)

    client = InferenceClient(token=token)
    chunk_vectors = []
    for chunk in chunks:
        raw_out = client.feature_extraction(chunk, model=MODEL_NAME)
        vec = np.asarray(raw_out, dtype=np.float32)
        if vec.ndim == 3:
            vec = vec[0].mean(axis=0)
        elif vec.ndim == 2:
            vec = vec.mean(axis=0)
        chunk_vectors.append(vec)

    doc_vector = np.vstack(chunk_vectors).mean(axis=0, keepdims=True)
    doc_vector = normalize_l2(doc_vector)
    return doc_vector, len(chunks)


def get_mmr_keywords_for_topic(topic_id: int) -> List[str]:
    """Mengambil 10 kata kunci MMR akhir untuk suatu topik."""
    if topic_id == -1:
        return []
    df_mmr = load_mmr_detail()
    if not df_mmr.empty and {"tahap", "topic", "kata"}.issubset(df_mmr.columns):
        sub = df_mmr[(df_mmr["tahap"] == "sesudah") & (df_mmr["topic"] == topic_id)].sort_values("peringkat")
        if not sub.empty:
            return sub["kata"].astype(str).tolist()
    return []


def predict_document(clean_text: str) -> Dict:
    """
    Menjalankan inferensi penuh pada 1 dokumen bersih tanpa melatih ulang model (tanpa fit).
    """
    topic_model = load_bertopic_model()
    emb, num_chunks = encode_single_document_api(clean_text)

    topics, probs = topic_model.transform([clean_text], embeddings=emb)
    topic_id = int(topics[0])

    if probs is None:
        strength = 0.0
    elif np.ndim(probs) == 1:
        strength = float(probs[0])
    else:
        strength = float(np.max(probs[0]))

    labels_map = load_json("topic_labels.json")
    if topic_id == -1:
        label = "Outlier (tidak masuk topik)"
        keywords = []
    else:
        label = labels_map.get(str(topic_id), f"Topik {topic_id}")
        keywords = get_mmr_keywords_for_topic(topic_id)
        if not keywords:
            raw_kw = topic_model.get_topic(topic_id) or []
            keywords = [w for w, _ in raw_kw if w]

    return {
        "topic_id": topic_id,
        "topic_label": label,
        "keywords_mmr": keywords,
        "membership_strength": strength,
        "num_chunks": num_chunks,
    }
