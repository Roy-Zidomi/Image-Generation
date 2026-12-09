# [EKSPLORASI] Kriteria 2 — kandidat box mask x prompt x guidance scale inpainting (seed 9 WAJIB).
# Kandidat sengaja beragam (kecil / pas / lebar menimpa astronaut / menimpa Bumi / latar depan) agar catatan
# trial & error di MASK_TRIALS final dapat diambil dari hasil NYATA yang terlihat di sheet ini.
# Koordinat untuk gambar dasar P4 (run A): astronaut x~115-262 y~93-350, Bumi x~335-512 y~20-150.
save_sheet("k2_base_image_grid.png", [coord_grid(BASE_IMAGE)], ["BASE_IMAGE + grid koordinat (64 px)"], cols=1, cell=640)
INPAINT_PROMPT_CANDIDATES = [   # J0, J1, J2 (run B)
    "a broken satellite with cracked solar panels lying on the moon surface, debris, 2D digital art, cartoon illustration",
    "a crashed satellite with broken blue solar panels and a bent antenna on the sand, 2D digital art, cartoon illustration",
    "broken space satellite, damaged solar panels, scattered wreckage, 2D cartoon illustration, vibrant colors",
]
INPAINT_GUIDANCE_CANDIDATES = [7.5, 12.0]
MASK_CANDIDATES = [
    ("A", (272, 150, 500, 340), "rectangle"),   # kanan astronaut, horizon -> tanah (posisi mirip referensi)
    ("B", (280, 170, 500, 360), "ellipse"),
    ("C", (280, 230, 500, 420), "rectangle"),   # lebih rendah (latar depan kanan)
    ("D", (350, 250, 440, 320), "rectangle"),   # kecil
    ("E", (190, 160, 470, 380), "rectangle"),   # lebar, menimpa sisi kanan astronaut
    ("F", (264, 104, 504, 400), "rectangle"),   # tinggi, menimpa bagian bawah Bumi
]
if EXPLORE_INPAINT:
    imgs, labs = [], []
    for mlabel, box, shape in MASK_CANDIDATES:
        m = create_manual_mask((W, H), box, shape)
        imgs.append(overlay_mask(BASE_IMAGE, m))
        labs.append(f"mask {mlabel} {box} {shape} | {np.asarray(m).mean() / 2.55:.1f}% area")
        for pi, p in enumerate(INPAINT_PROMPT_CANDIDATES):
            for g in INPAINT_GUIDANCE_CANDIDATES:
                res = inpaint_engine(BASE_IMAGE, m, p, seed=INPAINT_SEED, guidance_scale=g)
                imgs.append(save_full(f"k2_inpaint_mask{mlabel}_J{pi}_g{g}.png", res))
                labs.append(f"mask {mlabel} + J{pi} | CFG {g} | seed {INPAINT_SEED}")
    save_sheet("k2_inpaint_search.png", imgs, labs,
               cols=1 + len(INPAINT_PROMPT_CANDIDATES) * len(INPAINT_GUIDANCE_CANDIDATES), cell=256)
    log("k2_inpaint", masks=MASK_CANDIDATES, prompts=INPAINT_PROMPT_CANDIDATES, guidance=INPAINT_GUIDANCE_CANDIDATES,
        seed=INPAINT_SEED)
else:
    print("Pencarian inpainting dilewati (EXPLORE_INPAINT = False): mask/prompt/CFG final sudah dipilih dari run B.")
