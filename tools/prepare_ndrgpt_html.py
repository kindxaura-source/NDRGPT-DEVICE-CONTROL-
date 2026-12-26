#!/usr/bin/env python3
"""Fetch the deployed NDRGPT web app and remove all embedded API key values before APK bundling."""
from pathlib import Path
from urllib.request import Request, urlopen
import re

URL = "https://ndrgpt.netlify.app/"
OUT = Path("app/src/main/assets/ndrgpt_chat.html")

request = Request(URL, headers={"User-Agent": "NDRGPT-Android-Build/1.0"})
try:
    with urlopen(request, timeout=60) as response:
        html = response.read().decode("utf-8")
except Exception as exc:
    raise SystemExit(f"Could not download NDRGPT HTML from {URL}: {exc}")

if "<html" not in html.lower() or "NDRGPT" not in html:
    raise SystemExit("Downloaded page does not look like the NDRGPT web app.")

html, gemini_count = re.subn(
    r"(const\s+GEMINI_API_KEYS\s*=\s*)\[[\s\S]*?\](\s*;)",
    r"\1[]\2",
    html,
    count=1,
)
html, news_count = re.subn(
    r"(const\s+NEWSDATA_API_KEY\s*=\s*)['\"][^'\"]*['\"](\s*;)",
    r'\1""\2',
    html,
    count=1,
)
html, firebase_count = re.subn(
    r"(apiKey\s*:\s*)['\"][^'\"]*['\"]",
    r'\1"PASTE_FIREBASE_API_KEY_HERE"',
    html,
    count=1,
)

if gemini_count != 1:
    raise SystemExit("Expected GEMINI_API_KEYS block was not found; refusing to bundle an unverified page.")
if news_count != 1:
    raise SystemExit("Expected NEWSDATA_API_KEY assignment was not found; refusing to bundle an unverified page.")
if firebase_count != 1:
    raise SystemExit("Expected Firebase apiKey field was not found; refusing to bundle an unverified page.")

if re.search(r"AIza[0-9A-Za-z_-]{20,}|AQ\.[A-Za-z0-9_-]{20,}|pub_[A-Za-z0-9]{15,}", html):
    raise SystemExit("A hard-coded API key pattern remains in the HTML; refusing to bundle.")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"Prepared {OUT} ({len(html)} chars); Gemini, NewsData, and Firebase API key values removed/replaced.")
print("Firebase sign-in and cloud AI/news calls require the owner to add the corresponding keys locally after download.")
