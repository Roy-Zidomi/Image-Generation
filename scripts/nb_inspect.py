#!/usr/bin/env python3
"""Inspect a notebook without drowning in base64 images.

Usage:
  python scripts/nb_inspect.py NOTEBOOK                 # one line per cell (index, type, section, outputs)
  python scripts/nb_inspect.py NOTEBOOK --cell 12       # full source + text outputs of cell 12
  python scripts/nb_inspect.py NOTEBOOK --full          # full source of every cell
  python scripts/nb_inspect.py NOTEBOOK --placeholders  # list cells that still contain '________'
"""
from __future__ import annotations

import argparse
import os
import signal
import sys

if hasattr(signal, "SIGPIPE"):
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # allow piping into `head`

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _nbutil import (PLACEHOLDER, image_payloads, iter_outputs, load_nb,  # noqa: E402
                     output_text, section_paths, src, strip_base64)


def summarize(nb: dict) -> None:
    paths = section_paths(nb)
    print(f"nbformat {nb.get('nbformat')}.{nb.get('nbformat_minor')} | cells: {len(nb['cells'])}")
    print(f"metadata keys: {list(nb.get('metadata', {}).keys())}")
    print("-" * 100)
    for i, cell in enumerate(nb["cells"]):
        t = cell.get("cell_type")
        s = strip_base64(src(cell))
        first = next((ln.strip() for ln in s.splitlines() if ln.strip()), "<empty>")
        if len(first) > 70:
            first = first[:67] + "..."
        outs = list(iter_outputs(cell))
        n_img = len(image_payloads(cell))
        n_err = sum(1 for o in outs if o.get("output_type") == "error")
        ec = cell.get("execution_count")
        ph = " PLACEHOLDER" if PLACEHOLDER in s else ""
        sec = " > ".join(p for p in paths[i] if p)
        extra = ""
        if t == "code":
            extra = f" exec={ec} outs={len(outs)} img={n_img} err={n_err}"
        print(f"[{i:02d}] {t:8s}{extra}{ph}\n      first: {first}\n      section: {sec}")


def show_cell(nb: dict, idx: int) -> None:
    cell = nb["cells"][idx]
    print(f"=== cell {idx} ({cell.get('cell_type')}) exec={cell.get('execution_count')} ===")
    print(strip_base64(src(cell)))
    for k, o in enumerate(iter_outputs(cell)):
        t = o.get("output_type")
        txt = output_text(o)
        if len(txt) > 3000:
            txt = txt[:3000] + "\n...<truncated>"
        mimes = list(o.get("data", {}).keys()) if "data" in o else []
        print(f"--- output {k}: {t} {mimes}")
        if txt:
            print(txt)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("notebook")
    ap.add_argument("--cell", type=int)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--placeholders", action="store_true")
    a = ap.parse_args()
    nb = load_nb(a.notebook)
    if a.cell is not None:
        show_cell(nb, a.cell)
    elif a.full:
        for i in range(len(nb["cells"])):
            show_cell(nb, i)
    elif a.placeholders:
        found = False
        for i, cell in enumerate(nb["cells"]):
            if PLACEHOLDER in src(cell):
                found = True
                n = src(cell).count(PLACEHOLDER)
                kind = cell.get("cell_type")
                note = "" if kind == "code" else "  (markdown: instruksi template, abaikan)"
                print(f"cell {i} [{kind}]: {n} placeholder(s){note}")
        if not found:
            print("no placeholders")
    else:
        summarize(nb)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
