import requests
import time

reviews = [
    "Absolutely brilliant!! Best film of the decade ⭐⭐⭐⭐⭐ 🔥🔥",
    "bahut achhi film hai, acting toh kamaal ki thi 👍",
    "La musique était incroyable mais l'histoire était prévisible 3/5",
    "waste of time... saw the twist coming from mile away SPOILER: the butler did it",
    "visuals stunning but pacing is terribleeee 😤"
]

res = requests.post("http://localhost:8000/api/process/custom", json={"reviews": reviews})
job_id = res.json()["job_id"]

# Wait for process
time.sleep(1)
requests.post(f"http://localhost:8000/api/process/{job_id}")
time.sleep(3)

res = requests.get(f"http://localhost:8000/api/summary/{job_id}")
print(res.json()["concise_summary"]["paragraph"])
