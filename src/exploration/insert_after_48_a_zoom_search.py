# [EKSPLORASI] Kriteria 2 — zoom out: fill x strength x seed. Cari yang TANPA efek bingkai.
ZOOM_FILLS = ["edge", "blur"]
ZOOM_STRENGTHS = [1.0, 0.92]
ZOOM_SEEDS = [9, 21, 77]
imgs, labs = [], []
for fill in ZOOM_FILLS:
    zc, zm = prepare_zoom_out(ZOOM_SOURCE, ZOOM_EXPAND, ZOOM_OVERLAP, fill, ZOOM_MAX_SIDE)
    for st in ZOOM_STRENGTHS:
        for s in ZOOM_SEEDS:
            imgs.append(save_full(f"k2_zoom_{fill}_st{st}_seed{s}.jpg",
                                  inpaint_engine(zc, zm, ZOOM_PROMPT, negative_prompt=ZOOM_NEGATIVE_PROMPT,
                                                 seed=s, strength=st)))
            labs.append(f"zoom fill={fill} | strength {st} | seed {s}")
save_sheet("k2_zoom_search.png", imgs, labs, cols=len(ZOOM_SEEDS), cell=400)
log("k2_zoom", fills=ZOOM_FILLS, strengths=ZOOM_STRENGTHS, seeds=ZOOM_SEEDS, prompt=ZOOM_PROMPT)
