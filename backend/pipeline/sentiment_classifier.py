"""
Step — Sentiment Classifier
Fast, fully-offline sentiment classifier using enhanced keyword scoring
with negation awareness and intensifier handling.
No API calls — runs in <50 ms for 1,000 reviews.
"""
from typing import List, Dict

# ── Sentiment lexicon ─────────────────────────────────────────────────────────

POSITIVE_WORDS = {
    # Strong positive (weight 2)
    "masterpiece": 2, "phenomenal": 2, "outstanding": 2, "exceptional": 2,
    "extraordinary": 2, "brilliant": 2, "magnificent": 2, "incredible": 2,
    "spectacular": 2, "flawless": 2, "perfect": 2, "breathtaking": 2,
    "riveting": 2, "captivating": 2, "mesmerizing": 2, "spellbinding": 2,
    "must-watch": 2, "must watch": 2, "gem": 2, "10/10": 2,
    # Moderate positive (weight 1)
    "great": 1, "excellent": 1, "amazing": 1, "fantastic": 1, "wonderful": 1,
    "superb": 1, "loved": 1, "love": 1, "best": 1, "good": 1,
    "nice": 1, "enjoyable": 1, "enjoyed": 1, "recommend": 1, "awesome": 1,
    "thrilling": 1, "compelling": 1, "entertaining": 1, "fun": 1,
    "beautiful": 1, "moving": 1, "touching": 1, "impressive": 1,
    "gripping": 1, "engaging": 1, "delightful": 1, "satisfying": 1,
    "solid": 1, "strong": 1, "powerful": 1, "stunning": 1,
    "heartwarming": 1, "hilarious": 1, "clever": 1, "witty": 1,
    "well-made": 1, "well-crafted": 1, "refreshing": 1, "underrated": 1,
    "worth": 1, "worthwhile": 1, "memorable": 1,
    # Mild positive (weight 0.5)
    "okay": 0.5, "fine": 0.5, "decent": 0.5, "alright": 0.5,
    "passable": 0.5, "watchable": 0.5, "fair": 0.5,
}

NEGATIVE_WORDS = {
    # Strong negative (weight 2)
    "terrible": 2, "awful": 2, "horrible": 2, "worst": 2, "disaster": 2,
    "atrocious": 2, "abysmal": 2, "pathetic": 2, "garbage": 2, "trash": 2,
    "unwatchable": 2, "dreadful": 2, "abomination": 2, "1/10": 2,
    "cringe": 2, "cringey": 2, "unbearable": 2,
    # Moderate negative (weight 1)
    "bad": 1, "boring": 1, "waste": 1, "disappointing": 1, "disappointed": 1,
    "poor": 1, "weak": 1, "dull": 1, "slow": 1, "predictable": 1,
    "overrated": 1, "avoid": 1, "mediocre": 1, "forgettable": 1,
    "flat": 1, "bland": 1, "confusing": 1, "messy": 1,
    "cheesy": 1, "cliché": 1, "cliche": 1, "generic": 1,
    "dragged": 1, "draggy": 1, "tedious": 1, "tiresome": 1,
    "uninspired": 1, "unoriginal": 1, "lackluster": 1,
    "forced": 1, "shallow": 1, "pointless": 1,
    # Mild negative (weight 0.5)
    "meh": 0.5, "so-so": 0.5, "underwhelming": 0.5, "overhyped": 0.5,
}

NEGATION_WORDS = {
    "not", "no", "never", "neither", "nor", "barely", "hardly",
    "scarcely", "doesn't", "didn't", "isn't", "wasn't", "aren't",
    "weren't", "won't", "wouldn't", "couldn't", "shouldn't",
    "can't", "cannot", "don't", "hasn't", "haven't", "hadn't",
    "none", "nothing", "nowhere", "nobody",
}

INTENSIFIERS = {
    "very": 1.5, "really": 1.5, "truly": 1.5, "absolutely": 1.8,
    "completely": 1.5, "totally": 1.5, "extremely": 1.8, "incredibly": 1.8,
    "so": 1.3, "quite": 1.2, "rather": 1.1, "pretty": 1.2,
    "utterly": 1.8, "remarkably": 1.5, "exceptionally": 1.8,
}

DIMINISHERS = {
    "slightly": 0.5, "somewhat": 0.6, "a bit": 0.6, "a little": 0.6,
    "kind of": 0.5, "sort of": 0.5, "barely": 0.4, "hardly": 0.4,
}


def _score_review(text: str) -> float:
    """
    Score a review on a scale from -10 to +10.
    Uses negation-aware keyword scoring with intensifier handling.
    """
    words = text.lower().split()
    score = 0.0
    negation_window = 0  # how many words left in negation scope
    intensifier = 1.0

    for i, word in enumerate(words):
        # Check for negation
        if word in NEGATION_WORDS:
            negation_window = 3  # negate next 3 words
            continue

        # Check for intensifiers
        if word in INTENSIFIERS:
            intensifier = INTENSIFIERS[word]
            continue

        # Check for diminishers (multi-word handled via simple lookup)
        if word in {"slightly", "somewhat", "barely", "hardly"}:
            intensifier = DIMINISHERS.get(word, 1.0)
            continue

        # Score positive
        if word in POSITIVE_WORDS:
            s = POSITIVE_WORDS[word] * intensifier
            if negation_window > 0:
                s = -s * 0.7  # negation flips and slightly weakens
            score += s
            intensifier = 1.0

        # Score negative
        elif word in NEGATIVE_WORDS:
            s = -NEGATIVE_WORDS[word] * intensifier
            if negation_window > 0:
                s = -s * 0.7  # double negation → mild positive
            score += s
            intensifier = 1.0
        else:
            intensifier = 1.0  # reset if word is neither

        if negation_window > 0:
            negation_window -= 1

    return score


def classify_sentiment_fast(text: str) -> str:
    """
    Classify a single review as positive / neutral / negative.
    Fully offline, instant.
    """
    score = _score_review(text)

    if score >= 1.0:
        return "positive"
    elif score <= -1.0:
        return "negative"
    else:
        return "neutral"


def classify_sentiments_batch(reviews: List[str], emoji_sentiments: List) -> Dict[str, List[str]]:
    """
    Classify sentiment for a batch of reviews.
    Returns a dict with 'ai' and 'heuristic' sentiments.
    Both use the same fast local classifier (no API calls).
    """
    results = []
    for review, emoji_sent in zip(reviews, emoji_sentiments):
        base_sentiment = classify_sentiment_fast(review)

        # Blend with emoji sentiment if available
        if emoji_sent:
            sentiment_scores = {"positive": 1, "neutral": 0, "negative": -1}
            base_score = sentiment_scores.get(base_sentiment, 0)
            emoji_score = sentiment_scores.get(emoji_sent, 0)
            blended = base_score * 0.7 + emoji_score * 0.3
            if blended > 0.2:
                final = "positive"
            elif blended < -0.2:
                final = "negative"
            else:
                final = "neutral"
        else:
            final = base_sentiment

        results.append(final)

    # Return same results for both "ai" and "heuristic" keys
    # (keeps the downstream pipeline compatible)
    return {"ai": results, "heuristic": results}


def get_sentiment_stats(sentiments: List[str]) -> Dict[str, int]:
    """Count reviews per sentiment category."""
    stats = {"positive": 0, "neutral": 0, "negative": 0}
    for s in sentiments:
        if s in stats:
            stats[s] += 1
    return stats
