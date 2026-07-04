"""
🎬 Movie Review Summarizer — FastAPI Backend
============================================
Endpoints:
  POST /api/upload          — Upload a file (CSV/XLSX/JSON/TXT)
  POST /api/process/custom  — Submit custom review text
  POST /api/upload/dataset  — Select & download a Google Drive dataset
  GET  /api/datasets        — List available movie datasets
  POST /api/process/{job_id} — Trigger full NLP pipeline for a job
  GET  /api/status/{job_id} — Poll processing progress
  GET  /api/summary/{job_id} — Fetch final structured summary
"""
import io
import json
import uuid
import os
import threading
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# ── Pipeline imports ──────────────────────────────────────────────────────────
from pipeline.summarizer import summarize_with_groq
from pipeline.structured_output import format_text_output

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Movie Review Summarizer API",
    description="Multilingual, spoiler-free movie review summarization",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Dataset catalog ──────────────────────────────────────────────────────────
CATALOG_PATH = Path(__file__).parent / "datasets.json"
DATASET_CATALOG: List[Dict[str, str]] = []

def load_catalog():
    """Load the dataset catalog from datasets.json."""
    global DATASET_CATALOG
    if CATALOG_PATH.exists():
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            DATASET_CATALOG = json.load(f)
    else:
        DATASET_CATALOG = []

load_catalog()

# ── In-memory job store ───────────────────────────────────────────────────────
# { job_id: { status, progress, stage, reviews, result, error } }
JOBS: Dict[str, Dict[str, Any]] = {}

PIPELINE_STAGES = [
    "Uploading & Parsing",
    "Preparing Reviews",
    "AI Analysis",
    "Complete",
]



# ── Utility: parse uploaded file ───────────────────────────────────────────
def parse_file(filename: str, content: bytes) -> List[str]:
    """Parse uploaded file and return list of review strings."""
    ext = filename.rsplit(".", 1)[-1].lower()

    if ext == "csv":
        df = pd.read_csv(io.BytesIO(content))
        # Try to find the review column
        text_cols = [c for c in df.columns
                     if any(kw in c.lower() for kw in ["review", "text", "comment", "body", "content"])]
        col = text_cols[0] if text_cols else df.columns[0]
        return df[col].dropna().astype(str).tolist()

    elif ext in ("xlsx", "xls"):
        df = pd.read_excel(io.BytesIO(content))
        text_cols = [c for c in df.columns
                     if any(kw in c.lower() for kw in ["review", "text", "comment", "body", "content"])]
        col = text_cols[0] if text_cols else df.columns[0]
        return df[col].dropna().astype(str).tolist()

    elif ext == "json":
        data = json.loads(content.decode("utf-8"))
        if isinstance(data, list):
            # List of strings
            if data and isinstance(data[0], str):
                return data
            # List of dicts
            if data and isinstance(data[0], dict):
                for key in ["review", "text", "comment", "body", "content"]:
                    if key in data[0]:
                        return [str(item[key]) for item in data if key in item]
                return [str(list(item.values())[0]) for item in data]
        elif isinstance(data, dict):
            # Check for a reviews key
            for key in ["reviews", "data", "items"]:
                if key in data and isinstance(data[key], list):
                    return [str(r) for r in data[key]]
        return [str(data)]

    elif ext == "txt":
        text = content.decode("utf-8", errors="ignore")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return lines

    else:
        raise ValueError(f"Unsupported file type: {ext}")


# ── Google Drive download ─────────────────────────────────────────────────────
def download_gdrive_csv(file_id: str) -> bytes:
    """Download a CSV file from Google Drive by file ID."""
    import httpx

    # Google Drive download URL for public files
    download_url = f"https://drive.google.com/uc?export=download&id={file_id}"

    with httpx.Client(follow_redirects=True, timeout=120) as client:
        # First request — may get a virus scan warning for large files
        resp = client.get(download_url)

        if resp.status_code != 200:
            raise Exception(f"Failed to download (status {resp.status_code})")

        # Check if it's a virus scan warning page
        if b"virus scan" in resp.content.lower() or b"confirm=" in resp.content:
            # Extract the confirm token and retry
            import re
            confirm_match = re.search(r'confirm=([0-9A-Za-z_-]+)', resp.text)
            if confirm_match:
                confirm_url = f"{download_url}&confirm={confirm_match.group(1)}"
                resp = client.get(confirm_url)
            else:
                # Try direct download with confirm=t
                confirm_url = f"{download_url}&confirm=t"
                resp = client.get(confirm_url)

        return resp.content


