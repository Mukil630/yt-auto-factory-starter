#!/usr/bin/env python3
"""
STEP 1: Script Writer Agent
Takes a topic and uses Google Gemini (Free Tier) to write a 45-second
viral YouTube Short script + 6 matching vertical image prompts.
"""
import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv()
BUILD_DIR = Path("build")


def pick_topic() -> str:
    """Pick topic from CLI argument or the first line of topics.txt."""
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:]).strip()
    topics_file = Path("topics.txt")
    if topics_file.exists():
        lines = [l.strip() for l in topics_file.read_text(encoding="utf-8").splitlines() if l.strip()]
        if lines:
            return lines[0]
    return "3 AI Tools That Save 10 Hours a Week"


def generate_script(topic: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY! Add it to .env or GitHub Secrets.")

    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a viral YouTube Shorts scriptwriter.
Topic: "{topic}"

Write a punchy, beginner-friendly 40-45 second English YouTube Short script.
Rules:
- Hook viewers in the first 3 seconds (no boring "hey guys welcome back").
- Exactly 6 short scenes (~15-20 spoken words each, total ~100 words).
- For each scene, give a vivid 9:16 vertical visual prompt (no text or watermarks in image).
- Return ONLY valid JSON in this exact format:
{{
  "title": "Catchy YouTube Shorts Title #Shorts",
  "description": "2-sentence description of the video.",
  "tags": ["ai", "tech", "shorts", "automation"],
  "scenes": [
    {{
      "narration": "Spoken line for scene 1.",
      "image_prompt": "Cinematic 9:16 vertical illustration of ..."
    }}
  ]
}}
"""
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    data = json.loads(resp.text)
    if not data.get("scenes"):
        raise RuntimeError("Gemini returned empty scenes.")
    return data


def main():
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    topic = pick_topic()
    print(f"[STEP 1] Writing viral script for topic: {topic}")
    script_data = generate_script(topic)
    script_data["topic"] = topic

    out_path = BUILD_DIR / "script.json"
    out_path.write_text(json.dumps(script_data, indent=2), encoding="utf-8")
    print(f"[STEP 1 DONE] Saved {len(script_data['scenes'])} scenes -> {out_path}")


if __name__ == "__main__":
    main()
