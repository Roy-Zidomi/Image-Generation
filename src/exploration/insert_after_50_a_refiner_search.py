# [EKSPLORASI] Refiner — variasi strength (kecil) & 2 prompt.
REFINER_STRENGTHS = [0.2, 0.3, 0.4]
REFINER_PROMPTS = [REFINER_PROMPT, PROMPT]
imgs, labs = [], []
for rp in REFINER_PROMPTS:
    base = None
    for st in REFINER_STRENGTHS:
        b, r = generate_with_refiner(rp, REFINER_NEGATIVE_PROMPT, REFINER_SEED, BASE_STEPS, 7.5, st, REFINER_STEPS)
        if base is None:
            base = b
            imgs.append(b)
            labs.append(f"BASE | {rp[:40]}")
        imgs.append(r)
        labs.append(f"REFINED strength {st} | sharp {sharpness(r):.0f} (base {sharpness(b):.0f})")
save_sheet("k2_refiner_search.png", imgs, labs, cols=1 + len(REFINER_STRENGTHS), cell=320)
log("k2_refiner", strengths=REFINER_STRENGTHS, prompts=REFINER_PROMPTS, seed=REFINER_SEED)
