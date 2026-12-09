# Outpainting satu sisi memakai inpaint_engine() di atas kanvas yang sudah diperluas.
# Dipilih dari eksplorasi (2 prompt x 4 seed x strength 1.0/0.92 pada gambar ini): seed 123 + strength 0.92
# memunculkan bendera Amerika bertiang di sisi kanan dengan horizon, bukit pasir, dan langit yang menyambung; seed
# lain memberi bulan/planet bergaya foto atau piringan bintang raksasa. Strength < 1 menjaga warna prior dari tepi.
OUTPAINT_PROMPT = ("an american flag planted on the moon surface next to a broken satellite, "
                   "planet earth in the starry black sky, digital art")
OUTPAINT_NEGATIVE_PROMPT = "frame, border, split screen, panel, text, watermark, blurry, low quality, distorted"
OUTPAINT_SEED = 123
OUTPAINT_STRENGTH = 0.92

outpainted = inpaint_engine(outpaint_canvas, outpaint_mask, OUTPAINT_PROMPT,
                            negative_prompt=OUTPAINT_NEGATIVE_PROMPT, seed=OUTPAINT_SEED, strength=OUTPAINT_STRENGTH)
save_image(outpainted, "k2_outpaint_one_side.png")
show_images([OUTPAINT_SOURCE, outpainted],
            [f"Sebelum {OUTPAINT_SOURCE.size[0]}x{OUTPAINT_SOURCE.size[1]}",
             f"Sesudah outpainting ke '{OUTPAINT_DIRECTION}' {outpainted.size[0]}x{outpainted.size[1]}"],
            cols=2, size=6, suptitle="Outpainting satu sisi (input: hasil inpainting)")
