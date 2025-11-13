from __future__ import annotations

import json
import os
from typing import Dict

from openai import OpenAI

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def summarize_transcript(transcript_text: str, metadata: Dict[str, str], url: str) -> Dict:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set in the environment.")

    client = OpenAI()
    system_prompt = (
        "You are a precise analyst. Given a transcript that includes timestamps like [MM:SS], "
        "produce a compact, structured report in JSON."
    )
    user_prompt = (
        f"Video title: {metadata['title']}\n"
        f"Channel: {metadata['author_name']}\n"
        f"URL: {url}\n\n"
        f"TRANSCRIPT:\n{transcript_text}"
    )

    response = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        temperature=0.2,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": "Return JSON with title, url, abstract, key_takeaways, highlights, topics.",
            },
            {"role": "user", "content": user_prompt},
        ],
    )

    content = response.choices[0].message.content
    try:
        return json.loads(content)
    except Exception:
        return {
            "title": metadata["title"],
            "url": url,
            "abstract": content,
            "key_takeaways": [],
            "highlights": [],
            "topics": [],
        }


