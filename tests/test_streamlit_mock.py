"""CPU-only tests for the Streamlit notebook built from src/streamlit.

* logic.py is assembled from the %%writefile cells exactly like IPython would, then imported with fakes.
* app.py is executed with streamlit.testing.v1.AppTest (skipped when streamlit is not installed),
  with a fake streamlit_drawable_canvas that returns a drawn stroke.
Run:  python -m pytest -q tests
"""
from __future__ import annotations

import os
import subprocess
import sys
import types

import numpy as np
import pytest
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import fakes  # noqa: E402
from _nbutil import load_nb, python_body, src, writefile_mode  # noqa: E402

TEMPLATE = os.path.join(ROOT, "templates", "Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb")


def build_and_assemble(tmp_path):
    out = tmp_path / "streamlit.ipynb"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_notebook.py"), "--template", TEMPLATE,
                        "--cells", os.path.join(ROOT, "src", "streamlit"), "--out", str(out), "--strict"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    files: dict[str, str] = {}
    for c in load_nb(out)["cells"]:
        if c.get("cell_type") != "code":
            continue
        body, target = python_body(src(c))
        if target:
            files[target] = (files.get(target, "") + body) if writefile_mode(src(c)) == "append" else body
    for name, content in files.items():
        (tmp_path / name).write_text(content, encoding="utf-8")
    return tmp_path, files


@pytest.fixture
def logic(tmp_path, monkeypatch):
    d, _ = build_and_assemble(tmp_path)
    fakes.install(monkeypatch)
    monkeypatch.syspath_prepend(str(d))
    monkeypatch.delitem(sys.modules, "logic", raising=False)
    import logic as mod
    return mod


def last_call():
    return [c for c in fakes.CALLS if c["op"] == "call"][-1]


def test_loader_uses_official_repos(logic):
    t2i, inp = logic.load_models_cached()
    assert t2i.model_id == "stable-diffusion-v1-5/stable-diffusion-v1-5"
    assert inp.model_id == "stable-diffusion-v1-5/stable-diffusion-inpainting"
    assert t2i.load_kwargs.get("variant") == inp.load_kwargs.get("variant") == "fp16"


def test_set_scheduler_all_three(logic):
    t2i, _ = logic.load_models_cached()
    for name, cls in [("Euler A", "EulerAncestralDiscreteScheduler"), ("DPM++", "DPMSolverMultistepScheduler"),
                      ("DDIM", "DDIMScheduler"), ("Euler A", "EulerAncestralDiscreteScheduler")]:
        assert logic.set_scheduler(t2i, name) is t2i
        assert type(t2i.scheduler).__name__ == cls
    assert t2i.scheduler.config.get("clip_sample") is False


def test_generate_image_batch_and_seed(logic):
    t2i, _ = logic.load_models_cached()
    imgs = logic.generate_image(t2i, "a cute robot", "blurry", 42, 20, 7.5, 4, "DPM++")
    assert isinstance(imgs, list) and len(imgs) == 4
    c = last_call()
    assert c["kw"]["num_images_per_prompt"] == 4 and c["seed"] == 42
    assert c["kw"]["num_inference_steps"] == 20 and c["kw"]["guidance_scale"] == 7.5
    assert c["scheduler"] == "DPMSolverMultistepScheduler"
    one = logic.generate_image(t2i, "a cute robot", "blurry", 42, 20, 7.5, 1, "DDIM")
    assert len(one) == 1


def test_flush_memory_calls_gc_and_empty_cache(logic, monkeypatch):
    import gc
    hits = []
    monkeypatch.setattr(gc, "collect", lambda *a: hits.append("gc") or 0)
    fakes.FakeCuda.events.clear()
    logic.flush_memory()
    assert hits == ["gc"] and "empty_cache" in fakes.FakeCuda.events


