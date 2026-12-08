#!/usr/bin/env python3
"""Replace MARKDOWN cells of an already-EXECUTED notebook without touching code cells or outputs.

Use this after the final Colab run to write the observation text (which must describe the
actual images in the outputs). Code cells, outputs and execution counts are preserved byte-for-byte.

Usage:
  python scripts/fill_markdown.py --nb runs/final/Pipeline_executed.ipynb \
      --out submission/Pipeline_submission_BFGAI_Budi-Santoso.ipynb \
      --by-heading "Guidance Scale Explanation" src/pipeline/obs_cfg.md \
      --by-heading "Inference Step Explanation" src/pipeline/obs_steps.md \
      --by-heading "Scheduler Comparation"      src/pipeline/obs_scheduler.md

  --by-index N FILE is also accepted (N = index in the executed notebook).
Rules enforced:
  * target must be a markdown cell;
  * the new text must keep the original first heading (so the template structure survives);
  * a heading may match exactly one cell.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _nbutil import headings, load_nb, save_nb, src, to_source_lines  # noqa: E402


def norm(s: str) -> str:
    return " ".join(s.lower().split())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nb", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--by-heading", nargs=2, action="append", default=[], metavar=("HEADING", "FILE"))
    ap.add_argument("--by-index", nargs=2, action="append", default=[], metavar=("INDEX", "FILE"))
    a = ap.parse_args()

    nb = load_nb(a.nb)
    cells = nb["cells"]
    errors = []
    done = []

    def replace(idx: int, path: str) -> None:
        c = cells[idx]
        if c.get("cell_type") != "markdown":
            errors.append(f"cell {idx} is {c.get('cell_type')}, refusing to edit")
            return
        new_text = open(path, encoding="utf-8").read()
        old_h = headings(src(c))
        new_h = headings(new_text)
        if old_h and (not new_h or norm(new_h[0][1]) != norm(old_h[0][1])):
            errors.append(f"cell {idx}: new text must keep the first heading '{old_h[0][1]}'")
            return
        c["source"] = to_source_lines(new_text)
        done.append((idx, path))

    for heading, path in a.by_heading:
        matches = [i for i, c in enumerate(cells)
                   if c.get("cell_type") == "markdown" and any(norm(heading) == norm(t) for _, t in headings(src(c)))]
        if len(matches) != 1:
            errors.append(f"heading '{heading}' matched {len(matches)} markdown cells (need exactly 1): {matches}")
            continue
        replace(matches[0], path)
    for idx, path in a.by_index:
        replace(int(idx), path)

    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    save_nb(nb, a.out)
    for idx, path in done:
        print(f"replaced markdown cell {idx} <- {path}")
    print(f"OK: wrote {a.out} (code cells/outputs untouched)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
