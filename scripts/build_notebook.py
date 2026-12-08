#!/usr/bin/env python3
"""Build a submission notebook from an (untouched) template + cell source files.

Why: the template's markdown (headings, instructions, embedded reference images) must stay intact,
while code cells are written as normal files you can lint/compile/test. This script injects them.

Cell files (in --cells and optional --overlay dirs):
  cell_07.py                    -> replace the source of TEMPLATE code cell 7
  cell_13.md                    -> replace the source of TEMPLATE markdown cell 13 (only if 13 in --allow-md)
  insert_after_07_a_note.md     -> insert a NEW markdown cell after template cell 7
  insert_after_50_b_versions.py -> insert a NEW code cell after template cell 50 (sorted by the token after the index)
  insert_before_00_a_title.md   -> insert a NEW cell before template cell 0
Files whose name starts with '_' or that are README* are ignored.

Usage:
  python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb \
      --cells src/pipeline --out submission/Pipeline_submission_BFGAI_Budi-Santoso.ipynb
  # exploration build = same cells + overlay of extra inserted cells
  python scripts/build_notebook.py --template ... --cells src/pipeline --overlay src/exploration \
      --out runs/exploration/Exploration_BFGAI.ipynb

Exit code 1 on any error (type mismatch, forbidden markdown edit, leftover '________' in code, unknown index).
"""
from __future__ import annotations

import argparse
import copy
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _nbutil import PLACEHOLDER, load_nb, save_nb, src, to_source_lines  # noqa: E402

REPLACE_RE = re.compile(r"^cell_(\d{1,3})\.(py|md)$")
INSERT_RE = re.compile(r"^insert_(after|before)_(\d{1,3})_([A-Za-z0-9]+)(?:_[^.]*)?\.(py|md)$")


def new_cell(kind: str, text: str, meta: dict) -> dict:
    cell = {"cell_type": kind, "metadata": meta, "source": to_source_lines(text)}
    if kind == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
    return cell


def collect(dirpath: Path, n_cells: int, errors: list[str]):
    replaces: dict[int, Path] = {}
    inserts: dict[tuple[str, int], list[tuple[str, Path]]] = {}
    if not dirpath.exists():
        errors.append(f"directory not found: {dirpath}")
        return replaces, inserts
    for f in sorted(dirpath.iterdir()):
        if not f.is_file() or f.name.startswith("_") or f.name.lower().startswith("readme"):
            continue
        m = REPLACE_RE.match(f.name)
        if m:
            idx = int(m.group(1))
            if idx >= n_cells:
                errors.append(f"{f.name}: template has only {n_cells} cells")
                continue
            replaces[idx] = f
            continue
        m = INSERT_RE.match(f.name)
        if m:
            where, idx, order, _ext = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            if idx >= n_cells:
                errors.append(f"{f.name}: template has only {n_cells} cells")
                continue
            inserts.setdefault((where, idx), []).append((order, f))
            continue
        errors.append(f"unrecognised file name (expected cell_NN.py|md or insert_after_NN_x_slug.py|md): {f.name}")
    for k in inserts:
        inserts[k].sort(key=lambda t: (t[0], t[1].name))
    return replaces, inserts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", required=True)
    ap.add_argument("--cells", required=True, help="dir with cell_NN.* / insert_* files")
    ap.add_argument("--overlay", action="append", default=[], help="extra dir(s) applied after --cells")
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-md", default="", help="comma-separated template indices of markdown cells that may be replaced")
    ap.add_argument("--allow-placeholders", action="store_true")
    ap.add_argument("--strict", action="store_true", help="fail if any template code cell stays empty")
    a = ap.parse_args()

    tpl = load_nb(a.template)
    cells = tpl["cells"]
    n = len(cells)
    allow_md = {int(x) for x in a.allow_md.split(",") if x.strip()}
    errors: list[str] = []
    warnings: list[str] = []

    replaces, inserts = collect(Path(a.cells), n, errors)
    for ov in a.overlay:
        r2, i2 = collect(Path(ov), n, errors)
        for k, v in r2.items():
            replaces[k] = v  # overlay wins
        for k, v in i2.items():
            inserts.setdefault(k, []).extend(v)
            inserts[k].sort(key=lambda t: (t[0], t[1].name))

    out_cells = []
    for i, cell in enumerate(cells):
        for _order, f in inserts.get(("before", i), []):
            kind = "code" if f.suffix == ".py" else "markdown"
            out_cells.append(new_cell(kind, f.read_text(encoding="utf-8"), {"bfgai": {"inserted_before": i, "file": f.name}}))

        c = copy.deepcopy(cell)
        c.setdefault("metadata", {})
        c["metadata"]["bfgai"] = {"template_index": i}
        if i in replaces:
            f = replaces[i]
            kind = "code" if f.suffix == ".py" else "markdown"
            if kind != c["cell_type"]:
                errors.append(f"{f.name}: template cell {i} is {c['cell_type']}, file is {kind}")
            elif kind == "markdown" and i not in allow_md:
                errors.append(f"{f.name}: markdown cell {i} is protected (pass --allow-md {i} if intended)")
            else:
                c["source"] = to_source_lines(f.read_text(encoding="utf-8"))
                c["metadata"]["bfgai"]["file"] = f.name
        if c["cell_type"] == "code":
            c["outputs"] = []
            c["execution_count"] = None
            if not src(c).strip():
                msg = f"template code cell {i} is still empty"
                (errors if a.strict else warnings).append(msg)
        out_cells.append(c)

        for _order, f in inserts.get(("after", i), []):
            kind = "code" if f.suffix == ".py" else "markdown"
            out_cells.append(new_cell(kind, f.read_text(encoding="utf-8"), {"bfgai": {"inserted_after": i, "file": f.name}}))

    if not a.allow_placeholders:
        for j, c in enumerate(out_cells):
            if c["cell_type"] == "code" and PLACEHOLDER in src(c):
                errors.append(f"output cell {j}: code still contains '{PLACEHOLDER}'")

    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1

    out = {k: copy.deepcopy(v) for k, v in tpl.items() if k != "cells"}
    out["cells"] = out_cells
    save_nb(out, a.out)
    n_code = sum(1 for c in out_cells if c["cell_type"] == "code")
    print(f"OK: wrote {a.out} | cells={len(out_cells)} (code={n_code}) | replaced={len(replaces)} "
          f"| inserted={sum(len(v) for v in inserts.values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
