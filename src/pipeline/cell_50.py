# Refiner Pattern (Two-Stage Generation): Base (text-to-image) -> Refiner (img2img, strength kecil).
# Model Kriteria 2 tidak dipakai lagi: bebaskan VRAM sebelum memuat refiner.
del seg_model, inpaint_pipe
flush_gpu()

# Refiner = model yang SAMA dengan Base (stable-diffusion-v1-5/stable-diffusion-v1-5) via StableDiffusionImg2ImgPipeline
refiner_pipe = StableDiffusionImg2ImgPipeline.from_pretrained(BASE_MODEL_ID, torch_dtype=DTYPE, **FP16_KWARGS).to(DEVICE)
refiner_pipe.set_progress_bar_config(disable=True)

# Dipilih dari eksplorasi (2 prompt x base 25/15 langkah x strength 0.3/0.4 x upscale 1.0/1.5, seed 42): Stage 1
# cepat (15 langkah) sudah menentukan komposisi tetapi garisnya masih kabur; refiner strength 0.3 (nilai terkecil yang
# perbedaannya jelas) menajamkan garis, visor, bintang, dan batuan tanpa mengubah pose/komposisi (docs/DECISIONS.md §2).
REFINER_PROMPT = PROMPT   # tema sama dengan Kriteria 1 (astronaut 2D di bulan)
REFINER_NEGATIVE_PROMPT = NEGATIVE_PROMPT
REFINER_SEED = 42
BASE_STEPS = 15
REFINER_STRENGTH = 0.3   # kecil: hanya memperhalus detail, komposisi dipertahankan
REFINER_STEPS = 50       # langkah efektif img2img = int(REFINER_STEPS * REFINER_STRENGTH)
REFINER_UPSCALE = 1.0    # >1: gambar Stage 1 diperbesar (LANCZOS) dulu agar refiner punya ruang menambah detail halus


def generate_with_refiner(prompt, negative_prompt, seed, base_steps=25, guidance_scale=7.5,
                          refiner_strength=0.3, refiner_steps=50, upscale=1.0):
    # Stage 1 — Base: StableDiffusionPipeline (seperti Kriteria 1)
    base_image = pipe(prompt=prompt, negative_prompt=negative_prompt, num_inference_steps=base_steps,
                      guidance_scale=guidance_scale, generator=make_generator(seed)).images[0]
    # Stage 2 — Refiner: StableDiffusionImg2ImgPipeline menyempurnakan gambar Stage 1
    init_image = base_image
    if upscale != 1.0:
        w, h = base_image.size
        init_image = base_image.resize((int(w * upscale) // 8 * 8, int(h * upscale) // 8 * 8), Image.LANCZOS)
    refined_image = refiner_pipe(prompt=prompt, negative_prompt=negative_prompt, image=init_image,
                                 strength=refiner_strength, num_inference_steps=refiner_steps,
                                 guidance_scale=guidance_scale, generator=make_generator(seed)).images[0]
    return base_image, refined_image


def sharpness(img):
    """Variance of Laplacian (semakin besar = tepi/detail semakin tajam)."""
    lap = img.convert("L").filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1, offset=128))
    return float(np.asarray(lap, dtype=np.float32).var())


base_img, refined_img = generate_with_refiner(REFINER_PROMPT, REFINER_NEGATIVE_PROMPT, REFINER_SEED, BASE_STEPS,
                                              7.5, REFINER_STRENGTH, REFINER_STEPS, REFINER_UPSCALE)
save_image(base_img, "k2_refiner_before.png")
save_image(refined_img, "k2_refiner_after.png")
show_images([base_img, refined_img], ["Before (Base)", "After (Refiner)"], cols=2, size=6,
            suptitle=f"Base {BASE_STEPS} steps -> Refiner img2img strength {REFINER_STRENGTH}")

CROP_BOX = (160, 96, 416, 352)   # zoom detail area yang sama pada kedua gambar (koordinat gambar Stage 1)
scale = refined_img.size[0] / base_img.size[0]
crop_after = tuple(int(v * scale) for v in CROP_BOX)
show_images([base_img.crop(CROP_BOX).resize((512, 512), Image.LANCZOS),
             refined_img.crop(crop_after).resize((512, 512), Image.LANCZOS)],
            [f"Detail Before (crop {CROP_BOX})", "Detail After (area yang sama)"], cols=2, size=5)
# pembanding adil: ketajaman diukur pada resolusi yang sama
base_cmp = base_img if base_img.size == refined_img.size else base_img.resize(refined_img.size, Image.LANCZOS)
print(f"Ukuran: before={base_img.size} | after={refined_img.size}")
print(f"Ketajaman (variance of Laplacian): before={sharpness(base_cmp):.1f} | after={sharpness(refined_img):.1f}")
