#!/usr/bin/env python3
"""Extract every image output (and the text output) of an EXECUTED notebook into a folder for visual review.

Usage:
  python scripts/extract_outputs.py runs/final/Pipeline_executed.ipynb --out runs/final/extracted_pipeline
Creates:
  <out>/cellNN_<section-slug>_kK.png   one file per image output
  <out>/INDEX.md                        table: cell, section, images, first lines of text output
Then look at the PNGs (Claude Code can open images with its Read tool) and judge them against
docs/02_RUBRIC_MATRIX.md (visual checks V-*).
"""
from __future__ import annotations

import argparse
import base64
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _nbutil import image_payloads, iter_outputs, load_nb, output_text, section_paths, src  # noqa: E402


def slug(s: str, n: int = 40) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:n] or "section"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notebook")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    nb = load_nb(a.notebook)
    os.makedirs(a.out, exist_ok=True)
    paths = section_paths(nb)
    rows = ["| cell | section | images | text output (awal) |", "|---|---|---|---|"]
    total = 0
    for i, c in enumerate(nb["cells"]):
        if c.get("cell_type") != "code" or not src(c).strip():
            continue
        sec = " > ".join(p for p in paths[i][1:] if p) or paths[i][0]
        files = []
        for k, (mime, payload) in enumerate(image_payloads(c)):
            ext = "png" if mime == "image/png" else "jpg"
            fn = f"cell{i:02d}_{slug(sec)}_k{k}.{ext}"
            with open(os.path.join(a.out, fn), "wb") as f:
                f.write(base64.b64decode(payload))
            files.append(fn)
            total += 1
        txt = " / ".join(
            ln.strip() for o in iter_outputs(c) for ln in output_text(o).splitlines()
            if ln.strip() and "data:image" not in ln
        )
        txt = (txt[:160] + "…") if len(txt) > 160 else txt
        txt = txt.replace("|", "\\|")
        rows.append(f"| {i} | {sec} | {', '.join(files) or '-'} | {txt or '-'} |")
    with open(os.path.join(a.out, "INDEX.md"), "w", encoding="utf-8") as f:
        f.write(f"# Output extract: {os.path.basename(a.notebook)}\n\n" + "\n".join(rows) + "\n")
    print(f"OK: {total} gambar diekstrak ke {a.out} (lihat INDEX.md)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
