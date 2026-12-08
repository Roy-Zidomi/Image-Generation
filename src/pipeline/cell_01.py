# ==============================================================================
# Preparing Dependencies  (Google Colab: Runtime > Change runtime type > T4 GPU)
# ==============================================================================
# Versi dikunci agar hasil reproducible & sesuai API yang sudah diverifikasi.
# Jika Colab meminta "Restart session" setelah pip, lakukan lalu "Run all" lagi.
!pip install -q diffusers==0.43.0 transformers==5.27.0 accelerate==1.16.0

import gc
import importlib.metadata as md
import math
import os
import time

import matplotlib.pyplot as plt
import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from diffusers import (
    DDIMScheduler,
    DPMSolverMultistepScheduler,
    EulerAncestralDiscreteScheduler,
    StableDiffusionImg2ImgPipeline,
    StableDiffusionInpaintPipeline,
    StableDiffusionPipeline,
)
from transformers import CLIPSegForImageSegmentation, CLIPSegProcessor

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE = torch.float16 if DEVICE == "cuda" else torch.float32
print("Device:", DEVICE, "|", torch.cuda.get_device_name(0) if DEVICE == "cuda" else "CPU (sangat lambat, gunakan GPU)")

# Model ID resmi. Catatan: repo lama "runwayml/..." sudah dihapus dari Hugging Face (Agustus 2024).
BASE_MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"          # Kriteria 1 + refiner
INPAINT_MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-inpainting"  # Kriteria 2 (inpainting/outpainting)
SEG_MODEL_ID = "CIDAS/clipseg-rd64-refined"                             # Kriteria 2 (auto-masking)
FP16_KWARGS = {"variant": "fp16", "use_safetensors": True} if DTYPE == torch.float16 else {}

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_generator(seed):
    """torch.Generator ber-seed -> hasil dapat diulang (reproducible) pada GPU & versi library yang sama."""
    return torch.Generator(device=DEVICE).manual_seed(int(seed))


def warn_if_nsfw(result, label=""):
    """Safety checker SD 1.5 bisa salah tandai (false positive) -> gambar hitam. Beri peringatan jelas."""
    flags = getattr(result, "nsfw_content_detected", None) or []
    if any(flags):
        print(f"PERINGATAN: safety checker menandai output '{label}' (gambar hitam). Ubah prompt/parameter.")


def save_image(img, name):
    img.save(os.path.join(OUTPUT_DIR, name))
    return img


def show_images(images, titles=None, cols=None, size=4.2, suptitle=None):
    """Tampilkan gambar dalam grid berjudul (matplotlib)."""
    n = len(images)
    cols = cols or n
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(size * cols, size * rows + (0.6 if suptitle else 0)), squeeze=False)
    for ax in axes.flat:
        ax.axis("off")
    for i, img in enumerate(images):
        ax = axes.flat[i]
        if getattr(img, "mode", "") == "L":
            ax.imshow(img, cmap="gray", vmin=0, vmax=255)
        else:
            ax.imshow(img)
        if titles:
            ax.set_title(titles[i], fontsize=11)
    if suptitle:
        fig.suptitle(suptitle, fontsize=13)
    plt.tight_layout()
    plt.show()


def overlay_mask(image, mask, color=(255, 0, 0), alpha=0.45):
    """Visualisasi mask di atas gambar (area putih mask diberi warna transparan)."""
    base = image.convert("RGB")
    tint = Image.new("RGB", base.size, color)
    m = mask.convert("L").resize(base.size, Image.NEAREST).point(lambda p: int(p * alpha))
    return Image.composite(tint, base, m)


def flush_gpu():
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


print("=== LIBRARY VERSIONS ===")
for _pkg in ["torch", "torchvision", "diffusers", "transformers", "accelerate", "safetensors",
             "huggingface_hub", "Pillow", "numpy", "matplotlib"]:
    try:
        print(f"{_pkg}=={md.version(_pkg)}")
    except md.PackageNotFoundError:
        print(f"# {_pkg} not installed")
print("=== END ===")
