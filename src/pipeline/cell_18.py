# Batch inference: 4 gambar dalam SATU pemanggilan pipeline (num_images_per_prompt=4), tampil grid 2x2.
BATCH_SIZE = 4


def generate_batch_images(prompt, negative_prompt, seed, num_images=4, guidance_scale=7.5, num_inference_steps=30):
    generator = make_generator(seed)
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        guidance_scale=guidance_scale,
        num_inference_steps=num_inference_steps,
        num_images_per_prompt=num_images,
        generator=generator,
    )
    warn_if_nsfw(result, "batch")
    return result.images


t0 = time.time()
batch_images = generate_batch_images(PROMPT, NEGATIVE_PROMPT, SEED, num_images=BATCH_SIZE,
                                     guidance_scale=ADV_GUIDANCE_SCALE, num_inference_steps=ADV_NUM_INFERENCE_STEPS)
print(f"{len(batch_images)} gambar dihasilkan dalam {time.time() - t0:.1f} detik (satu kali pemanggilan)")
for i, img in enumerate(batch_images):
    save_image(img, f"k1_batch_{i + 1}.png")
show_images(batch_images, [f"Image {i + 1}" for i in range(len(batch_images))], cols=2, size=5,
            suptitle="Batch Inference from One Prompt (grid 2x2)")
