# Gambar dasar WAJIB berasal dari fungsi Kriteria 1 (bukan gambar baru/sumber lain).
BASE_IMAGE = advanced_image   # hasil generate_advanced_image(); bisa diganti simple_image
W, H = BASE_IMAGE.size


def create_manual_mask(size, box, shape="rectangle"):
    """Mask hardcode. Putih (255) = area yang diganti, hitam (0) = dipertahankan. box = (x0, y0, x1, y1)."""
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    if shape == "ellipse":
        draw.ellipse(box, fill=255)
    else:
        draw.rectangle(box, fill=255)
    return mask


# Trial & error: koordinat dicoba bertahap dengan prompt, CFG, dan seed 9 yang sama (hasil tiap percobaan ditampilkan
# di sel berikutnya). Target: tanah kosong di kanan astronaut (x~115-262) tanpa menyentuh Bumi (kanan atas, y<~150).
# Catatan = hasil yang benar-benar terlihat saat eksplorasi (docs/DECISIONS.md §2).
MASK_TRIALS = [
    # (label, box (x0, y0, x1, y1), bentuk, catatan hasil pengamatan)
    ("Percobaan 1", (350, 250, 440, 320), "rectangle",
     "terlalu kecil (2.5% gambar): satelit tidak muncul, hanya pasir + bayangan samar"),
    ("Percobaan 2", (190, 160, 470, 380), "rectangle",
     "menimpa astronaut: panel surya muncul, tapi lengan kanan & lencana dada astronaut hilang"),
    ("Percobaan 3", (272, 150, 500, 340), "rectangle",
     "kanan atas: hanya satu panel surya bersandar, belum terbaca sebagai satelit"),
    ("Percobaan 4 (final)", (280, 230, 500, 420), "rectangle",
     "tanah kosong kanan bawah: satelit utuh (badan + panel surya), astronaut & Bumi tidak tersentuh"),
]
trial_masks = [create_manual_mask((W, H), box, shape) for _, box, shape, _ in MASK_TRIALS]
show_images([overlay_mask(BASE_IMAGE, m) for m in trial_masks],
            [f"{label}\nbox={box}" for label, box, _, _ in MASK_TRIALS], cols=len(MASK_TRIALS),
            suptitle="Manual masking (hardcode) — trial & error koordinat")
for label, box, _, note in MASK_TRIALS:
    print(f"{label:22s} {str(box):22s} -> {note}")

manual_mask = trial_masks[-1]
FINAL_MASK_BOX = MASK_TRIALS[-1][1]
show_images([BASE_IMAGE, manual_mask, overlay_mask(BASE_IMAGE, manual_mask)],
            ["Gambar dasar (generate_advanced_image)", f"Mask manual final {FINAL_MASK_BOX}", "Overlay mask"], cols=3)
