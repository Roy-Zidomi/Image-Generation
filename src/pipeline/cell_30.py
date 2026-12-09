INPAINT_SEED = 9   # wajib (rubrik)
# Dipilih dari eksplorasi (6 mask x 3 prompt x CFG 7.5/12, semua seed 9): prompt ini + CFG 12 pada mask final
# paling jelas menghasilkan satelit (badan putih + panel surya miring) bergaya 2D yang menyatu dengan gambar dasar;
# prompt lain memberi piringan bulat / artefak teks (docs/DECISIONS.md §2).
INPAINT_PROMPT = ("a crashed satellite with broken blue solar panels and a bent antenna on the sand, "
                  "2D digital art, cartoon illustration")
INPAINT_GUIDANCE_SCALE = 12.0
INPAINT_NEGATIVE_PROMPT = "blurry, low quality, distorted, deformed, text, watermark, frame, border"


def inpaint_engine(image, mask, prompt, negative_prompt=INPAINT_NEGATIVE_PROMPT, seed=INPAINT_SEED,
                   num_inference_steps=50, guidance_scale=7.5, strength=1.0, preserve_unmasked=True):
    """Inpainting dengan model khusus stable-diffusion-v1-5/stable-diffusion-inpainting.

    image : PIL RGB  — gambar sumber
    mask  : PIL L    — putih (255) = area yang dibuat ulang, hitam (0) = dipertahankan
    prompt: str      — deskripsi isi area mask
    Resolusi output = resolusi input (kelipatan 8). height/width WAJIB dioper: default pipeline 512x512
    akan membuat kanvas non-persegi (outpainting) menjadi gepeng.
    """
    image = image.convert("RGB")
    mask = mask.convert("L")
    if mask.size != image.size:
        mask = mask.resize(image.size, Image.NEAREST)
    w, h = image.size
    w8, h8 = w - w % 8, h - h % 8
    if (w8, h8) != (w, h):
        image, mask = image.crop((0, 0, w8, h8)), mask.crop((0, 0, w8, h8))
    result = inpaint_pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=image,
        mask_image=mask,
        height=h8,
        width=w8,
        strength=strength,
        num_inference_steps=num_inference_steps,
        guidance_scale=guidance_scale,
        generator=make_generator(seed),
    )
    warn_if_nsfw(result, "inpainting")
    out = result.images[0]
    if out.size != image.size:
        out = out.resize(image.size, Image.LANCZOS)
    if preserve_unmasked:
        # tempel kembali piksel asli di luar mask (hindari pergeseran warna akibat encode/decode VAE)
        out = Image.composite(out, image, mask.filter(ImageFilter.GaussianBlur(3)))
    return out


# Jalankan inpainting untuk setiap percobaan mask (bukti trial & error), semua dengan seed 9.
trial_results = [inpaint_engine(BASE_IMAGE, m, INPAINT_PROMPT, seed=INPAINT_SEED, guidance_scale=INPAINT_GUIDANCE_SCALE)
                 for m in trial_masks]
show_images(trial_results, [f"{label} | seed {INPAINT_SEED} | CFG {INPAINT_GUIDANCE_SCALE}" for label, _, _, _ in MASK_TRIALS],
            cols=len(trial_results), suptitle="Hasil inpainting per percobaan mask")

inpainted_manual = save_image(trial_results[-1], "k2_inpaint_manual.png")
show_images([BASE_IMAGE, overlay_mask(BASE_IMAGE, manual_mask), inpainted_manual],
            ["Sebelum", "Mask manual (final)", f"Sesudah: broken satellite (seed {INPAINT_SEED})"], cols=3,
            suptitle=f'inpaint_engine(image, mask, prompt="{INPAINT_PROMPT[:48]}...")')
