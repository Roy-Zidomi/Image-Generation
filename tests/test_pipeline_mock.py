"""CPU-only tests for the Pipeline notebook built from src/pipeline (+ exploration overlay).

Run:  python -m pytest -q tests
"""
from __future__ import annotations

import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import fakes  # noqa: E402
import run_notebook_with_fakes as runner  # noqa: E402

TEMPLATE = os.path.join(ROOT, "templates", "Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb")
BASE_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"
INPAINT_ID = "stable-diffusion-v1-5/stable-diffusion-inpainting"


def build(tmp_path, overlay=False):
    out = tmp_path / ("explore.ipynb" if overlay else "final.ipynb")
    cmd = [sys.executable, os.path.join(ROOT, "scripts", "build_notebook.py"), "--template", TEMPLATE,
           "--cells", os.path.join(ROOT, "src", "pipeline"), "--out", str(out), "--strict"]
    if overlay:
        cmd += ["--overlay", os.path.join(ROOT, "src", "exploration")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return str(out)


def calls(cls=None, op="call"):
    return [c for c in fakes.CALLS if c["op"] == op and (cls is None or c["cls"] == cls)]


def test_final_notebook_dry_run(tmp_path, monkeypatch):
    nb = build(tmp_path)
    ns = runner.run(nb, workdir=str(tmp_path / "work"), monkeypatch=monkeypatch, verbose=False)

    # ---- Kriteria 1
    assert {c["model_id"] for c in calls("StableDiffusionPipeline", "from_pretrained")} == {BASE_ID}
    txt = calls("StableDiffusionPipeline")
    simple = txt[0]
    assert set(simple["kw"]) == {"prompt", "negative_prompt", "generator"}, "simple = hanya prompt/negative/seed"
    assert simple["seed"] == 222
    adv = txt[1]
    assert adv["kw"]["guidance_scale"] == ns["ADV_GUIDANCE_SCALE"]
    assert adv["kw"]["num_inference_steps"] == ns["ADV_NUM_INFERENCE_STEPS"]
    assert simple["kw"]["prompt"] == adv["kw"]["prompt"] == ns["PROMPT"]
    assert simple["kw"]["negative_prompt"] == ns["NEGATIVE_PROMPT"]
    assert len(ns["cfg_images"]) == len(ns["CFG_VALUES"]) >= 2
    assert any(5 <= s <= 15 for s in ns["STEP_VALUES"]) and any(30 <= s <= 50 for s in ns["STEP_VALUES"])
    batch = [c for c in txt if c["kw"].get("num_images_per_prompt") == 4]
    assert len(batch) == 1 and len(ns["batch_images"]) == 4
    used = {c["scheduler"] for c in txt}
    assert {"EulerAncestralDiscreteScheduler", "DPMSolverMultistepScheduler", "DDIMScheduler"} <= used
    assert type(ns["pipe"].scheduler).__name__ == "PNDMScheduler", "scheduler bawaan harus dipulihkan"
    assert len(calls("StableDiffusionPipeline", "from_pretrained")) == 1, "load_scheduler tidak boleh reload model"

    # ---- Kriteria 2
    assert {c["model_id"] for c in calls("StableDiffusionInpaintPipeline", "from_pretrained")} == {INPAINT_ID}
    inp = calls("StableDiffusionInpaintPipeline")
    assert all("height" in c["kw"] and "width" in c["kw"] for c in inp), "height/width wajib dioper"
    assert inp[0]["seed"] == 9
    assert ns["BASE_IMAGE"] is ns["advanced_image"] or ns["BASE_IMAGE"] is ns["simple_image"]
    assert ns["SEG_SOURCE_IMAGE"] is ns["inpainted_manual"]
    assert ns["inpainted_manual"].size == ns["BASE_IMAGE"].size
    assert ns["auto_mask"].getbbox() is not None, "mask otomatis tidak boleh kosong"
    assert 0.5 <= ns["coverage"] <= 40, f"luas mask otomatis tidak wajar: {ns['coverage']:.1f}%"
    w, h = ns["OUTPAINT_SOURCE"].size
    assert ns["outpainted"].size == (w + ns["OUTPAINT_EXPAND"], h)
    zw, zh = ns["ZOOM_SOURCE"].size
    e = ns["ZOOM_EXPAND"]
    assert ns["zoomed"].size == (zw + 2 * e, zh + 2 * e)
    assert max(ns["zoomed"].size) <= ns["ZOOM_MAX_SIDE"]

    # ---- Refiner
    ref = calls("StableDiffusionImg2ImgPipeline", "from_pretrained")
    assert [c["model_id"] for c in ref] == [BASE_ID]
    r = calls("StableDiffusionImg2ImgPipeline")[0]
    assert 0 < r["kw"]["strength"] <= 0.4
    bw, bh = ns["base_img"].size
    up = ns["REFINER_UPSCALE"]
    assert ns["refined_img"].size == (int(bw * up) // 8 * 8, int(bh * up) // 8 * 8), "komposisi/rasio harus sama"
    assert r["kw"]["image"].size == ns["refined_img"].size

    # ---- outputs saved
    out_dir = os.path.join(ns["__workdir__"], "outputs")
    assert {"k1_simple_image.png", "k2_inpaint_manual.png", "k2_zoom_out.png", "k2_refiner_after.png"} <= set(os.listdir(out_dir))


@pytest.mark.parametrize("explore_k1", [False, True])
def test_exploration_notebook_dry_run(tmp_path, monkeypatch, explore_k1):
    import json
    nb = build(tmp_path, overlay=True)
    data = json.load(open(nb, encoding="utf-8"))
    flag = [c for c in data["cells"]
            if c.get("metadata", {}).get("bfgai", {}).get("file") == "insert_after_01_a_explore_setup.py"]
    assert len(flag) == 1
    src = "".join(flag[0]["source"])
    flag[0]["source"] = src.replace(f"EXPLORE_K1_PROMPTS = {not explore_k1}", f"EXPLORE_K1_PROMPTS = {explore_k1}")
    json.dump(data, open(nb, "w", encoding="utf-8"))
    ns = runner.run(nb, workdir=str(tmp_path / "work"), monkeypatch=monkeypatch, verbose=False)
    assert ns["EXPLORE_K1_PROMPTS"] is explore_k1
    exp = os.path.join(ns["__workdir__"], "exploration")
    names = set(os.listdir(exp))
    for f in ["k2_base_image_grid.png", "k2_inpaint_search.png", "k2_seg_search.png",
              "k2_auto_inpaint_search.png", "k2_outpaint_search.png", "k2_zoom_search.png",
              "k2_refiner_search.png", "exploration_log.json"]:
        assert f in names, f
    full = set(os.listdir(os.path.join(exp, "full")))
    for f in ["k2_inpaint_maskA_J0_g7.5.png", "k2_inpaint_maskF_J2_g12.0.png", "k2_auto_inpaint_E0_a_blue_planet.png",
              "k2_auto_inpaint_E3_the_black_sky.png", "k2_outpaint_seed9_st1.0.jpg", "k2_zoom_edge_st0.92_seed77.jpg",
              "k2_refiner_R0_base25.png", "k2_refiner_R0_base15.png", "k2_refiner_R1_b25_s0.4_x1.5.png"]:
        assert f in full, f
    k1 = {"k1_P0_simple.png", "k1_P7_adv_cfg11.0_st50.png"}
    assert (k1 <= full) is explore_k1 and ("k1_prompt_P0.png" in names) is explore_k1
    assert len(ns["MASK_CANDIDATES"]) >= 6, "kandidat mask harus beragam untuk bahan trial & error"
    # the final cells' trial masks must be among the explored candidates (so their notes come from real results)
    explored = {box for _, box, _ in ns["MASK_CANDIDATES"]}
    assert {box for _, box, _, _ in ns["MASK_TRIALS"]} <= explored
    assert ns["INPAINT_PROMPT"] in ns["INPAINT_PROMPT_CANDIDATES"]
    assert ns["INPAINT_GUIDANCE_SCALE"] in ns["INPAINT_GUIDANCE_CANDIDATES"]
    assert os.path.exists(os.path.join(ns["__workdir__"], "exploration_outputs.zip"))


def test_segment_mask_survives_low_clipseg_scores(tmp_path, monkeypatch):
    """Regression (run A): on 2D art CLIPSeg's sigmoid stays < 0.03 everywhere, so an absolute threshold gave 0% masks."""
    import numpy as np
    from PIL import Image
    nb = build(tmp_path)
    ns = runner.run(nb, workdir=str(tmp_path / "w"), monkeypatch=monkeypatch, verbose=False)
    ns["seg_model"] = fakes.CLIPSegForImageSegmentation()   # cell 50 frees the real one
    img = Image.new("RGB", (512, 512), (20, 20, 40))
    mask, heat, peak = ns["segment_mask"](img, "a blue planet", 0.5, 15)
    assert peak < 0.05
    area = np.asarray(mask).mean() / 2.55
    assert 0.5 <= area <= 40, area
    assert mask.getpixel((int(270 / 352 * 512), int(80 / 352 * 512))) == 255, "mask must sit on the object"
    assert mask.getpixel((40, 480)) == 0
    absolute, _, _ = ns["segment_mask"](img, "a blue planet", 0.5, 15, relative=False)
    assert absolute.getbbox() is None, "old behaviour (absolute threshold) reproduces the empty mask"


@pytest.mark.parametrize("direction,expect", [("left", (640, 512)), ("right", (640, 512)),
                                              ("top", (512, 640)), ("bottom", (512, 640)),
                                              ("kanan", (640, 512)), ("up", (512, 640))])
def test_prepare_outpainting_geometry(tmp_path, monkeypatch, direction, expect):
    from PIL import Image
    nb = build(tmp_path)
    ns = runner.run(nb, workdir=str(tmp_path / "w"), monkeypatch=monkeypatch, verbose=False)
    img = Image.new("RGB", (512, 512), (200, 100, 50))
    canvas, mask = ns["prepare_outpainting"](img, direction, 128, 24)
    assert canvas.size == mask.size == expect
    # original pixels are kept exactly where they were pasted
    offs = {"left": (128, 0), "top": (0, 128), "up": (0, 128)}.get(direction, (0, 0))
    assert canvas.getpixel((offs[0] + 256, offs[1] + 256)) == (200, 100, 50)
    # mask: new area white, centre of original black, overlap band white
    assert mask.getpixel((offs[0] + 256, offs[1] + 256)) == 0
    total_white = sum(1 for p in mask.getdata() if p == 255)
    assert total_white == 128 * 512 + 24 * 512


def test_prepare_outpainting_rejects_bad_direction(tmp_path, monkeypatch):
    from PIL import Image
    nb = build(tmp_path)
    ns = runner.run(nb, workdir=str(tmp_path / "w"), monkeypatch=monkeypatch, verbose=False)
    with pytest.raises(ValueError):
        ns["prepare_outpainting"](Image.new("RGB", (512, 512)), "diagonal")