def test_run_inpainting_and_outpainting_sizes(logic):
    _, inp = logic.load_models_cached()
    img = Image.new("RGB", (512, 512), (10, 20, 30))
    mask = Image.new("L", (512, 512), 0)
    mask.paste(255, (100, 100, 200, 200))
    out = logic.run_inpainting(inp, img, mask, "a broken satellite", 0.85)
    assert out.size == (512, 512)
    assert out.getpixel((400, 400)) == (10, 20, 30), "area di luar mask harus tetap"
    assert last_call()["kw"]["height"] == 512 and last_call()["kw"]["strength"] == 0.85

    canvas, m = logic.prepare_outpainting(img)
    assert canvas.size == m.size == (768, 768)
    a = np.asarray(m)
    assert a[5, 5] == 255 and a[128 + 5, 128 + 5] == 255 and a[128 + 16 + 5, 128 + 16 + 5] == 0
    assert canvas.getpixel((384, 384)) == (10, 20, 30)
    out2 = logic.run_inpainting(inp, canvas, m, "wide angle view", 0.95)
    assert out2.size == (768, 768), "kanvas zoom out tidak boleh jadi 512x512"


def test_prepare_outpainting_caps_canvas(logic):
    canvas, m = logic.prepare_outpainting(Image.new("RGB", (1024, 1024)))
    assert max(canvas.size) <= 1024 and canvas.size[0] % 8 == 0


def _fake_canvas_module():
    mod = types.ModuleType("streamlit_drawable_canvas")

    class CanvasResult:
        image_data = None
        json_data = None

    def st_canvas(**kw):
        r = CanvasResult()
        data = np.zeros((kw["height"], kw["width"], 4), dtype=np.uint8)
        data[150:260, 300:460, 3] = 255   # coretan kuas putih
        r.image_data = data
        return r

    mod.st_canvas = st_canvas
    mod.CanvasResult = CanvasResult
    return mod


def test_app_end_to_end_with_apptest(tmp_path, monkeypatch):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    d, _ = build_and_assemble(tmp_path)
    fakes.install(monkeypatch)
    monkeypatch.setitem(sys.modules, "streamlit_drawable_canvas", _fake_canvas_module())
    monkeypatch.syspath_prepend(str(d))
    monkeypatch.delitem(sys.modules, "logic", raising=False)
    monkeypatch.chdir(d)

    at = AppTest.from_file(str(d / "app.py"), default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    sliders = {s.label: s for s in at.slider}
    assert {"Quality Steps", "Creativity (CFG)", "Batch Size (Jumlah Gambar)"} <= set(sliders)
    assert at.selectbox[0].label == "Scheduler" and list(at.selectbox[0].options) == ["Euler A", "DPM++", "DDIM"]
    assert any(b.label == "🧹 Clear Memory" for b in at.button)
    assert at.text_area[0].label == "Prompt" and at.text_input[0].label == "Negative Prompt"

    # Generate batch 4 dengan DPM++
    sliders["Batch Size (Jumlah Gambar)"].set_value(4)
    at.selectbox[0].select("DPM++")
    at.run()
    gen_btn = next(b for b in at.button if "Initialize Generation" in b.label)
    gen_btn.click()
    at.run()
    assert not at.exception, at.exception
    assert len(at.session_state["generated_images"]) == 4
    c = [x for x in fakes.CALLS if x["op"] == "call" and x["cls"] == "StableDiffusionPipeline"][-1]
    assert c["kw"]["num_images_per_prompt"] == 4 and c["scheduler"] == "DPMSolverMultistepScheduler"

    # Clear Memory
    fakes.FakeCuda.events.clear()
    next(b for b in at.button if b.label == "🧹 Clear Memory").click()
    at.run()
    assert "empty_cache" in fakes.FakeCuda.events

    # Inpainting via canvas (fake coretan)
    inp_btn = next(b for b in at.button if "Execute Inpainting" in b.label)
    inp_btn.click()
    at.run()
    assert not at.exception, at.exception
    calls = [x for x in fakes.CALLS if x["op"] == "call" and x["cls"] == "StableDiffusionInpaintPipeline"]
    assert calls and calls[-1]["kw"]["mask_image"].getbbox() is not None

    # Outpainting zoom out
    at.radio[0].set_value("Outpainting (Zoom Out)")
    at.run()
    zoom_btn = next(b for b in at.button if "Zoom Out" in b.label)
    zoom_btn.click()
    at.run()
    assert not at.exception, at.exception
    assert at.session_state["current_image"].size == (768, 768)
