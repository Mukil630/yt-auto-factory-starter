#!/usr/bin/env python3
"""
One-Time YouTube OAuth Helper
1. Download OAuth Desktop Client JSON from Google Cloud Console -> save as client_secret.json
2. Run: python setup_youtube_oauth.py
3. Sign in with your YouTube channel Google account -> saves youtube_token.json
4. Copy the contents of youtube_token.json into GitHub Secret: YOUTUBE_TOKEN_JSON
"""
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def main():
    secret_file = Path("client_secret.json")
    if not secret_file.exists():
        print("ERROR: client_secret.json not found!")
        print("Download OAuth 2.0 Desktop Client JSON from Google Cloud Console and save it as client_secret.json")
        return

    flow = InstalledAppFlow.from_client_secrets_file(str(secret_file), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
    Path("youtube_token.json").write_text(creds.to_json(), encoding="utf-8")
    print("\nSUCCESS! Saved youtube_token.json")
    print("Keep this file secret! To automate on GitHub Actions, paste its contents into GitHub Secret: YOUTUBE_TOKEN_JSON")


if __name__ == "__main__":
    main()
