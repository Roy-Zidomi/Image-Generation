# [EKSPLORASI] Refiner — base steps x strength (kecil) x upscale, untuk 2 prompt.
# Run A: base 25 langkah -> refiner 0.2-0.4 pada ukuran sama hanya mengubah sedikit (skor ketajaman turun).
REFINER_PROMPTS = [
    "a cyberpunk man in a leather jacket standing in a neon-lit city street at night, rain, reflections, "
    "highly detailed digital art",
    PROMPT,
]
REFINER_VARIANTS = [   # (base_steps, strength, upscale)
    (25, 0.3, 1.0), (15, 0.3, 1.0), (15, 0.4, 1.0), (25, 0.3, 1.5), (25, 0.4, 1.5),
]
if EXPLORE_REFINER:
    imgs, labs = [], []
    for ri, rp in enumerate(REFINER_PROMPTS):
        bases = {}
        for bs, st, up in REFINER_VARIANTS:
            b, r = generate_with_refiner(rp, REFINER_NEGATIVE_PROMPT, REFINER_SEED, bs, 7.5, st, REFINER_STEPS, up)
            if bs not in bases:
                bases[bs] = b
                imgs.append(save_full(f"k2_refiner_R{ri}_base{bs}.png", b))
                labs.append(f"BASE {bs} st | sharp {sharpness(b):.0f} | {rp[:34]}")
            b_cmp = b if b.size == r.size else b.resize(r.size, Image.LANCZOS)
            imgs.append(save_full(f"k2_refiner_R{ri}_b{bs}_s{st}_x{up}.png", r))
            labs.append(f"REFINED b{bs} s{st} x{up} {r.size[0]}px | sharp {sharpness(r):.0f} (base {sharpness(b_cmp):.0f})")
    save_sheet("k2_refiner_search.png", imgs, labs, cols=2 + len(REFINER_VARIANTS), cell=300)
    log("k2_refiner", variants=REFINER_VARIANTS, prompts=REFINER_PROMPTS, seed=REFINER_SEED, steps=REFINER_STEPS)
else:
    print("Pencarian refiner dilewati (EXPLORE_REFINER = False): prompt/langkah/strength sudah dipilih dari run B.")
