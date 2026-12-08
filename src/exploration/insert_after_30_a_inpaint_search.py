# [EKSPLORASI] Kriteria 2 — kandidat box mask x prompt inpainting (seed 9 WAJIB).
# Kandidat sengaja beragam (kecil / pas / lebar menimpa astronaut / latar depan) agar catatan trial & error
# di MASK_TRIALS final dapat diambil dari hasil NYATA yang terlihat di sheet ini.
save_sheet("k2_base_image_grid.png", [coord_grid(BASE_IMAGE)], ["BASE_IMAGE + grid koordinat (64 px)"], cols=1, cell=640)
INPAINT_PROMPT_CANDIDATES = [
    "a broken satellite with cracked solar panels lying on the moon surface, debris, digital art",
    "a damaged old satellite with bent solar panels crashed on the lunar ground, scattered debris",
    "broken satellite, solar panels, wreckage on the moon surface",
]
MASK_CANDIDATES = [
    ("A", (255, 140, 500, 345), "rectangle"),   # kanan astronaut, langit -> tanah (posisi mirip referensi)
    ("B", (270, 170, 500, 340), "ellipse"),
    ("C", (240, 200, 500, 380), "rectangle"),   # lebih rendah
    ("D", (330, 230, 450, 320), "rectangle"),   # kecil
    ("E", (200, 140, 480, 360), "rectangle"),   # lebar, berpotensi menimpa astronaut
    ("F", (290, 300, 500, 470), "rectangle"),   # latar depan kanan bawah
]
imgs, labs = [], []
for mlabel, box, shape in MASK_CANDIDATES:
    m = create_manual_mask((W, H), box, shape)
    imgs.append(overlay_mask(BASE_IMAGE, m))
    labs.append(f"mask {mlabel} {box} {shape} | {np.asarray(m).mean() / 2.55:.1f}% area")
    for pi, p in enumerate(INPAINT_PROMPT_CANDIDATES):
        imgs.append(save_full(f"k2_inpaint_mask{mlabel}_I{pi}.png", inpaint_engine(BASE_IMAGE, m, p, seed=INPAINT_SEED)))
        labs.append(f"mask {mlabel} + I{pi} | seed {INPAINT_SEED}")
save_sheet("k2_inpaint_search.png", imgs, labs, cols=1 + len(INPAINT_PROMPT_CANDIDATES), cell=280)
log("k2_inpaint", masks=MASK_CANDIDATES, prompts=INPAINT_PROMPT_CANDIDATES, seed=INPAINT_SEED)
