# [EKSPLORASI] Kriteria 2 — kandidat box mask x prompt inpainting (seed 9 WAJIB).
save_sheet("k2_base_image_grid.png", [coord_grid(BASE_IMAGE)], ["BASE_IMAGE + grid koordinat (64 px)"], cols=1, cell=640)
INPAINT_PROMPT_CANDIDATES = [
    "a broken satellite with cracked solar panels lying on the moon surface, debris, digital art",
    "a damaged old satellite with bent solar panels crashed on the lunar ground, scattered debris",
    "broken satellite, solar panels, wreckage on the moon surface",
]
MASK_CANDIDATES = [
    ("A", (255, 140, 500, 345), "rectangle"),
    ("B", (270, 170, 500, 340), "ellipse"),
    ("C", (240, 200, 500, 380), "rectangle"),
]
imgs, labs = [], []
for mlabel, box, shape in MASK_CANDIDATES:
    m = create_manual_mask((W, H), box, shape)
    imgs.append(overlay_mask(BASE_IMAGE, m))
    labs.append(f"mask {mlabel} {box} {shape}")
    for pi, p in enumerate(INPAINT_PROMPT_CANDIDATES):
        imgs.append(inpaint_engine(BASE_IMAGE, m, p, seed=INPAINT_SEED))
        labs.append(f"mask {mlabel} + I{pi} | seed {INPAINT_SEED}")
save_sheet("k2_inpaint_search.png", imgs, labs, cols=1 + len(INPAINT_PROMPT_CANDIDATES), cell=280)
log("k2_inpaint", masks=MASK_CANDIDATES, prompts=INPAINT_PROMPT_CANDIDATES, seed=INPAINT_SEED)
