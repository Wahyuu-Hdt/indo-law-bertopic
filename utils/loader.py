import os
import json
from pathlib import Path
import pandas as pd
import streamlit as st
from bertopic import BERTopic
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer

ROOT_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
EVAL_DIR = ARTIFACTS_DIR / "artifacts_evaluasi"
DATA_DIR = ROOT_DIR / "data"

MODEL_NAME = "intfloat/multilingual-e5-base"
MAX_SEQ_LENGTH = 512
CHUNK_OVERLAP = 32

# Repo Hugging Face tempat menyimpan bertopic_model.pkl (148,5 MB)
HF_REPO_ID = "wahyuuh/indolaw-bertopic-artifacts"
HF_REPO_TYPE = "dataset"


def get_hf_token() -> str:
    """Mengambil HF_TOKEN dari Streamlit Secrets atau environment variable."""
    try:
        if "HF_TOKEN" in st.secrets:
            return str(st.secrets["HF_TOKEN"]).strip()
    except Exception:
        pass
    return os.getenv("HF_TOKEN", "").strip()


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
    pq = ARTIFACTS_DIR / "topic_assignment_modeling_90.parquet"
    if pq.exists():
        return pd.read_parquet(pq)
    csv_path = ARTIFACTS_DIR / "topic_assignment_modeling_90.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)
    # Fallback unduh dari Hugging Face Hub jika file >95 MB dipindah ke HF
    downloaded = hf_hub_download(
        repo_id=HF_REPO_ID,
        filename="topic_assignment_modeling_90.parquet",
        repo_type=HF_REPO_TYPE,
        token=get_hf_token() or None,
    )
    return pd.read_parquet(downloaded)


@st.cache_data(show_spinner=False)
def load_demo_assignments() -> pd.DataFrame:
    pq = ARTIFACTS_DIR / "topic_assignment_streamlit_10.parquet"
    if pq.exists():
        return pd.read_parquet(pq)
    return pd.read_csv(ARTIFACTS_DIR / "topic_assignment_streamlit_10.csv")


@st.cache_data(show_spinner=False)
def load_demo_texts() -> pd.DataFrame:
    return pd.read_parquet(DATA_DIR / "data_streamlit_10.parquet")


@st.cache_resource(show_spinner=False)
def load_tokenizer():
    """Memuat tokenizer multilingual-e5-base (~17 MB, hemat RAM)."""
    token = get_hf_token() or None
    return AutoTokenizer.from_pretrained(MODEL_NAME, token=token)


@st.cache_resource(show_spinner=False)
def load_bertopic_model() -> BERTopic:
    """
    Lazy-load bertopic_model.pkl. Jika tidak ada di lokal (misal di Streamlit Cloud),
    otomatis diunduh dari Hugging Face Hub.
    """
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
