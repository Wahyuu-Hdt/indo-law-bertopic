import re
import unicodedata
from typing import Tuple

# 1. Karakter kontrol dan Unicode tersembunyi
RE_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b-\u200f\ufeff]")

# 2. URL & Email
RE_URL = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
RE_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", re.IGNORECASE)

# 3. Boilerplate / Disclaimer Kepaniteraan Mahkamah Agung RI & nomor halaman
RE_BOILERPLATE = [
    re.compile(
        r"disclaimer\s*:?\s*kepaniteraan\s+mahkamah\s+agung\s+republik\s+indonesia.*?(?:mahkamahagung\.go\.id|salinan\s+resmi[^.]*\.?|$)",
        re.IGNORECASE,
    ),
    re.compile(
        r"kepaniteraan\s+mahkamah\s+agung\s+republik\s+indonesia\s+berusaha\s+untuk\s+selalu.*?(?:mahkamahagung\.go\.id|$)",
        re.IGNORECASE,
    ),
    re.compile(r"direktori\s+putusan\s+mahkamah\s+agung\s+republik\s+indonesia", re.IGNORECASE),
    re.compile(r"putusan\.mahkamahagung\.go\.id|mahkamahagung\.go\.id", re.IGNORECASE),
    re.compile(r"\bdisclaimer\b", re.IGNORECASE),
    re.compile(r"\bhalaman\s+\d+\s+dari\s+\d+\s*(?:halaman|hal\.?)?\b", re.IGNORECASE),
    re.compile(r"\bhal\.?\s*\d+\s+dari\s+\d+\b", re.IGNORECASE),
    re.compile(r"\b(?:halaman|hal\.)\s*\d+\b", re.IGNORECASE),
]

RE_PAGE_NUM = re.compile(r"(?:^|\s)[-–—]\s*\d{1,4}\s*[-–—](?:\s|$)")

# 4. Penyeragaman tanda baca dan spasi
RE_UNDERSCORE = re.compile(r"[_=]{2,}")
RE_DOT = re.compile(r"\.{2,}")
RE_COMMA = re.compile(r",{2,}")
RE_DASH = re.compile(r"[-–—]{2,}")
RE_SPACE = re.compile(r"\s+")

CLEANING_PATTERNS = [
    RE_CONTROL,
    RE_URL,
    RE_EMAIL,
    *RE_BOILERPLATE,
    RE_PAGE_NUM,
    RE_UNDERSCORE,
    RE_DOT,
    RE_COMMA,
    RE_DASH,
    RE_SPACE,
]

MIN_WORDS = 50


def clean_legal_text(text: str) -> str:
    """Membersihkan teks mentah pertimbangan hukum sesuai tahap Data Preparation."""
    if not isinstance(text, str) or not text.strip():
        return ""
    text = unicodedata.normalize("NFKC", text)
    for pattern in CLEANING_PATTERNS:
        text = pattern.sub(" ", text)
    return text.strip()


def validate_cleaned_text(cleaned_text: str, min_words: int = MIN_WORDS) -> Tuple[bool, int]:
    """Memvalidasi jumlah kata teks bersih minimal 50 kata."""
    word_count = len(cleaned_text.split()) if cleaned_text else 0
    return word_count >= min_words, word_count
