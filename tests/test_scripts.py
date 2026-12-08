"""Tests for the kit scripts (build / validate / fill_markdown / extract / requirements / package / tokens).

Run:  python -m pytest -q tests
"""
from __future__ import annotations

import base64
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile

import pytest
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "scripts")
sys.path.insert(0, S)
from _nbutil import headings, load_nb, save_nb, section_paths, src  # noqa: E402

TPL_P = os.path.join(ROOT, "templates", "Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb")
TPL_S = os.path.join(ROOT, "templates", "Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb")
PY = sys.executable


def sh(*args):
    r = subprocess.run([PY, *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def build(tmp_path, kind="pipeline", name="Test-Name"):
    tpl, cells = (TPL_P, "pipeline") if kind == "pipeline" else (TPL_S, "streamlit")
    out = tmp_path / f"{'Pipeline' if kind == 'pipeline' else 'Streamlit'}_submission_BFGAI_{name}.ipynb"
    code, log = sh(os.path.join(S, "build_notebook.py"), "--template", tpl, "--cells",
                   os.path.join(ROOT, "src", cells), "--out", str(out), "--strict")
    assert code == 0, log
    return out


def png_b64(color=(30, 60, 90)):
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color).save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


OBS = {
    "Guidance Scale Explanation": "### **Guidance Scale Explanation:**\n\n" + ("Pada CFG 2 gambar pucat dan kurang sesuai prompt. " * 12),
    "Inference Step Explanation": "### **Inference Step Explanation:**\n\n" + ("Pada 5 step gambar buram penuh noise dan artefak. " * 12),
    "Scheduler Comparation": "### **Scheduler Comparation:**\n\n" + ("Euler A lembut, DPM++ tajam pada step sedikit, DDIM halus. " * 12),
}


def simulate_execution(path, versions=True, observations=True):
    nb = load_nb(path)
    n = 0
    paths = section_paths(nb)
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "code" and src(c).strip():
            n += 1
            c["execution_count"] = n
            c["outputs"] = [{"output_type": "display_data", "metadata": {},
                             "data": {"image/png": png_b64(), "text/plain": ["<Figure>"]}}]
            if n == 1 and versions:
                c["outputs"].insert(0, {"output_type": "stream", "name": "stdout", "text": [
                    "=== LIBRARY VERSIONS ===\n", "torch==2.9.0+cu126\n", "diffusers==0.43.0\n", "transformers==5.27.0\n",
                    "Pillow==11.3.0\n", "streamlit==1.68.0\n", "streamlit-drawable-canvas==0.8.0\n", "pyngrok==9.1.5\n",
                    "=== END ===\n"]})
        elif c["cell_type"] == "markdown" and observations:
            hs = headings(src(c))
            if hs and hs[0][1] in OBS:
                c["source"] = [OBS[hs[0][1]]]
    save_nb(nb, path)
    return nb


# ------------------------------------------------------------------ build_notebook
def test_build_protects_template_markdown(tmp_path):
    d = tmp_path / "cells"
    d.mkdir()
    (d / "cell_05.md").write_text("# hacked heading")
    code, log = sh(os.path.join(S, "build_notebook.py"), "--template", TPL_P, "--cells", str(d), "--out", str(tmp_path / "x.ipynb"))
    assert code == 1 and "protected" in log


def test_build_rejects_type_mismatch_and_placeholders(tmp_path):
    d = tmp_path / "cells"
    d.mkdir()
    (d / "cell_04.md").write_text("not code")
    code, log = sh(os.path.join(S, "build_notebook.py"), "--template", TPL_P, "--cells", str(d), "--out", str(tmp_path / "x.ipynb"))
    assert code == 1 and "is code, file is markdown" in log
    code, log = sh(os.path.join(S, "build_notebook.py"), "--template", TPL_S, "--cells", str(tmp_path / "empty_dir_missing"),
                   "--out", str(tmp_path / "y.ipynb"))
    assert code == 1


def test_build_keeps_template_markdown_and_metadata(tmp_path):
    out = build(tmp_path)
    nb, tpl = load_nb(out), load_nb(TPL_P)
    assert nb["metadata"]["colab"]["gpuType"] == "T4"
    md_out = [src(c) for c in nb["cells"] if c["cell_type"] == "markdown"]
    md_tpl = [src(c) for c in tpl["cells"] if c["cell_type"] == "markdown"]
    assert md_out == md_tpl, "markdown template (termasuk gambar referensi base64) harus identik"


# ------------------------------------------------------------------ validate_notebook
def test_validate_pre_fails_on_raw_templates():
    code, log = sh(os.path.join(S, "validate_notebook.py"), TPL_P, "--kind", "pipeline", "--stage", "pre")
    assert code == 1 and "generate_simple_image() tidak ditemukan" in log
    code, log = sh(os.path.join(S, "validate_notebook.py"), TPL_S, "--kind", "streamlit", "--stage", "pre")
    assert code == 1 and "runwayml" in log


def test_validate_pre_passes_on_drafts(tmp_path):
    for kind, tpl in [("pipeline", TPL_P), ("streamlit", TPL_S)]:
        out = build(tmp_path, kind)
        code, log = sh(os.path.join(S, "validate_notebook.py"), str(out), "--kind", kind, "--stage", "pre", "--template", tpl)
        assert code == 0, log


def test_validate_post_pass_and_detects_problems(tmp_path):
    out = build(tmp_path)
    simulate_execution(out)
    code, log = sh(os.path.join(S, "validate_notebook.py"), str(out), "--kind", "pipeline", "--stage", "post", "--template", TPL_P)
    assert code == 0, log

    nb = load_nb(out)
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    code_cells[3]["outputs"].append({"output_type": "error", "ename": "OutOfMemoryError", "evalue": "CUDA", "traceback": []})
    code_cells[2]["outputs"].append({"output_type": "stream", "name": "stderr",
                                     "text": "The following part of your input was truncated because CLIP can only handle sequences up to 77 tokens: ['x']"})
    code_cells[5]["execution_count"] = None
    save_nb(nb, out)
    code, log = sh(os.path.join(S, "validate_notebook.py"), str(out), "--kind", "pipeline", "--stage", "post", "--template", TPL_P)
    assert code == 1
    assert "output error" in log and "terpotong" in log and "belum" in log


def test_validate_post_requires_observations(tmp_path):
    out = build(tmp_path)
    simulate_execution(out, observations=False)
    code, log = sh(os.path.join(S, "validate_notebook.py"), str(out), "--kind", "pipeline", "--stage", "post", "--template", TPL_P)
    assert code == 1 and "placeholder template" in log


def test_validate_detects_secret(tmp_path):
    out = build(tmp_path, "streamlit")
    nb = load_nb(out)
    fake_token = "2" + "A" * 26 + "_" + "B" * 30
    nb["cells"][16]["source"] = [f'auth_token = "{fake_token}"\n', "ngrok.set_auth_token(auth_token)\n"]
    save_nb(nb, out)
    code, log = sh(os.path.join(S, "validate_notebook.py"), str(out), "--kind", "streamlit", "--stage", "pre")
    assert code == 1 and "C04" in log


# ------------------------------------------------------------------ fill_markdown / extract / requirements
def test_fill_markdown_preserves_outputs(tmp_path):
    out = build(tmp_path)
    simulate_execution(out, observations=False)
    before = load_nb(out)
    obs = tmp_path / "obs_cfg.md"
    obs.write_text(OBS["Guidance Scale Explanation"])
    final = tmp_path / "final.ipynb"
    code, log = sh(os.path.join(S, "fill_markdown.py"), "--nb", str(out), "--out", str(final),
                   "--by-heading", "Guidance Scale Explanation", str(obs))
    assert code == 0, log
    after = load_nb(final)
    for a, b in zip(before["cells"], after["cells"]):
        if a["cell_type"] == "code":
            assert a == b
    bad = tmp_path / "bad.md"
    bad.write_text("no heading here")
    code, log = sh(os.path.join(S, "fill_markdown.py"), "--nb", str(out), "--out", str(final),
                   "--by-heading", "Guidance Scale Explanation", str(bad))
    assert code == 1 and "heading" in log


def test_extract_outputs(tmp_path):
    out = build(tmp_path)
    simulate_execution(out)
    code, log = sh(os.path.join(S, "extract_outputs.py"), str(out), "--out", str(tmp_path / "ex"))
    assert code == 0, log
    pngs = [f for f in os.listdir(tmp_path / "ex") if f.endswith(".png")]
    assert len(pngs) == 19 and (tmp_path / "ex" / "INDEX.md").exists()


def test_make_requirements_strips_local_version(tmp_path):
    out = build(tmp_path)
    simulate_execution(out)
    req = tmp_path / "requirements.txt"
    code, log = sh(os.path.join(S, "make_requirements.py"), str(out), "--out", str(req))
    assert code == 0, log
    text = req.read_text()
    assert "torch==2.9.0\n" in text and "+cu" not in text and "streamlit-drawable-canvas==0.8.0" in text


# ------------------------------------------------------------------ tokens / package
def test_bundled_clip_tokenizer_matches_known_ids():
    pytest.importorskip("ftfy")
    pytest.importorskip("regex")
    from count_clip_tokens import BundledCLIPTokenizer
    t = BundledCLIPTokenizer()
    assert t.encode("a photo of a cat") == [320, 1125, 539, 320, 2368]
    assert t.encode("a diagram") == [320, 22697]


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg tidak tersedia")
def test_package_submission_root_layout(tmp_path):
    sub = tmp_path / "submission"
    sub.mkdir()
    for kind in ["pipeline", "streamlit"]:
        out = build(sub, kind, "Budi-Santoso")
        simulate_execution(out)
    nbp = load_nb(sub / "Streamlit_submission_BFGAI_Budi-Santoso.ipynb")
    nbp["cells"][18]["outputs"].append({"output_type": "stream", "name": "stdout", "text": "https://abc-123.ngrok-free.app\n"})
    first = [c for c in nbp["cells"] if c["cell_type"] == "code"][0]
    first["outputs"].append({"output_type": "stream", "name": "stdout", "text": "Writing logic.py\nAppending to logic.py\nWriting app.py\n"})
    save_nb(nbp, sub / "Streamlit_submission_BFGAI_Budi-Santoso.ipynb")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=5", "-t", "75",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(sub / "video_demo_aplikasi_BFGAI.mp4")], check=True)
    sh(os.path.join(S, "make_requirements.py"), str(sub / "Pipeline_submission_BFGAI_Budi-Santoso.ipynb"),
       "--out", str(sub / "requirements.txt"))
    with open(sub / "requirements.txt", "a") as f:
        f.write("pyngrok==9.1.5\n")
    code, log = sh(os.path.join(S, "package_submission.py"), "--name", "Budi-Santoso", "--src", str(sub))
    assert code == 0, log
    with zipfile.ZipFile(sub / "BFGAI_Budi-Santoso.zip") as z:
        assert sorted(z.namelist()) == sorted([
            "Pipeline_submission_BFGAI_Budi-Santoso.ipynb", "Streamlit_submission_BFGAI_Budi-Santoso.ipynb",
            "video_demo_aplikasi_BFGAI.mp4", "requirements.txt"])
    code, log = sh(os.path.join(S, "package_submission.py"), "--name", "Budi Santoso", "--src", str(sub))
    assert code == 1
