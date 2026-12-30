# AI YouTube Shorts Auto-Factory (Beginner Starter)

Generate & upload **100% automated YouTube Shorts** every single day for **₹0 / $0** using Google Gemini, Cloudflare Workers AI, Edge-TTS, FFmpeg, and GitHub Actions!

---

## How It Works (4 Simple Steps)

```text
[1_write_script.py]  -->  [2_make_images.py]  -->  [3_make_voice_and_video.py]  -->  [4_upload_youtube.py]
  Topic -> Script          Script -> 9:16 HD        Voice + Zoom + FFmpeg MP4         Upload + Affiliate
   (Gemini Free)          (Cloudflare Free)              (Edge-TTS Free)               (YouTube API)
```

---

## Quick Setup (5 Minutes — Zero Cost)

### Step 1: Fork & Clone This Repo
Click **Fork** (top right on GitHub) to copy this repo to your own GitHub account, or clone it locally:
```bash
git clone https://github.com/Mukil630/yt-auto-factory-starter.git
cd yt-auto-factory-starter
pip install -r requirements.txt
```
*(Make sure `ffmpeg` is installed on your PC.)*

### Step 2: Get Your Free API Keys
1. **Google Gemini API Key** (Free): Go to [Google AI Studio](https://aistudio.google.com/) -> Create API Key.
2. **Cloudflare Workers AI** (10,000 Free Neurons/day): Go to [Cloudflare Dashboard](https://dash.cloudflare.com/) -> Workers & Pages -> AI -> Get Account ID & API Token.
3. **YouTube OAuth Token** (Free): Enable **YouTube Data API v3** in Google Cloud Console, download `client_secret.json`, and run:
   ```bash
   python setup_youtube_oauth.py
   ```

### Step 3: Test Locally (Safe Mode — No Upload)
```bash
cp .env.example .env
# Add your GEMINI_API_KEY and Cloudflare keys in .env
python run_factory.py "3 AI Tools That Feel Illegal to Know" --no-upload
```
Your rendered vertical video will be ready at `build/output_short.mp4`!

### Step 4: Turn On 24/7 Cloud Autopilot (GitHub Actions)
In your forked GitHub repo, go to **Settings -> Secrets and variables -> Actions** and add:
| Secret Name | Value |
| :--- | :--- |
| `GEMINI_API_KEY` | Your Google AI Studio key |
| `CLOUDFLARE_ACCOUNT_ID` | Your Cloudflare Account ID |
| `CLOUDFLARE_API_TOKEN` | Your Cloudflare API Token |
| `YOUTUBE_TOKEN_JSON` | Full JSON contents of `youtube_token.json` |

Then open the **Actions** tab -> click **Daily Auto YouTube Short Factory** -> **Run workflow**!
By default `YOUTUBE_PRIVACY` is `"private"` so you can preview every Short before making it `"public"`.

---

## Affiliate Monetization (`affiliates.json`)
Edit `affiliates.json` with your own Amazon / SaaS / Gumroad affiliate links. Step 4 automatically adds matching links to your video description & posts a CTA comment!
