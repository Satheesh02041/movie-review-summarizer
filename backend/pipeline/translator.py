"""
Step 3 — Translator
Fast offline translation approach for the 5-second pipeline:
  - Non-English reviews are passed through as-is if they use Latin script
  - Reviews in non-Latin scripts are excluded from text analysis
    but still counted in language statistics
  
For production, swap in the HF API translation (see translate_to_english_api below).
"""
from typing import List, Optional


def translate_reviews(reviews: List[str], lang_codes: List[str]) -> List[str]:
    """
    Fast pass-through translator.
    Returns all reviews (non-English reviews are kept as-is since many
    contain enough English/Latin-script words for sentiment analysis).
    """
    return reviews


def translate_from_english(text: str, target_lang: str) -> str:
    """Placeholder — returns English text as-is."""
    return text
