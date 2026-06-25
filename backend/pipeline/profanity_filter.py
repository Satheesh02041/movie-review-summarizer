"""
Step 7 — Profanity Filter
Uses the `better-profanity` library to clean offensive language.
No API key required — fully offline.
"""
from better_profanity import profanity
from typing import List, Tuple

# Load the default word list
profanity.load_censor_words()


def filter_review(text: str) -> Tuple[str, bool]:
    """
    Filter profanity from a single review.
    Returns (cleaned_text, had_profanity).
    """
    words = text.split()
    has_profanity = False
    cleaned_words = []
    
    # Use better_profanity's word list as a set for O(1) lookups
    # Convert VaryingString objects to standard lowercase strings
    censor_set = {str(w).lower() for w in profanity.CENSOR_WORDSET}
    
    for word in words:
        # Extract just the alphabetical characters to check against the list
        clean_word = "".join(c for c in word.lower() if c.isalpha())
        
        if clean_word and clean_word in censor_set:
            has_profanity = True
            cleaned_words.append("*" * len(word))
        else:
            cleaned_words.append(word)
            
    return " ".join(cleaned_words), has_profanity


def filter_reviews(reviews: List[str]) -> List[Tuple[str, bool]]:
    """Filter profanity from all reviews."""
    return [filter_review(r) for r in reviews]


def count_profanity(reviews: List[str]) -> int:
    """Count how many reviews contain profanity."""
    return sum(1 for r in reviews if profanity.contains_profanity(r))
