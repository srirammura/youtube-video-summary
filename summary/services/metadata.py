from __future__ import annotations

import re
from typing import Dict

import requests

YOUTUBE_URL_PATTERN = re.compile(r"https?://\S+")


def clean_url(input_text: str) -> str:
    match = YOUTUBE_URL_PATTERN.search(input_text.strip())
    if not match:
        raise ValueError("Please paste a valid YouTube URL.")
    return match.group(0)


def fetch_oembed_metadata(url: str) -> Dict[str, str]:
    try:
        response = requests.get(
            "https://www.youtube.com/oembed",
            params={"url": url, "format": "json"},
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0 (compatible; SimpleYTBot/1.0)"},
        )
        response.raise_for_status()
        payload = response.json()
        return {
            "title": payload.get("title", "(Unknown title)"),
            "author_name": payload.get("author_name", "(Unknown creator)"),
        }
    except Exception as exc:
        raise RuntimeError("Unable to fetch YouTube metadata.") from exc


