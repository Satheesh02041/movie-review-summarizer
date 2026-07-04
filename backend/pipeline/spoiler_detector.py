"""
Step 8 — Spoiler Detector (Novel Contribution)
Context-aware Transformer-based spoiler classification using Hugging Face.
"""
import os
from typing import List, Tuple

# Configurable defaults
MODEL_NAME = os.getenv("SPOILER_MODEL_NAME", "eesuan/imdb-spoiler-distilbert")
THRESHOLD = float(os.getenv("SPOILER_THRESHOLD", "0.35"))

_classifier = None

def get_classifier():
    """Lazily load the Hugging Face text classification pipeline."""
    global _classifier
    if _classifier is None:
        from transformers import pipeline
        _classifier = pipeline("text-classification", model=MODEL_NAME)
    return _classifier


def detect_spoilers_batch(texts: List[str]) -> List[Tuple[bool, List[str]]]:
    """
    Detect spoilers for a batch of reviews using context-aware transformer.
    Returns a list of (is_spoiler, confidence_info) tuples.
    """
    if not texts:
        return []

    try:
        classifier = get_classifier()
        results = classifier(texts)
    except Exception as e:
        # Fallback if model loading fails
        return [(False, [f"error: {str(e)}"]) for _ in texts]

    outputs = []
    for res in results:
        label = res.get("label", "NON-SPOILER")
        score = res.get("score", 0.0)

        # Map to spoiler probability
        if label == "SPOILER":
            prob = score
        else:
            prob = 1.0 - score

        is_spoiler = prob >= THRESHOLD
        info = [f"prob: {prob:.3f}", f"model: {MODEL_NAME}"]
        outputs.append((is_spoiler, info))

    return outputs


def detect_spoiler(text: str) -> Tuple[bool, List[str]]:
    """
    Detect if a review contains spoilers.
    Returns (is_spoiler, confidence_info).
    """
    results = detect_spoilers_batch([text])
    return results[0] if results else (False, ["empty input"])


def filter_spoilers(reviews: List[str]) -> Tuple[List[str], List[str], int]:
    """
    Separate clean reviews from spoiler reviews using batch prediction.
    Returns (clean_reviews, spoiler_reviews, spoiler_count).
    """
    if not reviews:
        return [], [], 0

    batch_results = detect_spoilers_batch(reviews)

    clean = []
    spoilers = []

    for review, (is_spoiler, _) in zip(reviews, batch_results):
        if is_spoiler:
            spoilers.append(review)
        else:
            clean.append(review)

    return clean, spoilers, len(spoilers)

