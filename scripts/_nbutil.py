"""Shared helpers for the BFGAI kit scripts (no third-party deps required).

All scripts treat notebooks as plain JSON so they work without nbformat/jupyter.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterator

PLACEHOLDER = "________"
BASE64_RE = re.compile(r"data:image/[a-zA-Z]+;base64,[A-Za-z0-9+/=\s]+")
HEADING_RE = re.compile(r"^\s*(#{1,6})\s*(.+?)\s*$", re.MULTILINE)


def load_nb(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_nb(nb: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")


def src(cell: dict) -> str:
    s = cell.get("source", "")
    return "".join(s) if isinstance(s, list) else str(s)


def to_source_lines(text: str) -> list[str]:
    """Convert text to the nbformat 'list of lines' representation."""
    if text == "":
        return []
    lines = text.splitlines(keepends=True)
    return lines


def strip_base64(text: str) -> str:
    return BASE64_RE.sub("<BASE64_IMAGE>", text)


def clean_heading(text: str) -> str:
    """'## **Load Scheduler**' -> 'Load Scheduler'"""
    t = re.sub(r"[*`]", "", text)          # drop bold/italic/code markers, keep underscores
    t = re.sub(r"(^|\s)__|__($|\s)", " ", t)  # drop __bold__ markers only
    return t.strip().strip(":").strip()


def headings(md_text: str) -> list[tuple[int, str]]:
    out = []
    for m in HEADING_RE.finditer(md_text):
        level = len(m.group(1))
        title = clean_heading(m.group(2))
        if title:
            out.append((level, title))
    return out


def section_paths(nb: dict) -> list[tuple[str, str, str]]:
    """For every cell, return the (H1, H2, H3) heading path in effect at that cell."""
    h = ["", "", ""]
    paths = []
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "markdown":
            for level, title in headings(src(cell)):
                if level == 1:
                    h = [title, "", ""]
                elif level == 2:
                    h = [h[0], title, ""]
                elif level >= 3:
                    h = [h[0], h[1], title]
        paths.append((h[0], h[1], h[2]))
    return paths


def iter_outputs(cell: dict) -> Iterator[dict]:
    for o in cell.get("outputs", []) or []:
        yield o


def output_text(o: dict) -> str:
    t = o.get("output_type")
    if t == "stream":
        s = o.get("text", "")
        return "".join(s) if isinstance(s, list) else str(s)
    if t in ("execute_result", "display_data"):
        data = o.get("data", {})
        s = data.get("text/plain", "")
        return "".join(s) if isinstance(s, list) else str(s)
    if t == "error":
        return f"{o.get('ename')}: {o.get('evalue')}\n" + "\n".join(o.get("traceback", []))
    return ""


def image_payloads(cell: dict) -> list[tuple[str, str]]:
    """Return [(mime, base64data)] for every image output of a cell."""
    res = []
    for o in iter_outputs(cell):
        if o.get("output_type") in ("execute_result", "display_data"):
            data = o.get("data", {})
            for mime in ("image/png", "image/jpeg"):
                if mime in data:
                    payload = data[mime]
                    payload = "".join(payload) if isinstance(payload, list) else payload
                    res.append((mime, payload))
    return res


def python_body(code: str) -> tuple[str, str | None]:
    """Return (python_source, writefile_target).

    - For a '%%writefile [-a] name' cell, returns the body (pure python file content) and the target name.
    - Otherwise strips IPython line magics / shell escapes (lines starting with '!' or '%'),
      replacing them with 'pass' to keep indentation valid.
    """
    lines = code.splitlines()
    first = lines[0].strip() if lines else ""
    if first.startswith("%%writefile"):
        parts = first.split()
        target = parts[-1] if len(parts) > 1 else None
        return "\n".join(lines[1:]) + "\n", target
    if first.startswith("%%"):
        # other cell magics (e.g. %%capture, %%time): drop the magic line, keep body
        lines = lines[1:]
    out = []
    for ln in lines:
        stripped = ln.lstrip()
        if stripped.startswith("!") or stripped.startswith("%"):
            indent = ln[: len(ln) - len(stripped)]
            out.append(f"{indent}pass  # magic: {stripped[:60]}")
        else:
            out.append(ln)
    return "\n".join(out) + "\n", None


def writefile_mode(code: str) -> str | None:
    first = code.splitlines()[0].strip() if code.strip() else ""
    if not first.startswith("%%writefile"):
        return None
    return "append" if " -a" in f" {first} " or "--append" in first else "write"
