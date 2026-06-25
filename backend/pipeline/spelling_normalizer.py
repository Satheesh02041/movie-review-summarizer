"""
Step — Spelling & Variant Normalizer
Normalizes common variant spellings, abbreviations, internet slang,
and repeated characters found in movie reviews.
Fully offline — no API calls.
"""
import re
from typing import List


# ── Common variant spellings / abbreviations → canonical form ─────────────────
VARIANT_MAP = {
    # Internet abbreviations
    "tbh": "to be honest",
    "imo": "in my opinion",
    "imho": "in my humble opinion",
    "lol": "funny",
    "lmao": "very funny",
    "rofl": "very funny",
    "smh": "disappointing",
    "ngl": "not going to lie",
    "iirc": "if I recall correctly",
    "fwiw": "for what it's worth",
    "tl;dr": "in summary",
    "tldr": "in summary",
    "af": "very",
    "brb": "",
    "omg": "oh my god",
    "wtf": "what the heck",
    "idk": "I don't know",
    "ik": "I know",
    "rn": "right now",
    "fr": "for real",
    "nvm": "never mind",
    "bc": "because",
    "cuz": "because",
    "tho": "though",
    "thru": "through",
    "ur": "your",
    "u": "you",
    "r": "are",
    "ppl": "people",
    "yr": "year",
    "yrs": "years",
    "w/": "with",
    "w/o": "without",
    "b4": "before",
    "2": "to",
    "4": "for",
    "gr8": "great",
    "m8": "mate",
    "luv": "love",
    "plz": "please",
    "pls": "please",
    "gonna": "going to",
    "wanna": "want to",
    "gotta": "got to",
    "kinda": "kind of",
    "sorta": "sort of",
    "coulda": "could have",
    "woulda": "would have",
    "shoulda": "should have",

    # Movie-specific variant spellings
    "cinematographi": "cinematography",
    "performace": "performance",
    "perfomance": "performance",
    "dialouge": "dialogue",
    "dialoge": "dialogue",
    "dialogues": "dialogue",
    "actng": "acting",
    "actting": "acting",
    "directer": "director",
    "directur": "director",
    "moive": "movie",
    "movei": "movie",
    "flim": "film",
    "screenpaly": "screenplay",
    "soundtrak": "soundtrack",
    "recomend": "recommend",
    "reccomend": "recommend",
    "reccommend": "recommend",
    "recomended": "recommended",
    "reccomended": "recommended",
    "amzing": "amazing",
    "amazin": "amazing",
    "awsome": "awesome",
    "awsum": "awesome",
    "beautifull": "beautiful",
    "beatiful": "beautiful",
    "beutiful": "beautiful",
    "dissapointing": "disappointing",
    "dissappointing": "disappointing",
    "disapointing": "disappointing",
    "entertaing": "entertaining",
    "entertainig": "entertaining",
    "intresting": "interesting",
    "excelent": "excellent",
    "excellant": "excellent",
    "fantasic": "fantastic",
    "fantastik": "fantastic",
    "terribl": "terrible",
    "horrble": "horrible",
    "horible": "horrible",
    "borring": "boring",
    "boreing": "boring",
    "predictble": "predictable",
    "predicatable": "predictable",
}

# Compile a single combined regex pattern for all variants
_VARIANT_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in VARIANT_MAP.keys()) + r")\b",
    re.IGNORECASE
)


def _collapse_repeated_chars(text: str) -> str:
    """
    Collapse repeated characters: 'sooooo goooood' → 'so good'
    Keeps max 2 consecutive identical chars (to preserve words like 'good', 'see').
    """
    return re.sub(r"(.)\1{2,}", r"\1\1", text)


def _fix_spacing(text: str) -> str:
    """Fix common spacing issues."""
    # Add space after period/comma if missing (but not in numbers like 3.5)
    text = re.sub(r"([a-zA-Z])([.!?,])([a-zA-Z])", r"\1\2 \3", text)
    # Collapse multiple spaces
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def normalize_spelling(text: str) -> str:
    """
    Normalize a single review's spelling:
    1. Collapse repeated characters (sooooo → so)
    2. Replace known variant spellings / abbreviations (using single-pass regex)
    3. Fix spacing issues
    """
    # Step 1: Collapse repeated chars
    text = _collapse_repeated_chars(text)

    # Step 2: Replace known variants using dictionary lookup
    text = _VARIANT_PATTERN.sub(lambda m: VARIANT_MAP[m.group(0).lower()], text)

    # Step 3: Fix spacing
    text = _fix_spacing(text)

    return text


def normalize_reviews(reviews: List[str]) -> List[str]:
    """Normalize spelling for a batch of reviews."""
    return [normalize_spelling(r) for r in reviews]
