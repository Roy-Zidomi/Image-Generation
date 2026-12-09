# Inpainting memakai mask OTOMATIS (CLIPSeg) pada gambar hasil inpainting manual.
# Dipilih dari 4 kandidat eksplorasi: Bumi kartun berubah jelas menjadi Bumi detail (laut biru, benua, awan) dan
# tetap menyatu; varian "cartoon" memberi tepi terpotong / warna yang tidak seperti Bumi (docs/DECISIONS.md §2).
AUTO_INPAINT_PROMPT = "a detailed planet earth with blue oceans, swirling white clouds and a glowing atmosphere"
AUTO_INPAINT_SEED = 9

inpainted_auto = inpaint_engine(SEG_SOURCE_IMAGE, auto_mask, AUTO_INPAINT_PROMPT, seed=AUTO_INPAINT_SEED)
save_image(inpainted_auto, "k2_inpaint_auto.png")
show_images([SEG_SOURCE_IMAGE, overlay_mask(SEG_SOURCE_IMAGE, auto_mask, (0, 200, 0)), inpainted_auto],
            ["Sebelum (hasil inpainting manual)", f'Mask otomatis: "{SEG_TARGET}"', "Sesudah (auto-mask inpainting)"],
            cols=3, suptitle="Inpainting menggunakan automasking")
