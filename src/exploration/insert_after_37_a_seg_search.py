# [EKSPLORASI] Kriteria 2 — kueri CLIPSeg x threshold, lalu 2 kandidat auto-inpainting.
SEG_QUERY_CANDIDATES = ["the planet earth", "the astronaut", "the broken satellite", "the starry sky", "the helmet visor"]
THRESHOLDS = [0.3, 0.4, 0.5]
imgs, labs = [], []
for q in SEG_QUERY_CANDIDATES:
    for t in THRESHOLDS:
        m, _ = segment_mask(SEG_SOURCE_IMAGE, q, t, SEG_DILATE)
        imgs.append(overlay_mask(SEG_SOURCE_IMAGE, m, (0, 200, 0)))
        labs.append(f'"{q}" thr {t} | {np.asarray(m).mean() / 2.55:.0f}% area')
save_sheet("k2_seg_search.png", imgs, labs, cols=len(THRESHOLDS), cell=260)

AUTO_CANDIDATES = [
    ("the planet earth", "a detailed planet earth with blue oceans, swirling white clouds and a glowing atmosphere"),
    ("the starry sky", "a black starry sky with a colorful purple nebula and the milky way"),
]
imgs, labs = [], []
for q, p in AUTO_CANDIDATES:
    m, _ = segment_mask(SEG_SOURCE_IMAGE, q, SEG_THRESHOLD, SEG_DILATE)
    res = inpaint_engine(SEG_SOURCE_IMAGE, m, p, seed=AUTO_INPAINT_SEED)
    save_full(f"k2_auto_inpaint_{q.replace(' ', '_')}.png", res)
    imgs += [overlay_mask(SEG_SOURCE_IMAGE, m, (0, 200, 0)), res]
    labs += [f'mask "{q}"', f"auto-inpaint: {p[:60]}"]
save_sheet("k2_auto_inpaint_search.png", imgs, labs, cols=2, cell=320)
log("k2_seg", queries=SEG_QUERY_CANDIDATES, thresholds=THRESHOLDS, auto=AUTO_CANDIDATES)
