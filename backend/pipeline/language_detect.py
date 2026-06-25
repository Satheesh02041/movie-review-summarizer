"""
Step 2 — Language Detection
Uses the offline `langdetect` library — no API key needed.
"""
from langdetect import detect, LangDetectException
from typing import List, Dict


def is_pure_ascii(text: str) -> bool:
    """Check if a string contains only ASCII characters."""
    try:
        text.encode('ascii')
        return True
    except UnicodeEncodeError:
        return False


def detect_language(text: str) -> str:
    """
    Detect language of a single review.
    Returns ISO 639-1 code (e.g. 'en', 'ta', 'hi', 'es', 'fr', 'zh-cn', 'ur')
    Returns 'en' as fallback if detection fails.
    """
    if not text or len(text.strip()) < 5:
        return "en"
    
    # Fast path: ASCII reviews are classified as English instantly without slow library lookup
    if is_pure_ascii(text):
        return "en"

    try:
        lang = detect(text)
        return lang
    except LangDetectException:
        return "en"


def detect_languages_batch(reviews: List[str]) -> List[str]:
    """Detect language for each review in a list."""
    return [detect_language(r) for r in reviews]


def get_language_stats(lang_codes: List[str]) -> Dict[str, int]:
    """Count occurrences of each language code."""
    stats: Dict[str, int] = {}
    for code in lang_codes:
        stats[code] = stats.get(code, 0) + 1
    return stats


LANGUAGE_NAMES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "es": "Spanish",
    "fr": "French",
    "zh-cn": "Chinese (Simplified)",
    "zh-tw": "Chinese (Traditional)",
    "ur": "Urdu",
    "ar": "Arabic",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
    "ja": "Japanese",
    "ko": "Korean",
    "ml": "Malayalam",
    "te": "Telugu",
    "kn": "Kannada",
    "bn": "Bengali",
}


def lang_code_to_name(code: str) -> str:
    return LANGUAGE_NAMES.get(code, code.upper())
