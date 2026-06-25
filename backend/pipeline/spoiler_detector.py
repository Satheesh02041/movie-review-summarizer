"""
Step 8 — Spoiler Detector (Novel Contribution)
Rule-based detection of spoiler-containing reviews.
Reviews with spoiler content are flagged and excluded from summary.
"""
import re
from typing import List, Tuple

# Core spoiler keywords and phrases
SPOILER_KEYWORDS = [
    # Plot reveals
    "dies", "dead", "killed", "murder", "murderer", "killer",
    "ending", "end of the movie", "final scene", "last scene",
    "twist", "plot twist", "surprise ending",
    "climax", "revelation", "reveal", "revealed",
    "secret identity", "true identity", "turns out to be",
    "actually is", "was actually", "it was",
    "survivor", "survives", "survived",
    "villain is", "hero is", "traitor",
    # Relationship reveals
    "gets married", "breaks up", "divorces",
    "pregnant", "baby", "dies in the end",
    # Common spoiler phrases
    "spoiler", "spoilers ahead", "spoiler alert",
    "don't want to spoil", "won't spoil",
    "i won't give away", "without giving away",
    # Outcome reveals
    "wins", "loses the battle", "defeats",
    "the real", "the truth is", "we find out",
    "it turns out",
]

# Compile patterns (case-insensitive)
SPOILER_PATTERNS = [re.compile(r"\b" + re.escape(kw) + r"\b", re.IGNORECASE)
                    for kw in SPOILER_KEYWORDS]

# Explicit spoiler markers
EXPLICIT_MARKERS = re.compile(
    r"\b(spoiler|spoilers|spoiler alert|plot spoiler)\b",
    re.IGNORECASE,
)


def detect_spoiler(text: str) -> Tuple[bool, List[str]]:
    """
    Detect if a review contains spoilers.
    Returns (is_spoiler, matched_keywords).
    """
    matched = []

    # Check explicit markers first (high confidence)
    if EXPLICIT_MARKERS.search(text):
        return True, ["spoiler marker found"]

    # Check keyword patterns
    for kw, pattern in zip(SPOILER_KEYWORDS, SPOILER_PATTERNS):
        if pattern.search(text):
            matched.append(kw)

    # Threshold: 2+ matches = spoiler (reduces false positives)
    is_spoiler = len(matched) >= 2

    return is_spoiler, matched


def filter_spoilers(reviews: List[str]) -> Tuple[List[str], List[str], int]:
    """
    Separate clean reviews from spoiler reviews.
    Returns (clean_reviews, spoiler_reviews, spoiler_count).
    """
    clean = []
    spoilers = []

    for review in reviews:
        is_spoiler, _ = detect_spoiler(review)
        if is_spoiler:
            spoilers.append(review)
        else:
            clean.append(review)

    return clean, spoilers, len(spoilers)
