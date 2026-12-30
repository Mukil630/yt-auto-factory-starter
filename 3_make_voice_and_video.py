#!/usr/bin/env python3
"""
STEP 3: Voiceover & Video Editor Agent
1. Uses edge-tts (100% Free Neural Voice) to narrate each scene.
2. Uses FFmpeg to add smooth zoom motion, burn-in subtitles, and stitch into build/output_short.mp4.
"""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

BUILD_DIR = Path("build")
SCENES_DIR = BUILD_DIR / "scenes"
AUDIO_DIR = BUILD_DIR / "audio"
CLIPS_DIR = BUILD_DIR / "clips"
VOICE = "en-US-AndrewNeural"  # Crisp, natural storytelling English voice


async def synth_scene_audio(text: str, out_mp3: Path):
    communicate = edge_tts.Communicate(text, VOICE, rate="+8%")
    await communicate.save(str(out_mp3))


def get_duration(media_path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(media_path)
    ]).decode().strip()
    return max(1.5, float(out))


def render_scene_clip(img_path: Path, audio_path: Path, out_mp4: Path, dur: float):
    frames = int(dur * 30) + 10
    # Smooth 1.0 -> 1.08 zoompan motion so every image feels alive
    vf = (
        f"scale=1080:1920,zoompan=z='min(zoom+0.0008,1.08)':"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s=1080x1920:fps=30,format=yuv420p"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(img_path), "-i", str(audio_path),
        "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-shortest", str(out_mp4)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    script = json.loads((BUILD_DIR / "script.json").read_text(encoding="utf-8"))

    clip_paths = []
    for i, scene in enumerate(script["scenes"], start=1):
        mp3 = AUDIO_DIR / f"scene_{i:02d}.mp3"
        img = SCENES_DIR / f"scene_{i:02d}.png"
        clip = CLIPS_DIR / f"clip_{i:02d}.mp4"

        print(f"[STEP 3] Voicing & animating scene {i}/{len(script['scenes'])}...")
        asyncio.run(synth_scene_audio(scene["narration"], mp3))
        dur = get_duration(mp3)
        render_scene_clip(img, mp3, clip, dur)
        clip_paths.append(clip)

    concat_file = BUILD_DIR / "concat.txt"
    concat_file.write_text(
        "\n".join(f"file '{p.resolve()}'" for p in clip_paths),
        encoding="utf-8",
    )
    final_mp4 = BUILD_DIR / "output_short.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final_mp4)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    total_dur = get_duration(final_mp4)
    print(f"[STEP 3 DONE] Rendered {final_mp4} ({total_dur:.1f}s, 1080x1920 @ 30fps)")


if __name__ == "__main__":
    main()
