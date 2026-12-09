# [EKSPLORASI] Kriteria 2 — zoom out pada SETIAP kandidat outpainting (rantai lengkap persis seperti run final).
# Run B: konfigurasi final (fill edge, strength 0.95, seed 9) memberi zoom out tanpa bingkai yang menyambung ke semua
# sisi (run_B/outputs/k2_zoom_out.png). Di sini dicek apakah tetap bersih untuk tiap kandidat outpainting.
ZOOM_CONFIGS = [("edge", 0.95, 9)]   # (fill, strength, seed)
imgs, labs = [], []
for cid, out_img in OUT_CANDIDATES:
    for fill, zst, zs in ZOOM_CONFIGS:
        zc, zm = prepare_zoom_out(out_img, ZOOM_EXPAND, ZOOM_OVERLAP, fill, ZOOM_MAX_SIDE)
        z = inpaint_engine(zc, zm, ZOOM_PROMPT, negative_prompt=ZOOM_NEGATIVE_PROMPT, seed=zs, strength=zst)
        imgs += [out_img, save_full(f"k2_zoom_{cid}_{fill}_st{zst}_seed{zs}.jpg", z)]
        labs += [f"outpaint {cid}", f"zoom {fill} st{zst} seed{zs} <- {cid}"]
save_sheet("k2_zoom_search.png", imgs, labs, cols=4, cell=400)
log("k2_zoom", configs=ZOOM_CONFIGS, prompt=ZOOM_PROMPT, outpaint_candidates=[cid for cid, _ in OUT_CANDIDATES])
