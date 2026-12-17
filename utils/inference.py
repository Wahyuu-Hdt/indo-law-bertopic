import time
import numpy as np
import requests

from utils.loader import (
    MODEL_NAME,
    MAX_SEQ_LENGTH,
    CHUNK_OVERLAP,
    get_hf_token,
    load_tokenizer,
    load_bertopic_model,
    load_json,
    load_mmr_detail,
    load_topic_info,
)

HF_FEATURE_EXTRACTION_URL = (
    f"https://router.huggingface.co/hf-inference/models/{indolaw-bertopic-artifacts}/pipeline/feature-extraction"
)


def split_document_into_chunks(
    text: str,
    max_seq_length: int = MAX_SEQ_LENGTH,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """Memecah teks panjang menjadi chunk token (maks 512 token, overlap 32)."""
    tokenizer = load_tokenizer()
    # Cadangkan slot untuk prefix "passage: " dan special tokens
    effective_max = max_seq_length - 16
    token_ids = tokenizer.encode(str(text), add_special_tokens=False)

    if len(token_ids) <= effective_max:
        return [str(text).strip()]

    step = max(1, effective_max - overlap)
    chunks = []
    for start in range(0, len(token_ids), step):
        end = start + effective_max
        chunk_ids = token_ids[start:end]
        chunk_text = tokenizer.decode(chunk_ids, skip_special_tokens=True).strip()
        if chunk_text:
            chunks.append(chunk_text)
        if end >= len(token_ids):
            break

    return chunks if chunks else [str(text).strip()]


def _extract_chunk_embeddings(prefixed_chunks: list[str]) -> np.ndarray:
    """Memanggil HF Router pipeline/feature-extraction langsung via HTTP."""
    token = get_hf_token()
    if not token:
        raise RuntimeError(
            "HF_TOKEN belum diatur di Streamlit Secrets (Settings -> Secrets)."
        )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    all_vectors = []
    batch_size = 8

    for i in range(0, len(prefixed_chunks), batch_size):
        batch = prefixed_chunks[i : i + batch_size]
        payload = {
            "inputs": batch,
            "options": {"wait_for_model": True},
        }

        last_err = None
        data = None
        for attempt in range(3):
            resp = requests.post(
                HF_FEATURE_EXTRACTION_URL,
                headers=headers,
                json=payload,
                timeout=90,
            )
            if resp.status_code == 200:
                data = resp.json()
                break
            if resp.status_code in (503, 504, 429) and attempt < 2:
                time.sleep(3)
                last_err = f"HTTP {resp.status_code}: {resp.text[:300]}"
                continue
            raise RuntimeError(f"Hugging Face API error (HTTP {resp.status_code}): {resp.text[:300]}")

        if data is None:
            raise RuntimeError(last_err or "Gagal mendapatkan respons dari Hugging Face API.")

        # Normalisasi dimensi output: (batch, hidden) atau (batch, seq_len, hidden)
        for item in data:
            arr = np.asarray(item, dtype=np.float32)
            if arr.ndim == 2:
                arr = arr.mean(axis=0)
            elif arr.ndim > 2:
                arr = arr.reshape(-1, arr.shape[-1]).mean(axis=0)
            all_vectors.append(arr)

    return np.vstack(all_vectors).astype(np.float32)


def encode_document(text: str) -> tuple[np.ndarray, int]:
    """Chunking -> prefix 'passage: ' -> HF API -> mean pooling -> L2-normalize."""
    chunks = split_document_into_chunks(text)
    prefixed = [f"passage: {c}" for c in chunks]

    chunk_embs = _extract_chunk_embeddings(prefixed)
    doc_emb = chunk_embs.mean(axis=0)

    norm = np.linalg.norm(doc_emb)
    if norm > 0:
        doc_emb = doc_emb / norm

    return doc_emb.reshape(1, -1).astype(np.float32), len(chunks)


def get_mmr_keywords_for_topic(topic_id: int) -> list[str]:
    """Mengambil 10 kata kunci MMR untuk ID topik tertentu."""
    if int(topic_id) == -1:
        return []

    df_mmr = load_mmr_detail()
    if not df_mmr.empty and {"tahap", "topic", "peringkat", "kata"}.issubset(df_mmr.columns):
        sub = (
            df_mmr[(df_mmr["topic"] == int(topic_id)) & (df_mmr["tahap"] == "sesudah")]
            .sort_values("peringkat")
        )
        if not sub.empty:
            return sub["kata"].astype(str).tolist()

    df_info = load_topic_info()
    row = df_info[df_info["Topic"] == int(topic_id)]
    if not row.empty and "Kata_Representatif_MMR" in row.columns:
        raw = str(row.iloc[0]["Kata_Representatif_MMR"])
        return [w.strip() for w in raw.split(",") if w.strip()]

    return []


def predict_document(text: str) -> dict:
    """Pipeline inferensi penuh: encode dokumen -> topic_model.transform()."""
    doc_emb, num_chunks = encode_document(text)
    topic_model = load_bertopic_model()

    topics, probs = topic_model.transform([str(text)], embeddings=doc_emb)
    topic_id = int(topics[0])

    if probs is None:
        strength = 0.0
    else:
        p0 = probs[0]
        strength = float(np.max(p0)) if np.ndim(p0) > 0 else float(p0)

    labels_map = load_json("topic_labels.json")
    if topic_id == -1:
        topic_label = "Outlier (tidak masuk topik)"
    else:
        topic_label = labels_map.get(str(topic_id), f"Topik {topic_id}")

    return {
        "topic_id": topic_id,
        "topic_label": topic_label,
        "keywords_mmr": get_mmr_keywords_for_topic(topic_id),
        "membership_strength": strength,
        "num_chunks": num_chunks,
    }
