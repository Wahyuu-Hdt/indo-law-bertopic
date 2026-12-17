import os
import json
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
EVAL_DIR = ARTIFACTS_DIR / "artifacts_evaluasi"
DATA_DIR = ROOT_DIR / "data"

MODEL_NAME = "intfloat/multilingual-e5-base"
MAX_SEQ_LENGTH = 512
CHUNK_OVERLAP = 32

HF_REPO_ID = "wahyuuh/indolaw-bertopic-artifacts"
HF_REPO_TYPE = "dataset"

MODELING_META_COLS = [
    "doc_id",
    "provinsi",
    "lembaga_peradilan",
    "sub_klasifikasi",
    "lama_hukuman",
    "topic_final",
    "topic_label",
    "membership_strength",
]

DEMO_META_COLS = [
    "doc_id",
    "provinsi",
    "lembaga_peradilan",
    "sub_klasifikasi",
    "lama_hukuman",
]


def get_hf_token() -> str:
    """Mengambil HF_TOKEN dari Streamlit Secrets atau environment variable."""
    try:
        if "HF_TOKEN" in st.secrets:
            return str(st.secrets["HF_TOKEN"]).strip()
    except Exception:
        pass
    return os.getenv("HF_TOKEN", "").strip()


def _get_modeling_parquet_path() -> Path:
    pq = ARTIFACTS_DIR / "topic_assignment_modeling_90.parquet"
    if pq.exists():
        return pq
    csv_path = ARTIFACTS_DIR / "topic_assignment_modeling_90.csv"
    if csv_path.exists():
        return csv_path
    from huggingface_hub import hf_hub_download

    downloaded = hf_hub_download(
        repo_id=HF_REPO_ID,
        filename="topic_assignment_modeling_90.parquet",
        repo_type=HF_REPO_TYPE,
        token=get_hf_token() or None,
    )
    return Path(downloaded)


@st.cache_data(show_spinner=False)
def load_json(filename: str) -> dict:
    path = ARTIFACTS_DIR / filename
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def load_topic_info() -> pd.DataFrame:
    return pd.read_csv(ARTIFACTS_DIR / "topic_info_final.csv")


@st.cache_data(show_spinner=False)
def load_mmr_detail() -> pd.DataFrame:
    path = ARTIFACTS_DIR / "representation_mmr_detail.csv"
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_modeling_assignments() -> pd.DataFrame:
    """
    Hanya memuat kolom metadata & hasil topik (tanpa kolom teks panjang)
    agar pemakaian RAM turun dari ~500 MB menjadi ~3 MB di Streamlit Cloud.
    """
    path = _get_modeling_parquet_path()
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        avail = set(pq.read_schema(path).names)
        cols = [c for c in MODELING_META_COLS if c in avail]
        return pd.read_parquet(path, columns=cols)
    return pd.read_csv(path, usecols=lambda c: c in MODELING_META_COLS)


@st.cache_data(show_spinner=False, max_entries=32)
def load_modeling_texts_by_ids(doc_ids: tuple, max_chars: int = 1600) -> dict:
    """Membaca teks_bersih hanya untuk beberapa doc_id secara hemat RAM."""
    if not doc_ids:
        return {}
    target = set(doc_ids)
    path = _get_modeling_parquet_path()
    result = {}
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        pf = pq.ParquetFile(path)
        avail = set(pf.schema_arrow.names)
        text_col = "teks_bersih" if "teks_bersih" in avail else "pertimbangan_hukum"
        for rg in range(pf.num_row_groups):
            tbl = pf.read_row_group(rg, columns=["doc_id", text_col])
            ids = tbl.column("doc_id").to_pylist()
            texts = tbl.column(text_col).to_pylist()
            for did, txt in zip(ids, texts):
                if did in target:
                    s = str(txt) if txt is not None else ""
                    result[did] = s[:max_chars] + ("..." if len(s) > max_chars else "")
                    if len(result) == len(target):
                        return result
    return result


@st.cache_data(show_spinner=False)
def load_demo_assignments() -> pd.DataFrame:
    pq_path = ARTIFACTS_DIR / "topic_assignment_streamlit_10.parquet"
    cols_keep = ["doc_id", "topic_final", "topic_label", "membership_strength"]
    if pq_path.exists():
        import pyarrow.parquet as pq

        avail = set(pq.read_schema(pq_path).names)
        cols = [c for c in cols_keep if c in avail]
        return pd.read_parquet(pq_path, columns=cols)
    return pd.read_csv(
        ARTIFACTS_DIR / "topic_assignment_streamlit_10.csv",
        usecols=lambda c: c in cols_keep,
    )


@st.cache_data(show_spinner=False)
def load_demo_texts() -> pd.DataFrame:
    """Memuat metadata data demo 10% (tanpa teks panjang agar hemat RAM)."""
    pq_path = DATA_DIR / "data_streamlit_10.parquet"
    import pyarrow.parquet as pq

    avail = set(pq.read_schema(pq_path).names)
    cols = [c for c in DEMO_META_COLS if c in avail]
    return pd.read_parquet(pq_path, columns=cols)


@st.cache_data(show_spinner=False, max_entries=64)
def load_demo_single_text(doc_id: str) -> str:
    """Mengambil teks_bersih penuh untuk 1 doc_id terpilih pada halaman Prediksi."""
    pq_path = DATA_DIR / "data_streamlit_10.parquet"
    import pyarrow.parquet as pq

    pf = pq.ParquetFile(pq_path)
    for rg in range(pf.num_row_groups):
        tbl = pf.read_row_group(rg, columns=["doc_id", "teks_bersih"])
        ids = tbl.column("doc_id").to_pylist()
        if doc_id in ids:
            idx = ids.index(doc_id)
            val = tbl.column("teks_bersih")[idx].as_py()
            return str(val) if val is not None else ""
    return ""


@st.cache_resource(show_spinner=False)
def load_tokenizer():
    """Lazy-import & load tokenizer multilingual-e5-base hanya saat inferensi live."""
    from transformers import AutoTokenizer

    token = get_hf_token() or None
    return AutoTokenizer.from_pretrained(MODEL_NAME, token=token)


@st.cache_resource(show_spinner=False)
def load_bertopic_model():
    """
    Lazy-import & load bertopic_model.pkl hanya saat inferensi live dijalankan.
    """
    from bertopic import BERTopic
    from huggingface_hub import hf_hub_download

    local_path = ARTIFACTS_DIR / "bertopic_model.pkl"
    if local_path.exists():
        model_path = str(local_path)
    else:
        model_path = hf_hub_download(
            repo_id=HF_REPO_ID,
            filename="bertopic_model.pkl",
            repo_type=HF_REPO_TYPE,
            token=get_hf_token() or None,
        )
    return BERTopic.load(model_path)
    @st.cache_resource(show_spinner=False)
def load_embedding_model():
    """Memuat intfloat/multilingual-e5-base secara lokal di CPU server Space."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME, device="cpu")
