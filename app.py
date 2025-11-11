import os
import io
import re
import json
import requests
import streamlit as st
from datetime import datetime
from typing import Dict, List, Tuple
import tempfile, glob, traceback
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from openai import OpenAI
from docx import Document
from docx.shared import Pt
# =============================
# Minimal Streamlit chatbot: YouTube video → AI‑generated report
# =============================
APP_TITLE = "YouTube → Report (Simple Chatbot)"
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_CHARS = int(os.getenv("MAX_CHARS", "30000"))
# ---------- Helpers ----------
def extract_video_id(url: str) -> str:
    patterns = [
        r"youtu\.be/([A-Za-z0-9_-]{6,})",
        r"v=([A-Za-z0-9_-]{6,})",
        r"shorts/([A-Za-z0-9_-]{6,})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return ""
def mmss(seconds: float) -> str:
    seconds = int(seconds)
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}"
def fetch_oembed_metadata(url: str) -> Dict[str, str]:
    try:
        r = requests.get(
            "https://www.youtube.com/oembed",
            params={"url": url, "format": "json"},
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0 (compatible; SimpleYTBot/1.0)"},
        )
        if r.status_code == 200 and r.text.strip():
            data = r.json()
            return {"title": data.get("title", "(unknown title)"), "author_name": data.get("author_name", "(unknown)")}
    except Exception:
        pass
    return {"title": "(unknown title)", "author_name": "(unknown)"}
def fetch_transcript(video_id: str) -> Tuple[List[Dict], str]:
    """Return (segments, combined_text). Tries YouTubeTranscriptApi first, then yt-dlp captions as fallback."""
    # ---- Attempt 1: youtube-transcript-api ----
    try:
        if hasattr(YouTubeTranscriptApi, "get_transcript"):
            segs = YouTubeTranscriptApi.get_transcript(
                video_id, languages=["en", "en-US", "en-GB", "en-CA", "en-AU"]
            )
        else:
            transcripts = YouTubeTranscriptApi.list_transcripts(video_id)
            try:
                t = transcripts.find_manually_created_transcript(["en", "en-US", "en-GB", "en-CA", "en-AU"])
            except Exception:
                t = transcripts.find_generated_transcript(["en", "en-US", "en-GB", "en-CA", "en-AU"])
            segs = t.fetch()
        # Build combined
        lines = []
        for s in segs:
            stamp = mmss(s.get("start", 0))
            text = s.get("text", "").replace("\n", " ").strip()
            if text:
                lines.append(f"[{stamp}] {text}")
        combined = "\n".join(lines)
        if len(combined) > MAX_CHARS:
            combined = combined[:MAX_CHARS] + "\n[... trimmed for brevity ...]"
        return segs, combined
    except Exception as e1:
        # Fall through to yt-dlp fallback
        last_err = e1
    # ---- Attempt 2: yt-dlp auto-captions (no audio download) ----
    try:
        segs, combined = fetch_transcript_via_ytdlp(f"https://www.youtube.com/watch?v={video_id}")
        return segs, combined
    except Exception as e2:
        raise RuntimeError(f"Failed to fetch transcript: {last_err} | yt-dlp fallback: {e2}")
def _parse_vtt_to_segments(vtt_text: str) -> List[Dict]:
    """Very small VTT parser -> list of {start, end, text}."""
    def hms_to_seconds(hms: str) -> float:
        h, m, s = hms.split(":")
        if "." in s:
            s, ms = s.split(".")
            return int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000.0
        return int(h)*3600 + int(m)*60 + int(s)
    segs: List[Dict] = []
    lines = [ln.strip("﻿") for ln in vtt_text.splitlines()]
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if "-->" in line and ":" in line:
            try:
                start_s, end_s = [t.strip().split(" ")[0] for t in line.split("-->")]
                i += 1
                buf = []
                while i < len(lines) and lines[i].strip():
                    # Skip WEBVTT meta lines and numbering
                    if lines[i].startswith("WEBVTT"):
                        i += 1
                        continue
                    buf.append(lines[i])
                    i += 1
                text = " ".join(buf).replace("<c>", "").replace("</c>", "").strip()
                if text:
                    segs.append({
                        "start": hms_to_seconds(start_s),
                        "end": hms_to_seconds(end_s),
                        "text": text,
                    })
            except Exception:
                # skip malformed cue
                pass
        i += 1
    return segs
