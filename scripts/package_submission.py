#!/usr/bin/env python3
"""Validate the 4 deliverables and build BFGAI_<Nama>.zip exactly as the brief requires.

Expected in --src (default: submission/):
  Pipeline_submission_BFGAI_<Nama>.ipynb
  Streamlit_submission_BFGAI_<Nama>.ipynb
  video_demo_aplikasi_BFGAI.mp4
  requirements.txt

Usage:
  python scripts/package_submission.py --name Budi-Santoso
  python scripts/package_submission.py --name Budi-Santoso --layout folder   # zip contains BFGAI_<Nama>/...
Default layout 'root' mirrors the tree in the brief (the 4 files directly inside the zip).
Runs validate_notebook.py (post stage) and check_video.py first; refuses to package on FAIL
unless --force is given.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def run(cmd: list[str]) -> int:
    print("\n$ " + " ".join(cmd))
    return subprocess.run(cmd).returncode


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help="nama peserta tanpa spasi, mis. Budi-Santoso")
    ap.add_argument("--src", default=os.path.join(ROOT, "submission"))
    ap.add_argument("--out")
    ap.add_argument("--layout", choices=["root", "folder"], default="root")
    ap.add_argument("--skip-validate", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", a.name):
        print("ERROR: --name hanya huruf/angka dipisah '-', tanpa spasi (contoh: Budi-Santoso)")
        return 1
    files = {
        "pipeline": f"Pipeline_submission_BFGAI_{a.name}.ipynb",
        "streamlit": f"Streamlit_submission_BFGAI_{a.name}.ipynb",
        "video": "video_demo_aplikasi_BFGAI.mp4",
        "req": "requirements.txt",
    }
    missing = [f for f in files.values() if not os.path.isfile(os.path.join(a.src, f))]
    if missing:
        print("ERROR: file belum ada di", a.src, "->", missing)
        return 1

    failed = False
    if not a.skip_validate:
        tpl_p = os.path.join(ROOT, "templates", "Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb")
        tpl_s = os.path.join(ROOT, "templates", "Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb")
        py = sys.executable
        failed |= run([py, os.path.join(HERE, "validate_notebook.py"), os.path.join(a.src, files["pipeline"]),
                       "--kind", "pipeline", "--stage", "post", "--template", tpl_p]) != 0
        failed |= run([py, os.path.join(HERE, "validate_notebook.py"), os.path.join(a.src, files["streamlit"]),
                       "--kind", "streamlit", "--stage", "post", "--template", tpl_s]) != 0
        failed |= run([py, os.path.join(HERE, "check_video.py"), os.path.join(a.src, files["video"])]) != 0
        req = open(os.path.join(a.src, files["req"]), encoding="utf-8").read()
        for pkg in ["diffusers", "transformers", "torch", "streamlit", "streamlit-drawable-canvas", "pyngrok"]:
            if not re.search(rf"^{re.escape(pkg)}==", req, re.M | re.I):
                print(f"[FAIL] requirements.txt tidak memuat {pkg}==<versi>")
                failed = True
    if failed and not a.force:
        print("\nPACKAGING DIBATALKAN: perbaiki FAIL di atas (atau --force jika Anda yakin).")
        return 1

    out = a.out or os.path.join(a.src, f"BFGAI_{a.name}.zip")
    if os.path.exists(out):
        os.remove(out)
    prefix = f"BFGAI_{a.name}/" if a.layout == "folder" else ""
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for f in files.values():
            z.write(os.path.join(a.src, f), arcname=prefix + f)
    print(f"\nOK: {out}")
    total = 0
    with zipfile.ZipFile(out) as z:
        for info in z.infolist():
            total += info.compress_size
            print(f"  {info.filename:55s} {info.file_size / 1e6:8.2f} MB")
    print(f"  ukuran zip: {os.path.getsize(out) / 1e6:.1f} MB")
    if os.path.getsize(out) > 100e6:
        print("  WARN: zip > 100 MB — cek batas unggah di halaman submission; kecilkan video (--max-width 1280 --crf 28).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
