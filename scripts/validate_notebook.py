#!/usr/bin/env python3
"""Rubric-oriented static/post-run validator for the two BFGAI submission notebooks.

Usage:
  # before sending to Colab (code only)
  python scripts/validate_notebook.py submission/Pipeline_submission_BFGAI_X.ipynb --kind pipeline --stage pre \
      --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb
  # after the Colab run (downloaded .ipynb WITH outputs)
  python scripts/validate_notebook.py runs/final/Pipeline_submission_BFGAI_X.ipynb --kind pipeline --stage post \
      --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb
  # same for --kind streamlit

Prints one line per check: [PASS]/[WARN]/[FAIL] <ID> <message>. Exit code 1 if any FAIL.
IDs map to docs/02_RUBRIC_MATRIX.md. This script cannot judge image CONTENT — that is a visual
review step (see docs/11_QA_CHECKLIST.md). It only proves the structure/evidence exists.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _nbutil import (PLACEHOLDER, clean_heading, headings, image_payloads,  # noqa: E402
                     iter_outputs, load_nb, output_text, python_body, section_paths, src,
                     writefile_mode)

NEG_PROMPT = ("photorealistic, realistic, photograph, 3d render, messy, blurry, low quality, bad art, "
              "ugly, sketch, grainy, unfinished, chromatic aberration")
BASE_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"
INPAINT_ID = "stable-diffusion-v1-5/stable-diffusion-inpainting"
OBS_HEADINGS = ["Guidance Scale Explanation", "Inference Step Explanation", "Scheduler Comparation"]
TEMPLATE_PLACEHOLDER_SENTENCES = ["Jelaskan karakteristik gambar", "Jelaskan perbedaan yang terlihat"]
TOKEN_RES = [
    re.compile(r"\b[0-9A-Za-z]{20,}_[0-9A-Za-z]{20,}\b"),      # ngrok authtoken shape
    re.compile(r"\bhf_[A-Za-z0-9]{30,}\b"),                     # Hugging Face token
]
NGROK_URL_RE = re.compile(r"https://[a-z0-9.-]+\.(?:ngrok-free\.app|ngrok\.app|ngrok\.io|ngrok-free\.dev|ngrok\.dev)")

# (H2, H3 or None) -> minimum number of image outputs expected in code cells of that section
PIPELINE_IMAGE_SECTIONS = [
    (("Generate Image (generate_simple_image)", None), "K1-B3 gambar generate_simple_image"),
    (("Generate Image with Hyperparameter Configuration (generate_advanced_image)", None), "K1-B3 gambar generate_advanced_image"),
    (("Guidance Scale Comparison", None), "K1-S1 perbandingan CFG"),
    (("Inference Steps Comparison", None), "K1-S2 perbandingan steps"),
    (("Batch Inference from One Prompt", None), "K1-A1 grid batch 2x2"),
    (("Load Scheduler", None), "K1-A3 perbandingan scheduler"),
    (("Inpainting", "Manual Masking"), "K2-B1 visualisasi mask manual (trial & error)"),
    (("Inpainting", "Generate"), "K2-B4 hasil inpainting broken satellite"),
    (("Inpainting Menggunakan Automasking", "Masking with Segmentation Model"), "K2-S1 mask dari segmentation"),
    (("Inpainting Menggunakan Automasking", "Generate"), "K2-S2 hasil inpainting auto-mask"),
    (("Outpainting", "Prepare the Canvas"), "K2-S3 kanvas + mask outpainting"),
    (("Outpainting", "Generate"), "K2-S4 hasil outpainting satu sisi"),
    (("Outpainting Zoom Out", "Prepare Canvas for Zoom Out"), "K2-A1 kanvas zoom out"),
    (("Outpainting Zoom Out", "Generate"), "K2-A2 hasil zoom out"),
    (("Base + Refiner Image Generation", None), "K2-A4 before/after refiner"),
]


class Report:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []

    def add(self, level: str, cid: str, msg: str) -> None:
        self.items.append((level, cid, msg))

    def ok(self, cid, msg):
        self.add("PASS", cid, msg)

    def warn(self, cid, msg):
        self.add("WARN", cid, msg)

    def fail(self, cid, msg):
        self.add("FAIL", cid, msg)

    def check(self, cond: bool, cid: str, msg: str, level_if_false: str = "FAIL") -> bool:
        self.add("PASS" if cond else level_if_false, cid, msg)
        return cond

    def print(self) -> int:
        order = {"FAIL": 0, "WARN": 1, "PASS": 2}
        for level, cid, msg in sorted(self.items, key=lambda t: (order[t[0]], t[1])):
            print(f"[{level}] {cid:6s} {msg}")
        n_fail = sum(1 for i in self.items if i[0] == "FAIL")
        n_warn = sum(1 for i in self.items if i[0] == "WARN")
        print(f"\nSUMMARY: {n_fail} FAIL, {n_warn} WARN, {len(self.items) - n_fail - n_warn} PASS")
        return 1 if n_fail else 0


def norm(s: str) -> str:
    return " ".join(clean_heading(s).lower().split())


def code_cells(nb):
    return [(i, c) for i, c in enumerate(nb["cells"]) if c.get("cell_type") == "code"]


def all_code(nb) -> str:
    return "\n".join(src(c) for _, c in code_cells(nb))


def text_outputs(nb) -> str:
    parts = []
    for _, c in code_cells(nb):
        for o in iter_outputs(c):
            parts.append(output_text(o))
    return "\n".join(parts)


def string_constants(nb) -> list[str]:
    """All str constants in code cells (AST merges implicit "a" "b" concatenation into one constant)."""
    out = []
    for _, c in code_cells(nb):
        if not src(c).strip():
            continue
        body, _t = python_body(src(c))
        try:
            tree = ast.parse(body)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                out.append(node.value)
    return out


def parse_functions(code: str) -> dict[str, list[ast.FunctionDef]]:
    funcs: dict[str, list[ast.FunctionDef]] = {}
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return funcs
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            funcs.setdefault(node.name, []).append(node)
    return funcs


def arg_names(fn: ast.FunctionDef) -> list[str]:
    return [a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs]


# ---------------------------------------------------------------- common checks
def check_common(nb, rep: Report, template=None, allow_md_headings=()):
    # placeholders
    ph = [i for i, c in code_cells(nb) if PLACEHOLDER in src(c)]
    rep.check(not ph, "C03", f"tidak ada '{PLACEHOLDER}' tersisa di sel kode" + (f" (sel {ph})" if ph else ""))
    # runwayml
    used = [v for v in string_constants(nb) if v.strip().startswith("runwayml/")]
    rep.check(not used, "C06", "tidak memakai repo 'runwayml/...' (sudah dihapus dari Hugging Face sejak 2024)"
              + (f": {used}" if used else ""))
    # secrets in sources + text outputs (images skipped)
    leaks = []
    for i, c in enumerate(nb["cells"]):
        blobs = [src(c)] + [output_text(o) for o in iter_outputs(c)]
        for b in blobs:
            for rx in TOKEN_RES:
                for m in rx.finditer(b):
                    leaks.append((i, m.group(0)[:6] + "..."))
        if c.get("cell_type") == "code":
            for m in re.finditer(r"set_auth_token\(\s*['\"]([^'\"]+)['\"]", src(c)):
                if m.group(1) not in ("YOUR_AUTHENTICATION_KEY", ""):
                    leaks.append((i, "set_auth_token(<literal>)"))
            for m in re.finditer(r"auth_token\s*=\s*['\"]([^'\"]{12,})['\"]", src(c)):
                if m.group(1) != "YOUR_AUTHENTICATION_KEY":
                    leaks.append((i, "auth_token = <literal>"))
    rep.check(not leaks, "C04", "tidak ada token/secret (ngrok/HF) di source maupun output" + (f": {leaks}" if leaks else ""))
    # compile code cells (+ assemble %%writefile targets)
    files: dict[str, str] = {}
    bad = []
    for i, c in code_cells(nb):
        code = src(c)
        if not code.strip():
            continue
        body, target = python_body(code)
        if target:
            mode = writefile_mode(code)
            files[target] = (files.get(target, "") + body) if mode == "append" else body
            continue
        try:
            compile(body, f"<cell {i}>", "exec")
        except SyntaxError as e:
            bad.append(f"sel {i}: {e.msg} (baris {e.lineno})")
    for name, content in files.items():
        if name.endswith(".py"):
            try:
                compile(content, name, "exec")
            except SyntaxError as e:
                bad.append(f"{name}: {e.msg} (baris {e.lineno})")
    rep.check(not bad, "C05", "semua sel kode (dan file %%writefile) lolos compile" + (f": {bad}" if bad else ""))
    # template integrity
    if template is not None:
        allowed = {norm(h) for h in allow_md_headings}
        nb_md = [(i, src(c)) for i, c in enumerate(nb["cells"]) if c.get("cell_type") == "markdown"]
        ptr = 0
        missing = []
        for tc in template["cells"]:
            if tc.get("cell_type") != "markdown":
                continue
            t_src = src(tc)
            t_head = headings(t_src)
            is_allowed = bool(t_head) and norm(t_head[0][1]) in allowed
            found = False
            for k in range(ptr, len(nb_md)):
                n_src = nb_md[k][1]
                if n_src == t_src or (is_allowed and headings(n_src) and norm(headings(n_src)[0][1]) == norm(t_head[0][1])):
                    ptr = k + 1
                    found = True
                    break
            if not found:
                label = t_head[0][1] if t_head else t_src.strip()[:50]
                missing.append(label)
        rep.check(not missing, "C02", "struktur markdown template utuh & berurutan" + (f"; hilang/berubah: {missing}" if missing else ""))
    return files


def check_executed(nb, rep: Report, prefix: str):
    cc = [(i, c) for i, c in code_cells(nb) if src(c).strip()]
    not_run = [i for i, c in cc if c.get("execution_count") is None]
    rep.check(not not_run, f"{prefix}10", "semua sel kode sudah dieksekusi" + (f" (belum: {not_run})" if not_run else ""))
    counts = [c.get("execution_count") for _, c in cc if c.get("execution_count") is not None]
    increasing = all(b > a for a, b in zip(counts, counts[1:]))
    seq = counts == list(range(1, len(counts) + 1))
    if seq:
        rep.ok(f"{prefix}11", "execution_count berurutan 1..N (Restart & Run all)")
    elif increasing:
        rep.warn(f"{prefix}11", f"execution_count naik tapi tidak mulai dari 1/berlubang: {counts[:5]}... (idealnya Restart session & Run all)")
    else:
        rep.fail(f"{prefix}11", f"execution_count tidak berurutan: {counts} (jalankan ulang: Runtime > Restart session and run all)")
    errs = [i for i, c in cc if any(o.get("output_type") == "error" for o in iter_outputs(c))]
    rep.check(not errs, f"{prefix}12", "tidak ada output error" + (f" (sel {errs})" if errs else ""))
    tb = [i for i, c in cc if any("Traceback (most recent call last)" in output_text(o) for o in iter_outputs(c))]
    rep.check(not tb, f"{prefix}13", "tidak ada Traceback di output" + (f" (sel {tb})" if tb else ""))


# ---------------------------------------------------------------- pipeline
def numbers_in_cell(code: str) -> list[list[float]]:
    out = []
    try:
        tree = ast.parse(python_body(code)[0])
    except SyntaxError:
        return out
    for node in ast.walk(tree):
        if isinstance(node, (ast.List, ast.Tuple)):
            vals = [e.value for e in node.elts if isinstance(e, ast.Constant) and isinstance(e.value, (int, float))
                    and not isinstance(e.value, bool)]
            if len(vals) >= 2 and len(vals) == len(node.elts):
                out.append([float(v) for v in vals])
    return out


def cells_in_section(nb, h2: str, h3=None):
    paths = section_paths(nb)
    res = []
    for i, c in enumerate(nb["cells"]):
        if c.get("cell_type") != "code":
            continue
        p = paths[i]
        if norm(p[1]) == norm(h2) and (h3 is None or norm(p[2]) == norm(h3)):
            res.append((i, c))
    return res


def check_pipeline_pre(nb, rep: Report):
    code = all_code(nb)
    body_all = "\n".join(python_body(src(c))[0] for _, c in code_cells(nb) if src(c).strip())
    funcs = parse_functions(body_all)

    def sig(name, expected, cid, exact=False):
        if name not in funcs:
            rep.fail(cid, f"fungsi {name}() tidak ditemukan")
            return
        args = arg_names(funcs[name][-1])
        ok_prefix = args[: len(expected)] == expected
        if not ok_prefix:
            rep.fail(cid, f"{name}{tuple(args)} — harus diawali parameter {tuple(expected)}")
        elif exact and args != expected:
            rep.warn(cid, f"{name}{tuple(args)} — rubrik menyebut tepat {tuple(expected)}; parameter ekstra sebaiknya dihindari")
        else:
            rep.ok(cid, f"{name}{tuple(args)}")

    sig("generate_simple_image", ["prompt", "negative_prompt", "seed"], "K1-B1", exact=True)
    sig("generate_advanced_image", ["prompt", "negative_prompt", "seed", "guidance_scale", "num_inference_steps"], "K1-B2", exact=True)
    sig("load_scheduler", ["pipe", "scheduler_name"], "K1-A2", exact=True)
    sig("inpaint_engine", ["image", "mask", "prompt"], "K2-B2")
    sig("prepare_outpainting", ["image"], "K2-S3")
    if "prepare_outpainting" in funcs:
        args = arg_names(funcs["prepare_outpainting"][-1])
        rep.check(any("direction" in a or "side" in a for a in args), "K2-S3",
                  "prepare_outpainting() punya parameter arah (direction: left/right/top/bottom)")
    rep.check(re.search(r"zoom", code, re.I) is not None, "K2-A1", "ada logika/fungsi Zoom Out (multi-arah)")

    req = [
        (BASE_ID, "K1-B1", f"model base '{BASE_ID}' dipakai"),
        (INPAINT_ID, "K2-B2", f"model inpainting '{INPAINT_ID}' dipakai"),
        ("StableDiffusionPipeline", "K1-B1", "StableDiffusionPipeline dipakai"),
        ("StableDiffusionInpaintPipeline", "K2-B2", "StableDiffusionInpaintPipeline dipakai"),
        ("StableDiffusionImg2ImgPipeline", "K2-A3", "StableDiffusionImg2ImgPipeline dipakai (refiner)"),
        ("EulerAncestralDiscreteScheduler", "K1-A2", "scheduler Euler A tersedia"),
        ("DPMSolverMultistepScheduler", "K1-A2", "scheduler DPM++ tersedia"),
        ("DDIMScheduler", "K1-A2", "scheduler DDIM tersedia"),
        ("num_images_per_prompt", "K1-A1", "batch inference memakai num_images_per_prompt"),
        (NEG_PROMPT, "K1-B3", "negative prompt PERSIS sesuai rubrik"),
    ]
    consts = string_constants(nb)
    for needle, cid, msg in req:
        found = needle in code or any(needle in v for v in consts)
        if needle == NEG_PROMPT:
            found = any(v == NEG_PROMPT for v in consts)
        rep.check(found, cid, msg)
    rep.check(re.search(r"\b\w*seed\w*\s*=\s*222\b|manual_seed\(\s*222\s*\)", code, re.I) is not None, "K1-B3", "seed 222 dipakai")
    rep.check(re.search(r"\b\w*seed\w*\s*=\s*9\b|manual_seed\(\s*9\s*\)", code, re.I) is not None, "K2-B4", "seed 9 dipakai untuk inpainting")
    rep.check(re.search(r"clipseg|CLIPSeg|Sam(Model|Processor)|segformer|Mask2Former|OneFormer|GroundingDino", code) is not None,
              "K2-S1", "model segmentation dipakai (CLIPSeg/SAM/SegFormer/…)")
    refiner_strength = re.search(r"strength\s*=\s*(0?\.\d+|[A-Z_]*STRENGTH[A-Z_]*)", code)
    rep.check(refiner_strength is not None, "K2-A3", "nilai strength kecil diset eksplisit untuk refiner", "WARN")

    # experiment ranges
    cfg_cells = cells_in_section(nb, "Guidance Scale Comparison")
    cfg_lists = [lst for _, c in cfg_cells for lst in numbers_in_cell(src(c))]
    if cfg_lists:
        best = max(cfg_lists, key=lambda l: max(l) - min(l))
        rep.check(min(best) <= 3 and max(best) >= 12, "K1-S1", f"variasi CFG mencakup rendah (<=3) & tinggi (>=12): {best}", "WARN")
    else:
        rep.warn("K1-S1", "tidak menemukan list nilai CFG literal di sel Guidance Scale Comparison")
    st_cells = cells_in_section(nb, "Inference Steps Comparison")
    st_lists = [lst for _, c in st_cells for lst in numbers_in_cell(src(c))]
    if st_lists:
        vals = sorted({v for l in st_lists for v in l})
        low = [v for v in vals if 5 <= v <= 15]
        high = [v for v in vals if 30 <= v <= 50]
        out_of_range_high = [v for v in vals if v > 50]
        rep.check(bool(low) and bool(high), "K1-S2", f"steps rendah (5–15) & tinggi (30–50) ada: {vals}")
        if out_of_range_high:
            rep.warn("K1-S2", f"ada nilai steps > 50 {out_of_range_high}; rubrik menyebut tinggi = 30–50")
    else:
        rep.warn("K1-S2", "tidak menemukan list nilai steps literal di sel Inference Steps Comparison")

    # same prompt for both functions
    def first_args(name):
        res = []
        try:
            tree = ast.parse(body_all)
        except SyntaxError:
            return res
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == name:
                if node.args:
                    res.append(ast.unparse(node.args[0]))
                else:
                    for kw in node.keywords:
                        if kw.arg == "prompt":
                            res.append(ast.unparse(kw.value))
        return res
    a1, a2 = first_args("generate_simple_image"), first_args("generate_advanced_image")
    if a1 and a2:
        rep.check(a1[0] == a2[0], "K1-B3", f"prompt yang sama dipakai di kedua fungsi ({a1[0]} vs {a2[0]})")
    else:
        rep.fail("K1-B3", "kedua fungsi harus DIPANGGIL (generate_simple_image & generate_advanced_image)")


def check_pipeline_post(nb, rep: Report):
    check_executed(nb, rep, "P")
    for (h2, h3), label in PIPELINE_IMAGE_SECTIONS:
        cells = cells_in_section(nb, h2, h3)
        n_img = sum(len(image_payloads(c)) for _, c in cells)
        where = f"{h2}" + (f" > {h3}" if h3 else "")
        rep.check(n_img >= 1, label.split()[0], f"{label}: {n_img} gambar di output [{where}]")
    outs = text_outputs(nb)
    rep.check("The following part of your input was truncated" not in outs, "K1-B4",
              "tidak ada peringatan prompt terpotong (batas 75 token CLIP)")
    rep.check("Potential NSFW content was detected" not in outs, "P16",
              "tidak ada gambar hitam akibat safety checker (NSFW false positive)")
    for h in OBS_HEADINGS:
        cells = [c for c in nb["cells"] if c.get("cell_type") == "markdown"
                 and any(norm(t) == norm(h) for _, t in headings(src(c)))]
        if not cells:
            rep.fail("OBS", f"sel observasi '{h}' tidak ditemukan")
            continue
        text = src(cells[0])
        still = [s for s in TEMPLATE_PLACEHOLDER_SENTENCES if s in text] + (["[ISI"] if "[ISI" in text else [])
        words = len(re.findall(r"\w+", text))
        cid = {"Guidance Scale Explanation": "K1-S3", "Inference Step Explanation": "K1-S3",
               "Scheduler Comparation": "K1-A3"}[h]
        if still:
            rep.fail(cid, f"observasi '{h}' masih berisi kalimat placeholder template")
        elif words < 90:
            rep.warn(cid, f"observasi '{h}' terlalu singkat ({words} kata) — tulis spesifik per gambar")
        else:
            rep.ok(cid, f"observasi '{h}' terisi ({words} kata)")
    rep.check("=== LIBRARY VERSIONS ===" in outs, "G2", "blok versi library tercetak (untuk requirements.txt)", "WARN")


# ---------------------------------------------------------------- streamlit
def check_streamlit_pre(nb, rep: Report, files: dict):
    logic = files.get("logic.py", "")
    app = files.get("app.py", "")
    rep.check(bool(logic), "K3-B1", "logic.py dirakit dari sel %%writefile")
    rep.check(bool(app), "K3-B1", "app.py dirakit dari sel %%writefile")
    funcs = parse_functions(logic)
    for name in ["load_models_cached", "flush_memory", "set_scheduler", "generate_image", "run_inpainting", "prepare_outpainting"]:
        rep.check(name in funcs, "K3-B1", f"logic.py mendefinisikan {name}()")

    def last_src(name):
        if name not in funcs:
            return ""
        return ast.get_source_segment(logic, funcs[name][-1]) or ""

    fm = last_src("flush_memory")
    rep.check("gc.collect()" in fm and "torch.cuda.empty_cache()" in fm, "K3-S3",
              "flush_memory() (versi terakhir) memanggil gc.collect() dan torch.cuda.empty_cache()")
    ss = last_src("set_scheduler")
    rep.check(all(k in ss for k in ["EulerAncestralDiscreteScheduler", "DPMSolverMultistepScheduler", "DDIMScheduler"]),
              "K3-S2", "set_scheduler() memetakan Euler A / DPM++ / DDIM")
    gi = last_src("generate_image")
    rep.check("num_images_per_prompt" in gi and ".images" in gi, "K3-S1",
              "generate_image() (versi terakhir) batch via num_images_per_prompt & mengembalikan list .images")
    rep.check("set_scheduler(" in gi, "K3-S2", "generate_image() memanggil set_scheduler()")
    ri = last_src("run_inpainting")
    rep.check("mask_image" in ri, "K3-A1", "run_inpainting() mengoper mask_image ke pipeline")
    rep.check("height" in ri and "width" in ri, "K3-A1", "run_inpainting() mengoper height/width (cegah output 512x512 gepeng)", "WARN")
    po = last_src("prepare_outpainting")
    rep.check("return canvas, mask" in po.replace("  ", " "), "K3-A1", "prepare_outpainting() mengembalikan (canvas, mask)")
    rep.check(BASE_ID in logic and INPAINT_ID in logic, "C06", "loader memakai repo resmi stable-diffusion-v1-5/*")
    for needle, cid, msg, lvl in [
        ("st_canvas", "K3-A2", "app.py memakai streamlit-drawable-canvas (st_canvas)", "FAIL"),
        ("st.tabs", "K3-A1", "app.py punya tab terpisah (GENERATE / EDIT)", "FAIL"),
        ('"Euler A", "DPM++", "DDIM"', "K3-S2", "selectbox scheduler berisi Euler A, DPM++, DDIM", "FAIL"),
        ("Batch Size", "K3-S1", "slider jumlah gambar (num_images)", "FAIL"),
        ("Creativity (CFG)", "K3-B2", "slider guidance_scale", "FAIL"),
        ("Quality Steps", "K3-B2", "slider num_inference_steps", "FAIL"),
        ("Negative Prompt", "K3-B2", "input negative prompt", "FAIL"),
        ("form_submit_button", "K3-B2", "tombol Generate", "FAIL"),
        ("Clear Memory", "K3-S3", "label tombol 'Clear Memory' sesuai wording rubrik", "WARN"),
    ]:
        rep.check(needle in app, cid, msg, lvl)
    code = all_code(nb)
    rep.check(re.search(r"streamlit[_-]drawable[_-]canvas", code) is not None, "K3-A2", "streamlit-drawable-canvas di-install")
    auth_cells = [src(c) for _, c in code_cells(nb) if "set_auth_token" in src(c)]
    if auth_cells:
        safe = any(k in auth_cells[0] for k in ["userdata.get", "getpass", "os.environ"])
        rep.check(safe, "C04", "token ngrok dibaca dari Colab Secrets/getpass/env (tidak di-hardcode)", "WARN")


def check_streamlit_post(nb, rep: Report):
    check_executed(nb, rep, "S")
    outs = text_outputs(nb)
    rep.check(re.search(r"(Writing|Overwriting) logic\.py", outs) is not None and "Appending to logic.py" in outs,
              "S11", "output %%writefile logic.py tercatat", "WARN")
    rep.check(re.search(r"(Writing|Overwriting) app\.py", outs) is not None, "S11", "output %%writefile app.py tercatat", "WARN")
    rep.check(NGROK_URL_RE.search(outs) is not None, "S12", "public URL ngrok tercetak di output", "WARN")
    rep.check("=== LIBRARY VERSIONS ===" in outs, "G2", "blok versi library tercetak (untuk requirements.txt)", "WARN")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notebook")
    ap.add_argument("--kind", choices=["pipeline", "streamlit"], required=True)
    ap.add_argument("--stage", choices=["pre", "post"], required=True)
    ap.add_argument("--template")
    ap.add_argument("--json", dest="json_out")
    a = ap.parse_args()

    rep = Report()
    try:
        nb = load_nb(a.notebook)
        rep.ok("C01", f"notebook terbaca ({len(nb['cells'])} sel)")
    except Exception as e:  # noqa: BLE001
        rep.fail("C01", f"notebook tidak bisa dibaca: {e}")
        return rep.print()
    tpl = load_nb(a.template) if a.template else None
    allow = OBS_HEADINGS if a.kind == "pipeline" else []
    files = check_common(nb, rep, tpl, allow)
    if a.kind == "pipeline":
        check_pipeline_pre(nb, rep)
        if a.stage == "post":
            check_pipeline_post(nb, rep)
    else:
        check_streamlit_pre(nb, rep, files)
        if a.stage == "post":
            check_streamlit_post(nb, rep)
    code = rep.print()
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as f:
            json.dump([{"level": l, "id": i, "msg": m} for l, i, m in rep.items], f, ensure_ascii=False, indent=1)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
