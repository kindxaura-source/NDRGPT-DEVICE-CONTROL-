#!/usr/bin/env python3
"""Fetch the deployed NDRGPT web app and remove provider secrets before APK bundling."""
from pathlib import Path
from urllib.request import Request, urlopen
import re
import sys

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

# Remove Gemini key rotation values, leaving an empty array for later local setup.
html, gemini_count = re.subn(
    r"(const\\s+GEMINI_API_KEYS\\s*=\\s*)\\[[\\s\\S]*?\\](\\s*;)",
    r"\\1[]\\2",
    html,
    count=1,
)
# Remove the NewsData key while retaining its integration and empty placeholder.
html, news_count = re.subn(
    r"(const\\s+NEWSDATA_API_KEY\\s*=\\s*)['\"][^'\"]*['\"](\\s*;)",
    r'\\1""\\2',
    html,
    count=1,
)

if gemini_count != 1:
    raise SystemExit("Expected GEMINI_API_KEYS block was not found; refusing to bundle an unverified page.")
if news_count != 1:
    raise SystemExit("Expected NEWSDATA_API_KEY assignment was not found; refusing to bundle an unverified page.")

# Fail closed if common provider-secret formats remain in the bundled HTML.
if re.search(r"AQ\\.[A-Za-z0-9_-]{20,}|pub_[A-Za-z0-9]{15,}", html):
    raise SystemExit("A provider API key pattern remains in the HTML; refusing to bundle.")

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"Prepared {OUT} ({len(html)} chars); Gemini keys removed, NewsData key removed.")
print("Firebase web apiKey is retained because it is public client configuration required for Firebase sign-in; it is not a server secret.")