# ── API-Only Pipeline ─────────────────────────────────────────────────────────
def run_pipeline(job_id: str, reviews: list, lang: str = "en"):
    """
    Lean 3-stage pipeline: slice reviews → single Groq API call → done.
    All NLP tasks (sentiment, aspects, spoilers, translation, summary)
    are handled by the LLM in one request. Target: < 3 seconds total.
    """
    job = JOBS[job_id]

    def update(stage_idx: int, msg: str = ""):
        job["stage"] = PIPELINE_STAGES[stage_idx]
        job["progress"] = round((stage_idx / (len(PIPELINE_STAGES) - 1)) * 100)
        job["stage_index"] = stage_idx
        if msg:
            job["log"] = msg

    try:
        job["status"] = "running"

        # ── Stage 0: Already parsed ───────────────────────────────────────────
        update(0, f"Loaded {len(reviews)} reviews")

        # ── Stage 1: Deduplicate & slice ──────────────────────────────────────
        update(1, "Preparing reviews for AI analysis...")
        seen = set()
        clean = []
        for r in reviews:
            r = r.strip()
            if r and r not in seen:
                seen.add(r)
                clean.append(r)
            if len(clean) >= 150:
                break
        reviews = clean
        total = len(reviews)
        job["total_reviews"] = total
        update(1, f"Sending {total} reviews to AI model...")

        # ── Stage 2: Single Groq API call ─────────────────────────────────────
        update(2, "Analyzing with AI (1–3 seconds)...")

        if not os.getenv("GROQ_API_KEY"):
            raise ValueError("GROQ_API_KEY is not set. Please add it to your .env file.")

        groq_result = summarize_with_groq(reviews, lang)

        # ── Stage 3: Build output struct ──────────────────────────────────────
        sentiment_counts = groq_result.get("sentiment_counts", {})
        pos = sentiment_counts.get("positive", 0)
        neu = sentiment_counts.get("neutral", 0)
        neg = sentiment_counts.get("negative", 0)
        total_classified = max(pos + neu + neg, 1)

        def pct(n):
            return round((n / total_classified) * 100, 1)

        aspects_list = groq_result.get("aspects", [])
        aspect_dist = {a: 1 for a in aspects_list}

        verdict = groq_result.get("watch_recommendation_verdict", "MIXED")
        VERDICT_EMOJI = {"WATCH": "🎬", "SKIP": "⚠️", "MIXED": "🤔"}

        default_aspect_summary = {
            "good_aspects": {"text": f"Highly positive reviews highlighting key aspects like {', '.join(aspects_list[:3]) or 'acting, story'}.", "count": pos, "percentage": pct(pos)},
            "neutral_aspects": {"text": f"Balanced reviews discussing general points like {', '.join(aspects_list[3:5]) or 'pacing'}.", "count": neu, "percentage": pct(neu)},
            "bad_aspects": {"text": f"Negative reviews criticizing specific flaws or shortcomings.", "count": neg, "percentage": pct(neg)}
        }

        structured = {
            "ai_analysis": {
                "summary": default_aspect_summary,
                "stats": {
                    "total_reviews": total,
                    "positive_count": pos,
                    "neutral_count": neu,
                    "negative_count": neg,
                    "positive_pct": pct(pos),
                    "neutral_pct": pct(neu),
                    "negative_pct": pct(neg),
                },
            },
            "heuristic_analysis": {
                "summary": default_aspect_summary,
                "stats": {
                    "total_reviews": total,
                    "positive_count": pos,
                    "neutral_count": neu,
                    "negative_count": neg,
                    "positive_pct": pct(pos),
                    "neutral_pct": pct(neu),
                    "negative_pct": pct(neg),
                },
            },
            "aspect_distribution": aspect_dist,
            "language_distribution": {},
            "global_stats": {
                "total_reviews": total,
                "spoiler_count": groq_result.get("spoiler_count", 0),
                "profanity_count": 0,
            },
            "concise_summary": {
                "paragraph": groq_result.get("concise_summary", "")
            },
            "watch_recommendation": {
                "verdict": verdict,
                "label": groq_result.get("watch_recommendation_label", "Mixed Reviews"),
                "emoji": VERDICT_EMOJI.get(verdict, "🤔"),
                "confidence": 0.9 if total > 10 else 0.7,
                "reason": groq_result.get("watch_recommendation_reason", ""),
            },
        }

        if job.get("dataset_name"):
            structured["movie_name"] = job["dataset_name"]

        job["result"] = structured
        job["status"] = "complete"
        update(3, "Analysis complete!")

    except Exception as e:
        import traceback as tb
        job["status"] = "error"
        job["error"] = str(e)
        job["traceback"] = tb.format_exc()




# ── API Endpoints ─────────────────────────────────────────────────────────────

class CustomReviewRequest(BaseModel):
    reviews: List[str]  # list of review strings


class DatasetSelectRequest(BaseModel):
    file_id: str
    movie_name: str


@app.get("/")
def root():
    return {"message": "Movie Review Summarizer API is running!"}


@app.get("/api/datasets")
def list_datasets():
    """Return the catalog of available movie datasets."""
    return DATASET_CATALOG


