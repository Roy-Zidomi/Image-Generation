#!/usr/bin/env python3
"""Build submission/requirements.txt from the '=== LIBRARY VERSIONS ===' blocks printed by the EXECUTED notebooks.

This guarantees requirements.txt lists the versions that actually produced the outputs.
Local version labels (e.g. torch==2.9.0+cu126) are stripped so `pip install -r` works from PyPI.

Usage:
  python scripts/make_requirements.py runs/final/Pipeline_executed.ipynb runs/final/Streamlit_executed.ipynb \
      --out submission/requirements.txt
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _nbutil import iter_outputs, load_nb, output_text  # noqa: E402

BLOCK_RE = re.compile(r"=== LIBRARY VERSIONS ===\s*(.*?)\s*=== END ===", re.S)
LINE_RE = re.compile(r"^\s*([A-Za-z0-9_.\-]+)\s*==\s*([A-Za-z0-9_.\-+!]+)\s*$")
CANON = {"pillow": "Pillow", "streamlit_drawable_canvas": "streamlit-drawable-canvas"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notebooks", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pins: dict[str, str] = {}
    sources: dict[str, str] = {}
    for path in a.notebooks:
        nb = load_nb(path)
        text = "\n".join(output_text(o) for c in nb["cells"] if c.get("cell_type") == "code" for o in iter_outputs(c))
        blocks = BLOCK_RE.findall(text)
        if not blocks:
            print(f"ERROR: blok '=== LIBRARY VERSIONS ===' tidak ditemukan di {path} (sel pertama harus mencetaknya)")
            return 1
        for line in blocks[-1].splitlines():
            m = LINE_RE.match(line)
            if not m:
                continue
            name, ver = m.group(1), m.group(2).split("+")[0]
            key = name.lower().replace("_", "-")
            name = CANON.get(name.lower(), name)
            if key in pins and pins[key].split("==")[1] != ver:
                print(f"WARN: {name} beda versi antar notebook ({pins[key]} vs {ver}); dipakai yang terakhir ({os.path.basename(path)})")
            pins[key] = f"{name}=={ver}"
            sources[key] = os.path.basename(path)
    if "streamlit-drawable-canvas" in pins and pins["streamlit-drawable-canvas"] != "streamlit-drawable-canvas==0.8.0":
        print("WARN: template mewajibkan streamlit_drawable_canvas==0.8.0")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("# Versi library yang dipakai saat notebook dijalankan (Google Colab, GPU T4)\n")
        f.write("# Dihasilkan otomatis dari output notebook: " + ", ".join(sorted({os.path.basename(p) for p in a.notebooks})) + "\n")
        for key in sorted(pins):
            f.write(pins[key] + "\n")
    print(f"OK: {len(pins)} paket ditulis ke {a.out}")
    for key in sorted(pins):
        print("  ", pins[key])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
