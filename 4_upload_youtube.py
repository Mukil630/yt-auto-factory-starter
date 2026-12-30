#!/usr/bin/env python3
"""
STEP 4: YouTube Publisher + Affiliate Comment Agent
Uploads build/output_short.mp4 to YouTube Shorts and automatically posts
a matching affiliate/CTA comment from affiliates.json.
"""
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

load_dotenv()
BUILD_DIR = Path("build")
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def get_youtube_client():
    raw_json = os.getenv("YOUTUBE_TOKEN_JSON", "").strip()
    if raw_json:
        creds = Credentials.from_authorized_user_info(json.loads(raw_json), SCOPES)
    elif Path("youtube_token.json").exists():
        creds = Credentials.from_authorized_user_file("youtube_token.json", SCOPES)
    else:
        raise RuntimeError(
            "Missing YouTube credentials! Run 'python setup_youtube_oauth.py' first "
            "or set YOUTUBE_TOKEN_JSON in GitHub Secrets."
        )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def pick_affiliate_block(topic: str) -> str:
    aff_path = Path("affiliates.json")
    if not aff_path.exists():
        return ""
    data = json.loads(aff_path.read_text(encoding="utf-8"))
    key = "ai" if "ai" in topic.lower() else "default"
    block = data.get(key, data.get("default", {}))
    links = "\n".join(f"- {item}" for item in block.get("links", []))
    return f"{block.get('cta', '')}\n{links}".strip()


def main():
    video_path = BUILD_DIR / "output_short.mp4"
    script = json.loads((BUILD_DIR / "script.json").read_text(encoding="utf-8"))
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    privacy = os.getenv("YOUTUBE_PRIVACY", "private").strip().lower()
    if privacy not in {"private", "unlisted", "public"}:
        privacy = "private"

    aff_text = pick_affiliate_block(script.get("topic", ""))
    full_desc = f"{script['description']}\n\n{aff_text}\n\n#Shorts #AI #Automation".strip()

    yt = get_youtube_client()
    body = {
        "snippet": {
            "title": script["title"][:95],
            "description": full_desc,
            "tags": script.get("tags", ["shorts", "ai"]),
            "categoryId": "28",  # Science & Technology
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    print(f"[STEP 4] Uploading {video_path} (privacy={privacy})...")
    media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()

    video_id = resp["id"]
    print(f"[UPLOADED] https://youtube.com/shorts/{video_id}")

    if aff_text:
        yt.commentThreads().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {"snippet": {"textOriginal": aff_text}},
                }
            },
        ).execute()
        print("[COMMENT POSTED] Affiliate CTA comment added!")


if __name__ == "__main__":
    main()
