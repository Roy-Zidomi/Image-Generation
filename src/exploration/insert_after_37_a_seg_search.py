# [EKSPLORASI] Kriteria 2 — kueri CLIPSeg x threshold relatif (+ skor puncak), lalu kandidat auto-inpainting.
SEG_QUERY_CANDIDATES = ["a blue planet", "the planet earth", "an astronaut in a white spacesuit", "a broken satellite",
                        "a satellite with solar panels", "the black sky"]
THRESHOLDS = [0.4, 0.5, 0.6]
AUTO_CANDIDATES = [
    ("a blue planet", "a detailed planet earth with blue oceans, swirling white clouds and a glowing atmosphere"),
    ("a blue planet", "planet earth with green continents, blue oceans and white clouds, 2D digital art, cartoon illustration"),
    ("a blue planet", "a glowing blue planet earth with a bright atmosphere, vibrant colors, 2D digital art"),
    ("the black sky", "a black starry sky with a colorful purple nebula and the milky way"),
]
if EXPLORE_SEG:
    imgs, labs = [], []
    for q in SEG_QUERY_CANDIDATES:
        for t in THRESHOLDS:
            m, _, peak = segment_mask(SEG_SOURCE_IMAGE, q, t, SEG_DILATE)
            imgs.append(overlay_mask(SEG_SOURCE_IMAGE, m, (0, 200, 0)))
            labs.append(f'"{q}" thr {t} | puncak {peak:.2f} | {np.asarray(m).mean() / 2.55:.1f}% area')
    save_sheet("k2_seg_search.png", imgs, labs, cols=len(THRESHOLDS), cell=260)

    imgs, labs = [], []
    for ai, (q, p) in enumerate(AUTO_CANDIDATES):
        m, _, peak = segment_mask(SEG_SOURCE_IMAGE, q, SEG_THRESHOLD, SEG_DILATE)
        res = inpaint_engine(SEG_SOURCE_IMAGE, m, p, seed=AUTO_INPAINT_SEED)
        save_full(f"k2_auto_inpaint_E{ai}_{q.replace(' ', '_')}.png", res)
        imgs += [overlay_mask(SEG_SOURCE_IMAGE, m, (0, 200, 0)), res]
        labs += [f'mask "{q}" | puncak {peak:.2f}', f"E{ai} auto-inpaint: {p[:60]}"]
    save_sheet("k2_auto_inpaint_search.png", imgs, labs, cols=2, cell=320)
    log("k2_seg", queries=SEG_QUERY_CANDIDATES, thresholds=THRESHOLDS, auto=AUTO_CANDIDATES)
else:
    print("Pencarian CLIPSeg/auto-inpaint dilewati (EXPLORE_SEG = False): kueri, threshold & prompt sudah dipilih.")
