# Hyperparameter tambahan (prompt, negative prompt & seed tetap sama dengan generate_simple_image)
# Dipilih dari eksplorasi (cfg/steps 7.5/30, 9/40, 11/50 untuk prompt P4): 9.0/40 paling bersih — komposisi
# selaras dengan simple, tanpa kaki yang menyatu dengan tanah (11/50) atau bercak gelap di tanah (7.5/30).
ADV_GUIDANCE_SCALE = 9.0
ADV_NUM_INFERENCE_STEPS = 40


def generate_advanced_image(prompt, negative_prompt, seed, guidance_scale, num_inference_steps):
    """Text-to-image dengan kontrol hyperparameter: guidance_scale (CFG) & num_inference_steps."""
    generator = make_generator(seed)
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        guidance_scale=guidance_scale,
        num_inference_steps=num_inference_steps,
        generator=generator,
    )
    warn_if_nsfw(result, "advanced")
    return result.images[0]


advanced_image = generate_advanced_image(PROMPT, NEGATIVE_PROMPT, SEED, ADV_GUIDANCE_SCALE, ADV_NUM_INFERENCE_STEPS)
save_image(advanced_image, "k1_advanced_image.png")
show_images(
    [simple_image, advanced_image],
    ["generate_simple_image()\n(default: 50 steps, CFG 7.5)",
     f"generate_advanced_image()\n(CFG {ADV_GUIDANCE_SCALE}, {ADV_NUM_INFERENCE_STEPS} steps)"],
    cols=2, size=5.5, suptitle=f"Prompt & seed ({SEED}) sama, konfigurasi berbeda",
)
