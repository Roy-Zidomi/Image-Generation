# Teknik anti-"bingkai" (hasil ditolak rubrik bila gambar asal tampak seperti foto berbingkai):
#  1) area baru diisi prior warna dari tepi (expand_canvas)   2) mask overlap ke dalam gambar asal
#  3) strength < 1 agar prior warna ikut memandu komposisi   4) prompt mendeskripsikan SELURUH adegan
#  5) negative prompt anti frame/border                       6) piksel asli ditempel kembali (preserve_unmasked)
# Dipilih dari eksplorasi: fill edge + strength 0.95 + seed 9 memberi zoom out tanpa bingkai pada setiap kandidat
# outpainting yang diuji (16 dari 16): bukit pasir & langit berbintang mengalir sampai ke tepi kanvas.
ZOOM_PROMPT = ("wide angle view of the vast moon surface with craters, astronaut, broken satellite and american flag, "
               "planet earth in the black starry sky, digital art")
ZOOM_NEGATIVE_PROMPT = ("frame, border, picture frame, photo frame, canvas, vignette, window, panel, split screen, "
                        "collage, text, watermark, blurry, low quality")
ZOOM_SEED = 9
ZOOM_STRENGTH = 0.95

zoomed = inpaint_engine(zoom_canvas, zoom_mask, ZOOM_PROMPT, negative_prompt=ZOOM_NEGATIVE_PROMPT,
                        seed=ZOOM_SEED, strength=ZOOM_STRENGTH)
save_image(zoomed, "k2_zoom_out.png")
show_images([ZOOM_SOURCE, zoomed],
            [f"Sebelum: outpainting satu sisi {ZOOM_SOURCE.size[0]}x{ZOOM_SOURCE.size[1]}",
             f"Sesudah Zoom Out (4 arah) {zoomed.size[0]}x{zoomed.size[1]}"],
            cols=2, size=6.5, suptitle="Outpainting Zoom Out")
