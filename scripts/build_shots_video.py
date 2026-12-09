"""Build a short, narrated video from real screenshots of Claude (set up and use the Ideas2IT_ResumeBuilder skill).

    python scripts/build_shots_video.py [shots_folder]     default folder: ~/Downloads/Shots (S1.png ... S9.png, in order)

Writes docs/video/ideas2it_resume_builder_setup_and_use.mp4 (git-ignored). Narration text (SLIDES below, no data) goes to
Microsoft's online voice service through edge-tts. The screenshots are shown as given, so check them for anything private first.
Needs: pip install imageio-ffmpeg edge-tts playwright
"""
from __future__ import annotations

import base64
import html
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import record_skill_video as rv  # noqa: E402  (voice and ffmpeg helpers)

rv.VOICE, rv.RATE = "en-IN-NeerjaNeural", "+14%"  # a bit faster than the first video
OUT = rv.OUT / "ideas2it_resume_builder_setup_and_use.mp4"
HOLD = 0.35

SLIDES = [  # (screenshot, title, narration)
    ("S1", "1 of 9  Open Plugins, then Add", "Here is how to set up and use the Ideas2IT Resume Builder skill. In Claude, open Plugins, choose Add, then Upload plugin."),
    ("S2", "2 of 9  Choose the zip and upload", "Pick the ideas2it resume builder zip and click Upload."),
    ("S3", "3 of 9  It is added", "The skill is added. It only adds instructions for Claude."),
    ("S4", "4 of 9  Start with the skill name", "To use it, start a chat with slash ideas2it resume builder, and say what you want."),
    ("S5", "5 of 9  First, pick the match level", "Claude first asks for the match level. Pick Mirror, Bridge or Summit. No typing."),
    ("S6", "6 of 9  Attach the JD and the resume", "Then attach the job description and the candidate's resume."),
    ("S7", "7 of 9  Tick the skills you really have", "It shows what the resume already has, and asks which missing skills you really have. Just tick them."),
    ("S8", "8 of 9  Pick the project for each skill", "Then pick the project each skill belongs to."),
    ("S9", "9 of 9  Review the tailored resume", "You get the tailored Word resume, the gaps, and a note of every change. Read every line, then send it to the candidate to approve."),
]

PAGE = """<html><body style="margin:0;width:1920px;height:1080px;background:#f3f6fb;font-family:'Segoe UI',Arial,sans-serif;position:relative">
<div style="height:96px;background:#0c2c5a;display:flex;align-items:center;padding:0 56px;gap:24px">
<div style="background:#f87d39;color:#fff;font-weight:700;font-size:30px;padding:8px 22px;border-radius:30px">%(step)s</div>
<div style="color:#fff;font-size:40px;font-weight:600;letter-spacing:-.5px">%(title)s</div></div>
<div style="position:absolute;top:96px;bottom:0;left:0;right:0;display:grid;place-items:center">
<img src="data:image/png;base64,%(img)s" style="border-radius:14px;box-shadow:0 18px 50px #00132d40;border:1px solid #d2dce6;background:#fff"></div>
<div style="position:absolute;right:40px;bottom:14px;color:#455d74;font-size:22px">Ideas2IT_ResumeBuilder</div>
</body></html>"""


def sharp(src: Path, dst: Path, box: tuple[int, int] = (1840, 930)) -> str:
    """Scale the screenshot to fit the slide with Lanczos resampling (clearer than the browser's), never more than 1.6x up."""
    from PIL import Image

    im = Image.open(src).convert("RGB")
    scale = min(box[0] / im.width, box[1] / im.height, 1.6)
    if scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    im.save(dst)
    return base64.b64encode(dst.read_bytes()).decode()


def build(folder: Path) -> Path:
    work = Path(tempfile.mkdtemp())
    segments: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        for i, (shot, title, text) in enumerate(SLIDES, start=1):
            img = sharp(folder / f"{shot}.png", work / f"fit{i}.png")
            step, _, rest = title.partition("  ")
            page.set_content(PAGE % {"step": html.escape(step), "title": html.escape(rest), "img": img})
            png = work / f"slide{i}.png"
            page.screenshot(path=str(png))
            audio, seconds = rv.narration_clip(text)
            seg = work / f"seg{i}.mp4"
            subprocess.run([rv.ffmpeg_exe(), "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(png), "-i", str(audio),
                            "-af", f"apad=pad_dur={HOLD}", "-t", f"{seconds + HOLD:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", str(seg)], check=True)
            segments.append(seg)
        browser.close()
    listing = work / "list.txt"
    listing.write_text("".join(f"file '{s.as_posix()}'\n" for s in segments), encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([rv.ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy",
                    "-movflags", "+faststart", str(OUT)], check=True)
    return OUT


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads" / "Shots"
    target = build(folder)
    print(f"wrote {target} ({rv.audio_seconds(target):.0f} seconds)")
