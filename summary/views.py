import os
from typing import Dict, List

from django.shortcuts import render

from .content import AUTHOR_PROFILE
from .forms import YouTubeLinkForm
from .services import (
    extract_video_id,
    fetch_oembed_metadata,
    fetch_transcript,
    summarize_transcript,
)
from .services.metadata import clean_url

APP_TITLE = "YouTube Video Summarizer"
MAX_CHARS = int(os.getenv("MAX_CHARS", "30000"))


def _normalise_highlights(raw_highlights: List) -> List[str]:
    highlights: List[str] = []
    for item in raw_highlights:
        if isinstance(item, dict):
            timestamp = str(item.get("time", "")).strip()
            note = str(item.get("note", "")).strip()
            if timestamp and note:
                highlights.append(f"{timestamp} — {note}")
            elif note:
                highlights.append(note)
            elif timestamp:
                highlights.append(timestamp)
        else:
            highlights.append(str(item))
    return highlights


def home(request):
    form = YouTubeLinkForm(request.POST or None)
    context: Dict[str, object] = {
        "title": APP_TITLE,
        "form": form,
        "report": None,
        "author": AUTHOR_PROFILE.as_dict(),
        "error": None,
    }

    if request.method == "POST" and form.is_valid():
        raw_url = form.cleaned_data["youtube_url"]
        try:
            url = clean_url(raw_url)
            video_id = extract_video_id(url)
            if not video_id:
                raise ValueError("That doesn't look like a valid video link.")

            metadata = fetch_oembed_metadata(url)
            _segments, transcript_text = fetch_transcript(video_id, MAX_CHARS)
            report = summarize_transcript(transcript_text, metadata, url)

            context["report"] = {
                "title": report.get("title"),
                "url": report.get("url"),
                "abstract": report.get("abstract", ""),
                "key_takeaways": [str(item) for item in report.get("key_takeaways", [])],
                "highlights": _normalise_highlights(report.get("highlights", [])),
                "topics": report.get("topics", []),
                "channel": metadata.get("author_name", "(unknown)"),
            }
        except ValueError as exc:
            form.add_error("youtube_url", str(exc))
        except Exception as exc:
            context["error"] = str(exc)

    return render(request, "summary/home.html", context)


