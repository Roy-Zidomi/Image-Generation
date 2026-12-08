# Eksperimen Guidance Scale (CFG): hanya CFG yang berubah; prompt, negative prompt, seed & steps dikunci.
CFG_VALUES = [2.0, 7.5, 16.0]   # rendah, default, tinggi
CFG_STEPS = ADV_NUM_INFERENCE_STEPS

cfg_images = []
for g in CFG_VALUES:
    img = generate_advanced_image(PROMPT, NEGATIVE_PROMPT, SEED, g, CFG_STEPS)
    cfg_images.append(save_image(img, f"k1_cfg_{g}.png"))

show_images(cfg_images, [f"CFG Scale: {g}" for g in CFG_VALUES], cols=len(CFG_VALUES),
            suptitle=f"Guidance Scale Comparison (seed {SEED}, {CFG_STEPS} steps)")
