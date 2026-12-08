# Input outpainting = hasil inpainting (otomatis; boleh diganti inpainted_manual).
OUTPAINT_SOURCE = inpainted_auto
OUTPAINT_DIRECTION = "right"   # "left" | "right" | "top" | "bottom"
OUTPAINT_EXPAND = 256          # px area baru (kelipatan 8)
OUTPAINT_OVERLAP = 24          # px mask masuk ke gambar asli agar sambungan dibuat ulang mulus
OUTPAINT_FILL = "edge"         # isi awal area baru: "edge" | "reflect" | "blur" | "gray"


def expand_canvas(image, left=0, top=0, right=0, bottom=0, overlap=24, fill="edge", blur_radius=24, noise=10, seed=0):
    """Perbesar kanvas ke arah mana pun. Return (canvas RGB, mask L).

    canvas: gambar asli (piksel persis) + area baru berisi 'prior' warna dari tepi gambar (diblur + noise)
            sehingga model melanjutkan langit/tanah yang sama, bukan membuat bingkai.
    mask  : 255 = area baru (+ overlap px ke dalam gambar asli pada sisi yang diperluas), 0 = dipertahankan.
    """
    image = image.convert("RGB")
    w, h = image.size
    image = image.crop((0, 0, w - w % 8, h - h % 8))          # dimensi kelipatan 8
    w, h = image.size
    left, top, right, bottom = (int(v) - int(v) % 8 for v in (left, top, right, bottom))
    new_w, new_h = w + left + right, h + top + bottom
    arr = np.asarray(image)
    if fill in ("edge", "reflect"):
        padded = np.pad(arr, ((top, bottom), (left, right), (0, 0)), mode=fill)
        canvas = Image.fromarray(padded).filter(ImageFilter.GaussianBlur(blur_radius))
    elif fill == "blur":
        canvas = image.resize((new_w, new_h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur_radius * 2))
    elif fill == "gray":
        canvas = Image.new("RGB", (new_w, new_h), (127, 127, 127))
    else:
        raise ValueError(f"fill tidak dikenal: {fill}")
    if noise:
        rng = np.random.default_rng(seed)
        noisy = np.asarray(canvas).astype(np.int16) + rng.normal(0, noise, (new_h, new_w, 3)).astype(np.int16)
        canvas = Image.fromarray(np.clip(noisy, 0, 255).astype(np.uint8))
    canvas.paste(image, (left, top))
    ol, ot, orr, ob = (overlap if v else 0 for v in (left, top, right, bottom))
    mask = Image.new("L", (new_w, new_h), 255)
    mask.paste(Image.new("L", (w - ol - orr, h - ot - ob), 0), (left + ol, top + ot))
    return canvas, mask


def prepare_outpainting(image, direction="right", expand_pixels=256, overlap=24, fill="edge"):
    """Outpainting SATU arah: 'left' | 'right' | 'top' | 'bottom' (alias: kiri/kanan/atas/bawah, up/down)."""
    alias = {"kiri": "left", "kanan": "right", "atas": "top", "bawah": "bottom", "up": "top", "down": "bottom"}
    direction = alias.get(direction, direction)
    if direction not in ("left", "right", "top", "bottom"):
        raise ValueError("direction harus 'left', 'right', 'top', atau 'bottom'")
    pads = {"left": 0, "top": 0, "right": 0, "bottom": 0}
    pads[direction] = expand_pixels
    return expand_canvas(image, **pads, overlap=overlap, fill=fill)


# Bukti fungsi mendukung 4 arah (hanya menyiapkan kanvas, tanpa generate):
demo = [prepare_outpainting(OUTPAINT_SOURCE, d, 128, OUTPAINT_OVERLAP, OUTPAINT_FILL) for d in ["left", "right", "top", "bottom"]]
show_images([overlay_mask(c, m, (255, 160, 0)) for c, m in demo],
            [f"direction='{d}' -> {c.size[0]}x{c.size[1]}" for d, (c, m) in zip(["left", "right", "top", "bottom"], demo)],
            cols=4, size=3.6, suptitle="prepare_outpainting(): kanvas + mask untuk tiap arah (oranye = area yang akan digenerate)")

outpaint_canvas, outpaint_mask = prepare_outpainting(OUTPAINT_SOURCE, OUTPAINT_DIRECTION, OUTPAINT_EXPAND,
                                                     OUTPAINT_OVERLAP, OUTPAINT_FILL)
print(f"Input {OUTPAINT_SOURCE.size} -> kanvas {outpaint_canvas.size} (arah: {OUTPAINT_DIRECTION}, +{OUTPAINT_EXPAND}px)")
show_images([outpaint_canvas, outpaint_mask, overlay_mask(outpaint_canvas, outpaint_mask, (255, 160, 0))],
            ["Kanvas (prior warna dari tepi)", "Mask (putih = generate)", "Overlay"], cols=3, size=4.6)