@app.post("/api/upload/dataset")
async def upload_dataset(request: DatasetSelectRequest):
    """
    Download a movie dataset from Google Drive and create a processing job.
    """
    try:
        csv_bytes = download_gdrive_csv(request.file_id)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to download from Google Drive: {e}")

    try:
        reviews = parse_file("dataset.csv", csv_bytes)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse dataset: {e}")

    if not reviews:
        raise HTTPException(status_code=400, detail="No reviews found in dataset.")

    job_id = str(uuid.uuid4())
    JOBS[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "stage": "Uploading & Parsing",
        "stage_index": 0,
        "total_reviews": len(reviews),
        "result": None,
        "error": None,
        "log": f"Downloaded {len(reviews)} reviews from '{request.movie_name}'",
        "created_at": datetime.utcnow().isoformat(),
        "dataset_name": request.movie_name,
        "_reviews": reviews,
    }

    return {"job_id": job_id, "review_count": len(reviews), "movie_name": request.movie_name}


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a review file (CSV / XLSX / JSON / TXT).
    Returns a job_id to track processing.
    """
    content = await file.read()
    try:
        reviews = parse_file(file.filename, content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {e}")

    if not reviews:
        raise HTTPException(status_code=400, detail="No reviews found in file.")

    job_id = str(uuid.uuid4())
    JOBS[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "stage": "Uploading & Parsing",
        "stage_index": 0,
        "total_reviews": len(reviews),
        "result": None,
        "error": None,
        "log": f"Parsed {len(reviews)} reviews from {file.filename}",
        "created_at": datetime.utcnow().isoformat(),
        "_reviews": reviews,
    }

    return {"job_id": job_id, "review_count": len(reviews)}


@app.post("/api/process/custom")
async def process_custom(request: CustomReviewRequest):
    """
    Submit custom review text(s) for processing.
    Returns a job_id.
    """
    if not request.reviews:
        raise HTTPException(status_code=400, detail="No reviews provided.")

    job_id = str(uuid.uuid4())
    JOBS[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "stage": "Uploading & Parsing",
        "stage_index": 0,
        "total_reviews": len(request.reviews),
        "result": None,
        "error": None,
        "log": f"Received {len(request.reviews)} custom review(s)",
        "created_at": datetime.utcnow().isoformat(),
        "_reviews": request.reviews,
    }
    return {"job_id": job_id, "review_count": len(request.reviews)}


@app.post("/api/process/{job_id}")
async def start_processing(job_id: str, background_tasks: BackgroundTasks, lang: str = "en"):
    """
    Start the NLP pipeline for a job in the background.
    """
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found.")

    job = JOBS[job_id]
    if job["status"] == "running":
        return {"message": "Job is already running", "job_id": job_id}

    reviews = job.get("_reviews", [])
    if not reviews:
        raise HTTPException(status_code=400, detail="No reviews to process.")

    # Run pipeline in a background thread (non-blocking)
    thread = threading.Thread(target=run_pipeline, args=(job_id, reviews, lang), daemon=True)
    thread.start()

    return {"message": "Processing started", "job_id": job_id}


@app.get("/api/status/{job_id}")
def get_status(job_id: str):
    """Poll the status of a processing job."""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found.")

    job = JOBS[job_id]
    return {
        "job_id": job_id,
        "status": job["status"],
        "progress": job["progress"],
        "stage": job["stage"],
        "stage_index": job.get("stage_index", 0),
        "total_stages": len(PIPELINE_STAGES),
        "log": job.get("log", ""),
        "error": job.get("error"),
    }


@app.get("/api/summary/{job_id}")
def get_summary(job_id: str):
    """Fetch the final structured summary for a completed job."""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found.")

    job = JOBS[job_id]
    if job["status"] != "complete":
        raise HTTPException(status_code=202, detail=f"Job is {job['status']}")

    return job["result"]


@app.get("/api/summary/{job_id}/text")
def get_summary_text(job_id: str):
    """Fetch the final summary as plain text (for download)."""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found.")

    job = JOBS[job_id]
    if job["status"] != "complete":
        raise HTTPException(status_code=202, detail="Job not complete")

    text = format_text_output(job["result"])
    return PlainTextResponse(content=text, media_type="text/plain")


@app.get("/api/analytics/{job_id}")
def get_analytics(job_id: str):
    """Fetch analytics data for charts."""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found.")

    job = JOBS[job_id]
    if job["status"] != "complete":
        raise HTTPException(status_code=202, detail="Job not complete")

    result = job["result"]
    return {
        "sentiment_distribution": result.get("ai_analysis", {}).get("stats", {}),
        "aspect_distribution": result.get("aspect_distribution", {}),
        "language_distribution": result.get("language_distribution", {}),
        "star_ratings": result.get("extra", {}).get("star_ratings", []),
        "emoji_reviews_count": result.get("extra", {}).get("emoji_reviews_count", 0),
    }


@app.get("/api/jobs")
def list_jobs():
    """List all jobs (for debugging)."""
    return [
        {
            "job_id": j["job_id"],
            "status": j["status"],
            "total_reviews": j["total_reviews"],
            "created_at": j["created_at"],
        }
        for j in JOBS.values()
    ]


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
