import os
import sys
from dotenv import load_dotenv

# Reconfigure stdout to use UTF-8 (essential for printing Tamil, etc. on Windows)
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')

# Load env before any imports
load_dotenv()

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import run_pipeline, JOBS

reviews = [
    "Absolutely brilliant!! Best film of the decade ⭐⭐⭐⭐⭐ 🔥🔥",
    "bahut achhi film hai, acting toh kamaal ki thi 👍",
    "La musique était incroyable mais l'histoire était prévisible 3/5",
    "waste of time... saw the twist coming from mile away SPOILER: the butler did it",
    "visuals stunning but pacing is terribleeee 😤"
]

job_id = "test-job-groq"
JOBS[job_id] = {
    "job_id": job_id,
    "status": "pending",
    "progress": 0,
    "stage": "Uploading & Parsing",
    "stage_index": 0,
    "total_reviews": len(reviews),
    "result": None,
    "error": None,
    "log": "Test",
    "_reviews": reviews,
}

print("Running pipeline with language 'ta' (Tamil)...")
run_pipeline(job_id, reviews, lang="ta")

job = JOBS[job_id]
if job["status"] == "complete":
    print("\n=== TEST PASSED ===")
    res = job["result"]
    print("\nConcise Summary (Tamil):")
    print(res["concise_summary"]["paragraph"])
    print("\nGood Aspects (Tamil):")
    print(res["ai_analysis"]["summary"]["good_aspects"]["text"])
    print("\nNeutral Aspects (Tamil):")
    print(res["ai_analysis"]["summary"]["neutral_aspects"]["text"])
    print("\nBad Aspects (Tamil):")
    print(res["ai_analysis"]["summary"]["bad_aspects"]["text"])
    print("\nWatch Recommendation:")
    print(f"Verdict: {res['watch_recommendation']['verdict']}")
    print(f"Label: {res['watch_recommendation']['label']}")
    print(f"Reason: {res['watch_recommendation']['reason']}")
else:
    print("\n=== TEST FAILED ===")
    print("Error:", job.get("error"))
    print("Traceback:")
    print(job.get("traceback"))