def fetch_transcript_via_ytdlp(url: str) -> Tuple[List[Dict], str]:
    """Use yt-dlp to fetch English auto-captions (.vtt) and parse them. No audio download."""
    try:
        from yt_dlp import YoutubeDL
    except ImportError:
        raise RuntimeError("yt-dlp is not installed. Run: pip install yt-dlp")
    tmpdir = tempfile.mkdtemp(prefix="ytcaps_")
    ydl_opts = {
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": ["en"],
        "subtitlesformat": "vtt",
        "outtmpl": os.path.join(tmpdir, "%(id)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
    }
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        vid = info.get("id")
    # Find any VTT created for this id
    candidates = glob.glob(os.path.join(tmpdir, f"{vid}*.vtt"))
    if not candidates:
        raise RuntimeError("No VTT subtitles were downloaded by yt-dlp.")
    with open(candidates[0], "r", encoding="utf-8", errors="ignore") as f:
        vtt_text = f.read()
    segs = _parse_vtt_to_segments(vtt_text)
    if not segs:
        raise RuntimeError("VTT file parsed but contained no cues.")
    lines = []
    for s in segs:
        lines.append(f"[{mmss(s['start'])}] {s['text']}")
    combined = "\n".join(lines)
    if len(combined) > MAX_CHARS:
        combined = combined[:MAX_CHARS] + "\n[... trimmed for brevity ...]"
    return segs, combined
def summarize_with_llm(transcript_text: str, meta: Dict[str, str], url: str) -> Dict:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in the environment.")
    client = OpenAI()
    system = "You are a precise analyst. Given a transcript that includes timestamps like [MM:SS], produce a compact, structured report in JSON."
    user = f"Video title: {meta['title']}\nChannel: {meta['author_name']}\nURL: {url}\n\nTRANSCRIPT:\n{transcript_text}"
    resp = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        temperature=0.2,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": "Return JSON with title, url, abstract, key_takeaways, highlights, topics."},
            {"role": "user", "content": user},
        ],
    )
    content = resp.choices[0].message.content
    try:
        return json.loads(content)
    except Exception:
        return {"title": meta['title'], "url": url, "abstract": content, "key_takeaways": [], "highlights": [], "topics": []}
def build_docx(report: Dict, meta: Dict[str, str]) -> bytes:
    doc = Document()
    doc.add_heading(report.get("title") or meta.get("title") or "YouTube Report", 0)
    doc.add_paragraph(f"URL: {report.get('url', '')}")
    doc.add_paragraph(f"Channel: {meta.get('author_name', '(unknown)')}")
    doc.add_paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    doc.add_heading("Abstract", level=1)
    doc.add_paragraph(report.get("abstract", ""))
    if report.get("key_takeaways"):
        doc.add_heading("Key Takeaways", level=1)
        for b in report["key_takeaways"]:
            doc.add_paragraph(str(b), style="List Bullet")
    if report.get("highlights"):
        doc.add_heading("Highlights", level=1)
        for h in report["highlights"]:
            doc.add_paragraph(f"{h.get('time','')} — {h.get('note','')}", style="List Bullet")
    if report.get("topics"):
        doc.add_heading("Topics", level=1)
        doc.add_paragraph(", ".join(report["topics"]))
    bio = io.BytesIO()
    doc.save(bio)
    bio.seek(0)
    return bio.read()
# ---------- UI ----------
st.set_page_config(page_title=APP_TITLE, page_icon="🎥", layout="centered")
st.title(APP_TITLE)
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hi! Paste a YouTube link and I'll create a report you can download."}]
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
user_msg = st.chat_input("Paste a YouTube link and press Enter…")
if user_msg:
    st.session_state.messages.append({"role": "user", "content": user_msg})
    with st.chat_message("assistant"):
        url_match = re.search(r"https?://\S+", user_msg)
        if not url_match:
            st.markdown("Please paste a valid YouTube URL.")
        else:
            url = url_match.group(0)
            vid = extract_video_id(url)
            if not vid:
                st.markdown("That doesn't look like a valid video link.")
            else:
                try:
                    with st.spinner("Fetching captions and generating report…"):
                        meta = fetch_oembed_metadata(url)
                        _segs, txt = fetch_transcript(vid)
                        report = summarize_with_llm(txt, meta, url)
                        docx_bytes = build_docx(report, meta)
                    st.success("Done!")
                    st.markdown(f"**Title:** {report.get('title')}\n\n**Abstract:** {report.get('abstract')[:600]}…")
                    st.download_button(
                        "Download Word Report (.docx)",
                        data=docx_bytes,
                        file_name=(report.get('title') or meta.get('title') or 'youtube_report') + '.docx',
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                except Exception as e:
                    st.error(f"Something went wrong: {e}")