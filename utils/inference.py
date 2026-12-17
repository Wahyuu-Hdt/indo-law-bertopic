import numpy as np

from utils.loader import (
    MAX_SEQ_LENGTH,
    CHUNK_OVERLAP,
    load_tokenizer,
    load_embedding_model,
    load_bertopic_model,
    load_json,
    load_mmr_detail,
    load_topic_info,
)


def split_document_into_chunks(
    text: str,
    max_seq_length: int = MAX_SEQ_LENGTH,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """Memecah teks panjang menjadi chunk token (maks 512 token, overlap 32)."""
    tokenizer = load_tokenizer()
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


def encode_document(text: str) -> tuple[np.ndarray, int]:
    """Chunking -> prefix 'passage: ' -> SentenceTransformer lokal -> mean pooling -> L2-norm."""
    chunks = split_document_into_chunks(text)
    prefixed = [f"passage: {c}" for c in chunks]

    model = load_embedding_model()
    chunk_embs = model.encode(
        prefixed,
        batch_size=8,
        normalize_embeddings=False,
        show_progress_bar=False,
    )
    chunk_embs = np.asarray(chunk_embs, dtype=np.float32)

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
    """Pipeline inferensi penuh: encode lokal -> topic_model.transform()."""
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
