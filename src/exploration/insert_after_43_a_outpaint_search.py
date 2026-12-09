# [EKSPLORASI] Kriteria 2 — outpainting satu sisi: (prompt, negative) x seed x strength, input = OUTPAINT_SOURCE final.
# Run B: hasil sangat bergantung pada seed (bendera / piringan bintang raksasa / permukaan bulan bergaya foto), dan
# gambar inpainting final kini berbeda -> diuji ulang. O1 = gaya 2D disamakan dengan gambar dasar + tanpa "satellite"
# (run B: kata itu memunculkan piringan ganda). Tiap kandidat di-zoom out di sel eksplorasi setelah sel zoom.
OUT_PROMPT_CANDIDATES = [   # (prompt, negative prompt)
    ("an american flag planted on the moon surface next to a broken satellite, planet earth in the starry black sky, "
     "digital art",
     "frame, border, split screen, panel, text, watermark, blurry, low quality, distorted"),
    ("an american flag on a flagpole planted in the orange sand dunes of the moon, black starry sky, "
     "2D digital art, cartoon illustration, vibrant colors",
     "frame, border, split screen, panel, text, watermark, blurry, low quality, distorted, photorealistic, photo"),
]
OUT_SEEDS = [9, 21, 77, 123]
OUT_STRENGTHS = [1.0, 0.92]
OUT_CANDIDATES = []   # (id, image) -> dipakai sel eksplorasi zoom out
imgs, labs = [], []
for pi, (p, neg) in enumerate(OUT_PROMPT_CANDIDATES):
    for s in OUT_SEEDS:
        for st in OUT_STRENGTHS:
            cid = f"O{pi}_seed{s}_st{st}"
            img = inpaint_engine(outpaint_canvas, outpaint_mask, p, negative_prompt=neg, seed=s, strength=st)
            OUT_CANDIDATES.append((cid, img))
            imgs.append(save_full(f"k2_outpaint_{cid}.jpg", img))
            labs.append(f"outpaint {OUTPAINT_DIRECTION} | O{pi} | seed {s} | strength {st}")
save_sheet("k2_outpaint_search.png", imgs, labs, cols=2 * len(OUT_STRENGTHS), cell=420)
log("k2_outpaint", prompts=OUT_PROMPT_CANDIDATES, seeds=OUT_SEEDS, strengths=OUT_STRENGTHS)
