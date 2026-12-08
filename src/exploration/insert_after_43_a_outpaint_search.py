# [EKSPLORASI] Kriteria 2 — outpainting satu sisi: seed x strength.
OUT_SEEDS = [9, 21, 77, 123]
OUT_STRENGTHS = [1.0, 0.92]
imgs, labs = [], []
for s in OUT_SEEDS:
    for st in OUT_STRENGTHS:
        imgs.append(save_full(f"k2_outpaint_seed{s}_st{st}.jpg",
                              inpaint_engine(outpaint_canvas, outpaint_mask, OUTPAINT_PROMPT,
                                             negative_prompt=OUTPAINT_NEGATIVE_PROMPT, seed=s, strength=st)))
        labs.append(f"outpaint {OUTPAINT_DIRECTION} | seed {s} | strength {st}")
save_sheet("k2_outpaint_search.png", imgs, labs, cols=len(OUT_STRENGTHS), cell=420)
log("k2_outpaint", seeds=OUT_SEEDS, strengths=OUT_STRENGTHS, prompt=OUTPAINT_PROMPT)
