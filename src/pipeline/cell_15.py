# Eksperimen Inference Steps: step rendah (5–15) vs step tinggi (30–50); CFG, prompt & seed dikunci.
STEP_VALUES = [5, 10, 15, 30, 50]
STEPS_CFG = 7.5

step_images, step_times = [], []
for s in STEP_VALUES:
    t0 = time.time()
    img = generate_advanced_image(PROMPT, NEGATIVE_PROMPT, SEED, STEPS_CFG, s)
    step_times.append(time.time() - t0)
    step_images.append(save_image(img, f"k1_steps_{s}.png"))

show_images(step_images, [f"Inference Step: {s}\n({t:.1f} detik)" for s, t in zip(STEP_VALUES, step_times)],
            cols=len(STEP_VALUES), size=3.6,
            suptitle=f"Inference Steps Comparison (seed {SEED}, CFG {STEPS_CFG})")
