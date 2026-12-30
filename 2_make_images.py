#!/usr/bin/env python3
"""
STEP 2: Visual Artist Agent
Reads build/script.json and generates 9:16 vertical HD images using
Cloudflare Workers AI (@cf/black-forest-labs/flux-1-schnell — 10,000 free neurons/day).
"""
import base64
import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv
from PIL import Image, ImageDraw

load_dotenv()
BUILD_DIR = Path("build")
SCENES_DIR = BUILD_DIR / "scenes"


def generate_cloudflare_image(prompt: str, out_file: Path) -> bool:
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
    api_token = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
    if not account_id or not api_token:
        return False

    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    headers = {"Authorization": f"Bearer {api_token}"}
    payload = {
        "prompt": f"{prompt}, vertical 9:16 composition, vibrant cinematic lighting, ultra detailed, no text",
        "steps": 4,
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    if resp.status_code != 200:
        print(f"  [WARN] Cloudflare API {resp.status_code}: {resp.text[:150]}")
        return False

    data = resp.json()
    b64 = data.get("result", {}).get("image")
    if not b64:
        return False

    out_file.write_bytes(base64.b64decode(b64))
    # Resize/crop cleanly to 1080x1920 vertical Shorts format
    with Image.open(out_file) as img:
        img = img.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)
        img.save(out_file, "PNG")
    return True


def make_fallback_card(idx: int, out_file: Path):
    """Creates a clean gradient placeholder if Cloudflare keys are not set yet."""
    img = Image.new("RGB", (1080, 1920), (18, 22, 38))
    draw = ImageDraw.Draw(img)
    for y in range(0, 1920, 4):
        shade = int(20 + (y / 1920) * 55)
        draw.line([(0, y), (1080, y)], fill=(shade, 28, 70 + idx * 12))
    img.save(out_file, "PNG")


def main():
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    script = json.loads((BUILD_DIR / "script.json").read_text(encoding="utf-8"))

    for i, scene in enumerate(script["scenes"], start=1):
        out_file = SCENES_DIR / f"scene_{i:02d}.png"
        print(f"[STEP 2] Generating image {i}/{len(script['scenes'])}...")
        ok = generate_cloudflare_image(scene["image_prompt"], out_file)
        if not ok:
            print(f"  [INFO] Using clean gradient fallback for scene {i} (add Cloudflare keys for AI images)")
            make_fallback_card(i, out_file)

    print(f"[STEP 2 DONE] All {len(script['scenes'])} images ready in {SCENES_DIR}")


if __name__ == "__main__":
    main()
