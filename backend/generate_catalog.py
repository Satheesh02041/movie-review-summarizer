#!/usr/bin/env python3
"""
Generate datasets.json catalog by listing all CSV files in the
public Google Drive folder using gdown.

Usage:
    python generate_catalog.py
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

FOLDER_ID = "1J03IpWFvlvucg_CJQAP9Zce6ba9tw2r_"
OUTPUT_FILE = Path(__file__).parent / "datasets.json"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
}


def fetch_all_files_via_gdown(folder_id: str) -> list:
    """Use gdown's internal folder parsing to list all files."""
    try:
        import gdown
        from gdown.download_folder import _parse_google_drive_file
    except ImportError:
        print("gdown not available for folder parsing, trying HTTP method...")
        return []

    try:
        url = f"https://drive.google.com/drive/folders/{folder_id}"
        # gdown >= 5.0 uses _parse_google_drive_file(url, ...)
        # This returns a list of (url, filename) tuples
        return_code, gdrive_file = _parse_google_drive_file(
            url=url,
            content=None,
            verify=True,
            remaining_ok=True,
        )

        if isinstance(gdrive_file, list):
            files = []
            for item in gdrive_file:
                if hasattr(item, "id") and hasattr(item, "name"):
                    files.append({
                        "name": item.name.replace(".csv", "").strip(),
                        "filename": item.name,
                        "file_id": item.id,
                    })
                elif isinstance(item, tuple) and len(item) >= 2:
                    url_str, name = item[0], item[1]
                    # Extract file ID from URL
                    fid_match = re.search(r"id=([a-zA-Z0-9_-]+)", url_str)
                    if fid_match:
                        files.append({
                            "name": name.replace(".csv", "").strip(),
                            "filename": name,
                            "file_id": fid_match.group(1),
                        })
            return files
    except Exception as e:
        print(f"gdown folder parse failed: {e}")

    return []


def fetch_files_via_http(folder_id: str) -> list:
    """Fallback: Parse Google Drive folder HTML page."""
    url = f"https://drive.google.com/drive/folders/{folder_id}?usp=sharing"

    with httpx.Client(follow_redirects=True, timeout=60, headers=HEADERS) as client:
        resp = client.get(url)

    html = resp.text
    files = []
    seen = set()

    # Strategy: Find file IDs paired with CSV filenames
    csv_pattern = re.compile(
        r'"(1[a-zA-Z0-9_-]{20,50})"'
        r'[^"]*?'
        r'"([^"]{2,200}\.csv)"',
        re.DOTALL,
    )

    for match in csv_pattern.finditer(html):
        file_id, filename = match.group(1), match.group(2)
        if file_id not in seen and len(file_id) >= 25:
            seen.add(file_id)
            files.append({
                "name": filename.replace(".csv", "").strip(),
                "filename": filename,
                "file_id": file_id,
            })

    return files


def generate_catalog():
    """Main catalog generation function."""
    print("Fetching Google Drive folder listing...")
    print(f"  Folder ID: {FOLDER_ID}")

    # Try gdown first
    files = fetch_all_files_via_gdown(FOLDER_ID)
    method = "gdown"

    # Fallback to HTTP parsing
    if len(files) < 10:
        print(f"  gdown returned {len(files)} files, trying HTTP method...")
        http_files = fetch_files_via_http(FOLDER_ID)
        if len(http_files) > len(files):
            files = http_files
            method = "HTTP"

    print(f"  Found {len(files)} CSV files via {method}")

    if not files:
        print("ERROR: No files found.")
        print("  The folder might require authentication or Google changed the page format.")
        sys.exit(1)

    # Sort alphabetically
    files.sort(key=lambda x: x["name"].lower())

    # Remove duplicates
    seen = set()
    unique_files = []
    for f in files:
        if f["file_id"] not in seen:
            seen.add(f["file_id"])
            unique_files.append(f)

    # Save catalog
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(unique_files, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(unique_files)} datasets to {OUTPUT_FILE}")

    # Sample
    print("\nSample entries:")
    for entry in unique_files[:5]:
        print(f"  {entry['name']} -> {entry['file_id'][:20]}...")
    if len(unique_files) > 5:
        print(f"  ... and {len(unique_files) - 5} more")


if __name__ == "__main__":
    generate_catalog()
