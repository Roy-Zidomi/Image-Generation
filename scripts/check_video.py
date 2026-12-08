#!/usr/bin/env python3
"""Check (and optionally convert) the demo video with ffprobe/ffmpeg.

Rules for this submission (see reference/submission_brief.md):
  * format .mp4 (H.264 video recommended for maximum compatibility)
  * duration: brief says 30 s – 2 min, rubric says 1–5 min  ->  target 60–120 s (satisfies both)
  * final name: video_demo_aplikasi_BFGAI.mp4

Usage:
  python scripts/check_video.py runs/video/rekaman.mov
  python scripts/check_video.py runs/video/rekaman.mov --convert-to submission/video_demo_aplikasi_BFGAI.mp4
  python scripts/check_video.py runs/video/rekaman.mp4 --convert-to submission/video_demo_aplikasi_BFGAI.mp4 \
      --start 3 --end 118 --max-width 1920
Exit code 1 if the (final) file breaks a rule.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys

MIN_S, MAX_S = 60.0, 120.0


def probe(path: str) -> dict:
    if not shutil.which("ffprobe"):
        raise SystemExit("ffprobe tidak ditemukan. Install ffmpeg (macOS: brew install ffmpeg | Windows: winget install ffmpeg | Linux: apt install ffmpeg)")
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def summarize(path: str) -> tuple[dict, list[str], list[str]]:
    info = probe(path)
    fmt = info.get("format", {})
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(fmt.get("duration", 0) or 0)
    size_mb = os.path.getsize(path) / 1e6
    facts = {
        "file": path, "duration_s": round(dur, 1), "container": fmt.get("format_name"),
        "video_codec": v.get("codec_name"), "resolution": f"{v.get('width')}x{v.get('height')}",
        "audio": a.get("codec_name") if a else None, "size_mb": round(size_mb, 1),
    }
    fails, warns = [], []
    if not path.lower().endswith(".mp4") or "mp4" not in (fmt.get("format_name") or ""):
        fails.append("bukan file .mp4 (gunakan --convert-to)")
    if v.get("codec_name") != "h264":
        warns.append(f"codec video {v.get('codec_name')} — H.264 paling aman diputar reviewer (gunakan --convert-to)")
    if dur < MIN_S:
        fails.append(f"durasi {dur:.1f}s < {MIN_S:.0f}s (rubrik minta 1–5 menit, brief 30 dtk–2 menit → targetkan 60–120 dtk)")
    if dur > MAX_S:
        fails.append(f"durasi {dur:.1f}s > {MAX_S:.0f}s (brief maksimal 2 menit) — potong dengan --start/--end")
    if size_mb > 100:
        warns.append(f"ukuran {size_mb:.0f} MB besar — pertimbangkan --max-width 1280 atau --crf 28")
    return facts, fails, warns


def convert(src: str, dst: str, start: float | None, end: float | None, max_width: int | None, crf: int) -> None:
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg tidak ditemukan.")
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    cmd = ["ffmpeg", "-y"]
    if start is not None:
        cmd += ["-ss", str(start)]
    if end is not None:
        cmd += ["-to", str(end)]
    cmd += ["-i", src]
    vf = []
    if max_width:
        vf.append(f"scale='min({max_width},iw)':-2")
    if vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", dst]
    print("RUN:", " ".join(cmd))
    subprocess.run(cmd, check=True, capture_output=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--convert-to")
    ap.add_argument("--start", type=float, help="detik awal yang dipertahankan (potong bagian awal)")
    ap.add_argument("--end", type=float, help="detik akhir (potong setelahnya)")
    ap.add_argument("--max-width", type=int)
    ap.add_argument("--crf", type=int, default=23)
    a = ap.parse_args()

    target = a.video
    if a.convert_to:
        convert(a.video, a.convert_to, a.start, a.end, a.max_width, a.crf)
        target = a.convert_to
    facts, fails, warns = summarize(target)
    for k, v in facts.items():
        print(f"{k:12s}: {v}")
    if a.convert_to and os.path.basename(target) != "video_demo_aplikasi_BFGAI.mp4":
        warns.append("nama file final harus video_demo_aplikasi_BFGAI.mp4")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    if not fails:
        print("[PASS] video memenuhi aturan format & durasi")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
