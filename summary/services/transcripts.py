from __future__ import annotations

import re
from typing import Dict, List, Tuple

from youtube_transcript_api import YouTubeTranscriptApi

TIMESTAMP_PATTERN = re.compile(r"youtu\.be/([A-Za-z0-9_-]{6,})|v=([A-Za-z0-9_-]{6,})|shorts/([A-Za-z0-9_-]{6,})")
FALLBACK_LANGUAGES = ["en", "en-US", "en-GB", "en-CA", "en-AU"]


def extract_video_id(url: str) -> str:
    match = TIMESTAMP_PATTERN.search(url)
    if not match:
        return ""
    for group in match.groups():
        if group:
            return group
    return ""


def _format_timestamp(seconds: float) -> str:
    seconds = int(seconds)
    minutes, second = divmod(seconds, 60)
    return f"{minutes:02d}:{second:02d}"


def _combine_segments(segments: List[Dict[str, str]], max_chars: int) -> str:
    lines: List[str] = []
    for segment in segments:
        stamp = _format_timestamp(segment.get("start", 0))
        text = segment.get("text", "").replace("\n", " ").strip()
        if text:
            lines.append(f"[{stamp}] {text}")
    combined = "\n".join(lines)
    if len(combined) > max_chars:
        combined = f"{combined[:max_chars]}\n[... trimmed for brevity ...]"
    return combined


def fetch_transcript(video_id: str, max_chars: int) -> Tuple[List[Dict], str]:
    api = YouTubeTranscriptApi()
    try:
        transcript = api.fetch(video_id, languages=FALLBACK_LANGUAGES)
        segments = transcript.to_raw_data()
    except Exception:
        transcript_list = api.list(video_id)
        try:
            transcript = transcript_list.find_manually_created_transcript(FALLBACK_LANGUAGES)
        except Exception:
            transcript = transcript_list.find_generated_transcript(FALLBACK_LANGUAGES)
        segments = transcript.fetch().to_raw_data()

    combined = _combine_segments(segments, max_chars)
    return segments, combined


