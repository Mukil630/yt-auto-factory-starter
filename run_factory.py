#!/usr/bin/env python3
"""
ONE-CLICK RUNNER: Runs all 4 steps in sequence!
Usage:
  python run_factory.py "3 AI Tools That Feel Illegal to Know"
  python run_factory.py --no-upload   (render locally without uploading)
"""
import subprocess
import sys


def run_step(cmd: list[str]):
    print(f"\n>>> Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main():
    args = [a for a in sys.argv[1:] if a != "--no-upload"]
    no_upload = "--no-upload" in sys.argv[1:]

    step1 = [sys.executable, "1_write_script.py"] + args
    run_step(step1)
    run_step([sys.executable, "2_make_images.py"])
    run_step([sys.executable, "3_make_voice_and_video.py"])

    if no_upload:
        print("\n[DONE] Video rendered at build/output_short.mp4 (--no-upload skipped YouTube upload).")
    else:
        run_step([sys.executable, "4_upload_youtube.py"])
        print("\n[ALL DONE] Short generated and uploaded to YouTube!")


if __name__ == "__main__":
    main()
