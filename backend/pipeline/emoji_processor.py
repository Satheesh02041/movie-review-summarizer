"""
Step 5 — Emoji Processor (Novel Contribution)
Converts emoji characters into structured sentiment signals,
then strips emojis from the text for downstream NLP.
"""
import re
from typing import Tuple, Dict

# Comprehensive emoji → sentiment score mapping
# Score: +2 = Very Positive, +1 = Positive, 0 = Neutral, -1 = Negative, -2 = Very Negative
EMOJI_SENTIMENT: Dict[str, Tuple[str, float]] = {
    # Very Positive
    "😍": ("Very Positive", 2.0),
    "🤩": ("Very Positive", 2.0),
    "🥰": ("Very Positive", 2.0),
    "💯": ("Very Positive", 2.0),
    "🔥": ("Very Positive", 1.8),
    "👌": ("Very Positive", 1.8),
    "🏆": ("Very Positive", 2.0),
    "💪": ("Positive", 1.5),
    "👏": ("Positive", 1.5),
    "⭐": ("Positive", 1.0),
    "🌟": ("Very Positive", 2.0),
    "✨": ("Positive", 1.5),

    # Positive
    "😊": ("Positive", 1.0),
    "😀": ("Positive", 1.0),
    "😁": ("Positive", 1.0),
    "🙂": ("Positive", 0.8),
    "😄": ("Positive", 1.2),
    "😃": ("Positive", 1.2),
    "🥳": ("Positive", 1.5),
    "😎": ("Positive", 1.2),
    "🤗": ("Positive", 1.0),
    "❤️": ("Positive", 1.5),
    "💕": ("Positive", 1.5),
    "💖": ("Positive", 1.5),
    "😂": ("Positive", 1.0),  # laughing = enjoying
    "🤣": ("Positive", 1.0),
    "👍": ("Positive", 1.0),

    # Neutral
    "😐": ("Neutral", 0.0),
    "😑": ("Neutral", 0.0),
    "🤔": ("Neutral", 0.0),
    "😶": ("Neutral", 0.0),
    "🙄": ("Slightly Negative", -0.5),

    # Negative
    "😞": ("Negative", -1.0),
    "😔": ("Negative", -1.0),
    "😟": ("Negative", -1.0),
    "☹️": ("Negative", -1.0),
    "😕": ("Negative", -0.8),
    "😩": ("Negative", -1.2),
    "😫": ("Negative", -1.2),
    "🥱": ("Negative", -1.0),  # bored
    "😴": ("Negative", -0.8),
    "👎": ("Negative", -1.5),
    "😭": ("Negative", -1.0),  # crying = moved/sad
    "💔": ("Negative", -1.5),

    # Very Negative
    "😡": ("Very Negative", -2.0),
    "🤬": ("Very Negative", -2.0),
    "😤": ("Very Negative", -1.8),
    "🤮": ("Very Negative", -2.0),
    "🤢": ("Very Negative", -1.8),
    "💀": ("Very Negative", -2.0),  # "this movie killed me" (bad)
    "🗑️": ("Very Negative", -2.0),
}

# Regex to match any emoji character
EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map
    "\U0001F1E0-\U0001F1FF"  # flags
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "\U0001f926-\U0001f937"
    "\U00010000-\U0010ffff"
    "\u2640-\u2642"
    "\u2600-\u2B55"
    "\u200d"
    "\u23cf"
    "\u23e9"
    "\u231a"
    "\ufe0f"
    "\u3030"
    "]+",
    flags=re.UNICODE,
)

# Star rating patterns
STAR_RATING_PATTERN = re.compile(
    r"""
    (?:
        ([\u2605\u2606★☆⭐]{1,5})  # unicode star chars
        |(\d+(?:\.\d+)?)\s*/\s*10   # e.g. 8/10
        |(\d+(?:\.\d+)?)\s*/\s*5    # e.g. 4/5
        |(\d+(?:\.\d+)?)\s*(?:out\s*of|\/)\s*10  # e.g. 9 out of 10
    )
    """,
    re.VERBOSE | re.UNICODE,
)


def extract_emojis(text: str) -> list:
    """Extract all emojis from text."""
    return [ch for ch in text if ch in EMOJI_SENTIMENT]


def extract_emoji_sentiment(text: str) -> Tuple[str, float, int]:
    """
    Returns:
        cleaned_text: text with emojis removed
        avg_score: average emoji sentiment score (-2 to +2)
        emoji_count: number of sentiment emojis found
    """
    emojis_found = extract_emojis(text)
    cleaned = EMOJI_PATTERN.sub("", text).strip()

    if not emojis_found:
        return cleaned, 0.0, 0

    scores = [EMOJI_SENTIMENT[e][1] for e in emojis_found if e in EMOJI_SENTIMENT]
    avg_score = sum(scores) / len(scores) if scores else 0.0

    return cleaned, avg_score, len(emojis_found)


def extract_star_rating(text: str) -> float:
    """
    Extract numeric star rating from text.
    Returns value on 0-10 scale, or -1 if none found.
    """
    # Count unicode stars (★ ⭐)
    star_chars = [c for c in text if c in "★⭐\u2605"]
    if star_chars:
        count = min(len(star_chars), 5)
        return count * 2.0  # convert 1-5 to 0-10

    # X/10 pattern
    m = re.search(r"(\d+(?:\.\d+)?)\s*/\s*10", text)
    if m:
        return float(m.group(1))

    # X/5 pattern
    m = re.search(r"(\d+(?:\.\d+)?)\s*/\s*5", text)
    if m:
        return float(m.group(1)) * 2.0

    return -1.0


def emoji_score_to_sentiment(score: float) -> str:
    if score >= 1.5:
        return "positive"
    elif score >= 0.3:
        return "positive"
    elif score >= -0.3:
        return "neutral"
    elif score >= -1.5:
        return "negative"
    else:
        return "negative"


def process_review_emojis(text: str):
    """
    Full emoji processing for a review.
    Returns dict with cleaned text, emoji_score, star_rating, emoji_sentiment.
    """
    cleaned_text, emoji_score, emoji_count = extract_emoji_sentiment(text)
    star_rating = extract_star_rating(text)

    return {
        "cleaned_text": cleaned_text,
        "emoji_score": round(emoji_score, 3),
        "emoji_count": emoji_count,
        "star_rating": star_rating,
        "emoji_sentiment": emoji_score_to_sentiment(emoji_score) if emoji_count > 0 else None,
    }
