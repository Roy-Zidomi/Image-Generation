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


# Trial & error: koordinat dicoba bertahap. Target: area kosong di kanan astronaut, di atas tanah bulan,
# tidak menutupi astronaut maupun Bumi.
# TODO(agent): isi koordinat & alasan dari hasil eksplorasi yang BENAR-BENAR diamati (docs/DECISIONS.md).
MASK_TRIALS = [
    # (label, box (x0, y0, x1, y1), bentuk, catatan hasil pengamatan)
    ("Percobaan 1", (330, 230, 450, 320), "rectangle", "belum diverifikasi (diisi setelah melihat hasil eksplorasi)"),
    ("Percobaan 2", (200, 140, 480, 360), "rectangle", "belum diverifikasi (diisi setelah melihat hasil eksplorasi)"),
    ("Percobaan 3 (final)", (255, 140, 500, 345), "rectangle", "belum diverifikasi (diisi setelah melihat hasil eksplorasi)"),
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
