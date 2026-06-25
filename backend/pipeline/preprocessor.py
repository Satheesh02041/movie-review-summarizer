"""
Step 4 — Text Preprocessor
Cleans raw review text: strips HTML, normalises whitespace, removes duplicates.
"""
import re
import unicodedata
from typing import List


def strip_html(text: str) -> str:
    """Remove HTML tags from text."""
    clean = re.compile(r"<[^>]+>")
    return re.sub(clean, " ", text)


def normalise(text: str) -> str:
    """Normalise unicode, fix whitespace, strip leading/trailing spaces."""
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def remove_urls(text: str) -> str:
    return re.sub(r"http\S+|www\.\S+", "", text)


def remove_special_chars(text: str) -> str:
    """Keep letters, digits, basic punctuation, and unicode (for multilingual)."""
    # Remove control characters but keep emoji range and unicode letters
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)


def preprocess_single(text: str) -> str:
    """Full single-review preprocessing pipeline."""
    text = strip_html(text)
    text = remove_urls(text)
    text = remove_special_chars(text)
    text = normalise(text)
    return text


def deduplicate(reviews: List[str]) -> List[str]:
    """Remove exact and near-duplicate reviews."""
    seen = set()
    unique = []
    for r in reviews:
        key = re.sub(r"\s+", "", r.lower())  # collapse whitespace for comparison
        if key not in seen and len(key) > 5:  # skip empty/tiny reviews
            seen.add(key)
            unique.append(r)
    return unique


def preprocess_reviews(reviews: List[str]) -> List[str]:
    """
    Full preprocessing for a list of raw reviews.
    Returns cleaned, deduplicated list.
    """
    cleaned = [preprocess_single(r) for r in reviews if isinstance(r, str)]
    cleaned = [r for r in cleaned if len(r.strip()) > 5]  # drop empty
    cleaned = deduplicate(cleaned)
    return cleaned
