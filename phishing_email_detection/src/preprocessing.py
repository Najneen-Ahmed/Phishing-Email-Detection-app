"""Text preprocessing utilities for phishing email detection."""
import re
from typing import List

URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+", re.IGNORECASE)
NON_WORD_RE = re.compile(r"[^a-zA-Z0-9\s:/._-]")


def clean_text(text: str) -> str:
    """Normalize raw email text for feature extraction."""
    if text is None:
        return ""
    text = text.lower().strip()
    text = URL_RE.sub(" urltoken ", text)
    text = EMAIL_RE.sub(" emailtoken ", text)
    text = NON_WORD_RE.sub(" ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokenize(text: str) -> List[str]:
    """Return normalized tokens."""
    cleaned = clean_text(text)
    return [tok for tok in cleaned.split() if tok]


def extract_urls(text: str) -> List[str]:
    """Extract URL-like strings from raw text."""
    if not text:
        return []
    return URL_RE.findall(text)
