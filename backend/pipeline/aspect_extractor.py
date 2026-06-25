"""
Step 9 — Aspect Extractor
Keyword-based extraction of movie-specific aspects from reviews.
Inspired by MRCBert (2021).
"""
import re
from typing import List, Dict

# Aspect keyword mapping (multilingual for offline speed)
ASPECT_KEYWORDS: Dict[str, List[str]] = {
    "acting": [
        "acting", "actor", "actress", "cast", "performance", "performed",
        "character", "portrayed", "portrayal", "role", "lead", "supporting",
        "dialogue", "expression", "chemistry", "screen presence",
        "acting toh", "kamaal", "actores", "actuación", "jeu d'acteur", "acteurs"
    ],
    "story": [
        "story", "plot", "screenplay", "script", "narrative", "storyline",
        "writing", "written", "tale", "premise", "concept", "idea",
        "predictable", "original", "cliché", "formulaic", "twist",
        "character development", "arc", "kahani", "historia", "histoire",
        "prévisible"
    ],
    "music": [
        "music", "song", "songs", "soundtrack", "background score", "bgm",
        "score", "melody", "composition", "composer", "audio", "sound",
        "lyrics", "tune", "background music", "ost", "musique", "música",
        "gaane", "sangeet"
    ],
    "direction": [
        "direction", "director", "directed", "directing", "vision",
        "filmmaking", "helm", "narration", "execution", "craft",
        "cinematography", "camera work", "shot", "framing", "realización",
        "réalisateur"
    ],
    "visuals": [
        "vfx", "visual effects", "cgi", "special effects", "graphics",
        "animation", "visually", "visuals", "stunning visuals",
        "computer generated", "digital effects", "effets visuels", "efectos visuales"
    ],
    "pacing": [
        "pace", "pacing", "slow", "fast", "dragged", "draggy", "runtime",
        "length", "long", "short", "boring", "engaging", "tight",
        "first half", "second half", "intermission", "rythme", "ritmo"
    ],
    "cinematography": [
        "cinematography", "camera", "shot", "visual", "beautifully shot",
        "frames", "photography", "lighting", "color", "colour", "palette",
        "wide shot", "close up", "cinématographie", "cinematografía"
    ],
    "overall": [
        "overall", "generally", "in general", "as a whole", "movie",
        "film", "watch", "recommend", "must watch", "avoid",
        "worth", "waste", "money", "película", "film hai"
    ],
}

# Precompile patterns: combine all keywords of each aspect into a single compiled regex
ASPECT_PATTERNS: Dict[str, re.Pattern] = {
    aspect: re.compile(r"\b(" + "|".join(re.escape(kw) for kw in keywords) + r")\b", re.IGNORECASE)
    for aspect, keywords in ASPECT_KEYWORDS.items()
}


def extract_aspects(text: str) -> List[str]:
    """
    Extract which movie aspects are mentioned in a review.
    Returns list of aspect names. Uses optimized single-pass regex per aspect.
    """
    found = []
    for aspect, pattern in ASPECT_PATTERNS.items():
        if pattern.search(text):
            found.append(aspect)

    # Default to 'overall' if no specific aspect found
    if not found:
        found = ["overall"]

    return found


def extract_aspects_batch(reviews: List[str]) -> List[List[str]]:
    """Extract aspects for each review in a list."""
    return [extract_aspects(r) for r in reviews]


def get_aspect_distribution(aspects_list: List[List[str]]) -> Dict[str, int]:
    """Count how often each aspect is mentioned across all reviews."""
    counts: Dict[str, int] = {}
    for aspects in aspects_list:
        for aspect in aspects:
            counts[aspect] = counts.get(aspect, 0) + 1
    return counts
