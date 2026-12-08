#!/usr/bin/env python3
"""DRY-RUN a built notebook on CPU with fake torch/diffusers/transformers (no GPU, no downloads).

Catches glue-code bugs (NameError, wrong kwargs, wrong image sizes, missing variables) BEFORE spending a
Colab run. It cannot judge image quality — the fakes return noise images.

Usage:
  python tests/run_notebook_with_fakes.py submission/Pipeline_submission_BFGAI_X.ipynb
  python tests/run_notebook_with_fakes.py runs/exploration/Exploration_BFGAI.ipynb --keep-tmp
Exit code 0 = every code cell executed without exception.
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
import traceback
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, HERE)

import fakes  # noqa: E402
from _nbutil import load_nb, python_body, src  # noqa: E402


def run(nb_path: str, workdir: str | None = None, monkeypatch=None, verbose: bool = True) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fakes.install(monkeypatch)
    nb = load_nb(nb_path)
    ns: dict = {"__name__": "__main__"}
    old = os.getcwd()
    tmp = workdir or tempfile.mkdtemp(prefix="bfgai_dryrun_")
    os.makedirs(tmp, exist_ok=True)
    os.chdir(tmp)
    warnings.filterwarnings("ignore")
    try:
        for i, cell in enumerate(nb["cells"]):
            if cell.get("cell_type") != "code" or not src(cell).strip():
                continue
            body, target = python_body(src(cell))
            if target:   # %%writefile cell -> write the file like IPython would
                mode = "a" if " -a" in src(cell).splitlines()[0] else "w"
                with open(target, mode, encoding="utf-8") as f:
                    f.write(body)
                continue
            try:
                exec(compile(body, f"<cell {i}>", "exec"), ns)
            except Exception:
                print(f"\n[DRY-RUN FAIL] cell {i}\n" + "-" * 60 + f"\n{body[:800]}\n" + "-" * 60)
                traceback.print_exc()
                raise
            finally:
                plt.close("all")
            if verbose:
                print(f"[ok] cell {i}")
    finally:
        os.chdir(old)
    ns["__workdir__"] = tmp
    return ns


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notebook")
    ap.add_argument("--keep-tmp", action="store_true")
    a = ap.parse_args()
    try:
        ns = run(a.notebook)
    except Exception:
        return 1
    print(f"\nDRY-RUN OK: semua sel kode berjalan dengan fakes. workdir: {ns['__workdir__']}")
    print(f"pemanggilan pipeline tercatat: {sum(1 for c in fakes.CALLS if c['op'] == 'call')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
