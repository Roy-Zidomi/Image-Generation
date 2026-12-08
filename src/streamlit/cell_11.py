%%writefile -a logic.py

DEFAULT_EDIT_NEGATIVE = "blurry, low quality, distorted, deformed, text, watermark, frame, border, picture frame"


def run_inpainting(pipe, image, mask, prompt, strength, negative_prompt=DEFAULT_EDIT_NEGATIVE,
                   num_inference_steps=30, guidance_scale=7.5, seed=None):
    # Pastikan konversi RGB/L dan Resize Mask (Nearest)
    if image.mode != "RGB": image = image.convert("RGB")
    if mask.mode != "L": mask = mask.convert("L")

    # Resize Mask agar tajam
    if image.size != mask.size:
        mask = mask.resize(image.size, resample=Image.NEAREST)

    # Resolusi harus kelipatan 8; height/width WAJIB dioper (default pipeline 512x512 -> kanvas zoom out jadi kecil/gepeng)
    w, h = image.size
    w8, h8 = w - w % 8, h - h % 8
    if (w8, h8) != (w, h):
        image, mask = image.crop((0, 0, w8, h8)), mask.crop((0, 0, w8, h8))
    generator = torch.Generator(device=pipe.device).manual_seed(int(seed)) if seed is not None else None

    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=image,
        mask_image=mask,
        height=h8,
        width=w8,
        strength=float(strength),
        num_inference_steps=num_inference_steps,
        guidance_scale=guidance_scale,
        generator=generator,
    ).images[0]

    # Tempel kembali piksel asli di luar mask agar area yang tidak dicoret tidak berubah
    result = Image.composite(result, image, mask.filter(ImageFilter.GaussianBlur(3)))

    return result

def prepare_outpainting(image, expand_pixels=128, overlap=16, max_side=1024):
    # Batas aman VRAM T4: jika kanvas akan > max_side, perkecil gambar dulu (efek zoom out tetap terjadi)
    if max(image.size) + 2 * expand_pixels > max_side:
        s = (max_side - 2 * expand_pixels) / max(image.size)
        image = image.resize((int(image.width * s) // 8 * 8, int(image.height * s) // 8 * 8), Image.LANCZOS)

    ### MULAI CODE ###
    w, h = image.size
    new_w = w + expand_pixels * 2
    new_h = h + expand_pixels * 2

    # Safety: Resolusi kelipatan 8
    new_w -= (new_w % 8)
    new_h -= (new_h % 8)

    ### SELESAI CODE ###

    # Background Blur
    bg = image.resize((new_w, new_h), resample=Image.BICUBIC)
    bg = bg.filter(ImageFilter.GaussianBlur(radius=50))

    canvas = bg.copy()
    paste_x = (new_w - w) // 2
    paste_y = (new_h - h) // 2
    canvas.paste(image, (paste_x, paste_y))

    # Masker (Putih = Edit, Hitam = Keep)
    mask = Image.new("L", (new_w, new_h), 255)
    # overlap: area putih masuk sedikit ke tepi gambar asli agar sambungan dibuat ulang (cegah efek "bingkai")
    inner_box = Image.new("L", (w - 2 * overlap, h - 2 * overlap), 0)

    ### MULAI CODE ###

    mask.paste(inner_box, (paste_x + overlap, paste_y + overlap))

    ### SELESAI CODE ###

    return canvas, mask
