"""
Movie Review Summarizer — Single API Pipeline
=============================================
Sends raw reviews directly to Groq LLM which handles:
  - Multilingual understanding (no translation needed)
  - Spoiler detection & removal
  - Sentiment classification
  - Aspect extraction
  - Final summary sentence + watch recommendation

Target: < 3 seconds total end-to-end.
"""
import os
import httpx
import json
from typing import List


def summarize_with_groq(reviews: List[str], target_lang_code: str = "en") -> dict:
    """
    Send raw reviews to Groq API. LLM handles everything in one call.
    Returns a structured dict or raises an Exception.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set.")

    # Map language code to full name for the prompt
    LANG_NAMES = {
        "en": "English", "ta": "Tamil", "hi": "Hindi",
        "te": "Telugu", "ml": "Malayalam", "kn": "Kannada",
        "es": "Spanish", "fr": "French",
    }
    target_lang_name = LANG_NAMES.get(target_lang_code, "English")

    # Slice to stay within Groq TPM/payload limits (max 50 reviews, ~15,000 characters total)
    max_total_chars = 15000
    current_chars = 0
    sampled = []
    for r in reviews:
        r = r.strip()
        if not r:
            continue
        # Truncate single review to 300 characters
        truncated = r[:300]
        if current_chars + len(truncated) > max_total_chars:
            break
        sampled.append(truncated)
        current_chars += len(truncated)
        if len(sampled) >= 50:
            break

    reviews_text = "\n".join(f"- {r}" for r in sampled)

    prompt = f"""You are an expert multilingual movie critic AI.
Analyze the following raw movie reviews (they may be in any language, contain emojis, slang, typos, star ratings, or spoilers).

REVIEWS:
{reviews_text}

Your job is to process all reviews and return a single JSON object with EXACTLY these keys:

1. `concise_summary` — One clean, spoiler-free, natural-sounding sentence that honestly represents the aggregate audience opinion. Blend the most praised and criticized aspects. End with an overall recommendation signal (e.g. "— overall strongly recommended", "— best avoided", "— a worthy watch for fans").
   - Do NOT start with "The movie is" or "Based on reviews".
   - Do NOT include any spoilers or plot reveals.
   - Fix typos and ignore noise (emojis, ratings like "3/5", slang).

2. `watch_recommendation_verdict` — Exactly one of: "WATCH", "SKIP", or "MIXED".

3. `watch_recommendation_label` — Short label e.g. "Highly Recommended", "Recommended", "Mixed Reviews", "Not Recommended".

4. `watch_recommendation_reason` — One sentence reason for the recommendation.

5. `sentiment_counts` — JSON object with counts of reviews by sentiment:
   {{ "positive": <int>, "neutral": <int>, "negative": <int> }}
   Total must equal {len(sampled)}.

6. `aspects` — JSON array of up to 8 movie aspects most discussed across all reviews.
   Pick from: ["acting", "story", "music", "visuals", "direction", "pacing", "humor", "emotion", "vfx", "screenplay", "casting", "cinematography"]

7. `spoiler_count` — Integer count of reviews that contained spoilers.

Example Output:
{{
  "concise_summary": "A visually stunning film with exceptional acting and music, though some viewers find the story predictable — overall strongly recommended.",
  "watch_recommendation_verdict": "WATCH",
  "watch_recommendation_label": "Recommended",
  "watch_recommendation_reason": "Exceptional visuals, acting, and music outweigh the predictable plot.",
  "sentiment_counts": {{ "positive": 8, "neutral": 3, "negative": 4 }},
  "aspects": ["acting", "visuals", "music", "story"],
  "spoiler_count": 1
}}

CRITICAL: Write all text values (`concise_summary`, `watch_recommendation_label`, `watch_recommendation_reason`) in {target_lang_name}. Keep JSON keys in English.
"""

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {
                "role": "system",
                "content": "You are a movie review analysis assistant. Output ONLY valid JSON with no markdown, no explanation."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2,
        "max_tokens": 600,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    url = "https://api.groq.com/openai/v1/chat/completions"

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            res_data = response.json()
    except httpx.HTTPStatusError as e:
        print(f"Groq API Error Response: {e.response.text}")
        raise ValueError(f"Groq API Error ({e.response.status_code}): {e.response.text}") from e

    content_str = res_data["choices"][0]["message"]["content"]
    parsed = json.loads(content_str)
    return parsed
