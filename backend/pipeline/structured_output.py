"""
Structured Output Formatter
Formats the final pipeline output as plain text for download.
"""
from typing import List, Dict


def format_text_output(structured: dict, mode: str = "ai_analysis") -> str:
    """Format structured summary as readable plain text."""
    analysis = structured.get(mode, structured.get("ai_analysis", {}))
    if not analysis:
        return "No summary available."

    s = analysis["summary"]
    stats = analysis["stats"]
    g_stats = structured.get("global_stats", {})

    lines = [
        "=" * 55,
        f"  MOVIE REVIEW SUMMARY ({mode.upper()})",
        "=" * 55,
        f"Total Reviews Analysed: {g_stats.get('total_reviews', 0)}",
        f"Spoilers Removed: {g_stats.get('spoiler_count', 0)}",
        f"Profanity Cleaned: {g_stats.get('profanity_count', 0)}",
        "",
        "GOOD ASPECTS",
        "-" * 40,
        s["good_aspects"]["text"],
        f"({s['good_aspects']['count']} reviews  {s['good_aspects']['percentage']}%)",
        "",
        "NEUTRAL ASPECTS",
        "-" * 40,
        s["neutral_aspects"]["text"],
        f"({s['neutral_aspects']['count']} reviews  {s['neutral_aspects']['percentage']}%)",
        "",
        "BAD ASPECTS",
        "-" * 40,
        s["bad_aspects"]["text"],
        f"({s['bad_aspects']['count']} reviews  {s['bad_aspects']['percentage']}%)",
        "",
        "=" * 55,
    ]

    # Add concise summary if available
    concise = structured.get("concise_summary")
    if concise:
        lines.extend([
            "",
            "SUMMARY",
            "-" * 40,
            concise.get("paragraph", ""),
        ])

    # Add watch recommendation if available
    rec = structured.get("watch_recommendation")
    if rec:
        lines.extend([
            "",
            f"WATCH RECOMMENDATION: {rec.get('emoji', '')} {rec.get('label', '')}",
            rec.get("reason", ""),
        ])

    return "\n".join(lines)
