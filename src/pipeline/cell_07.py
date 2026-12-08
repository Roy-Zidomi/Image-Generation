# --- Konstanta wajib dari rubrik ---
SEED = 222
NEGATIVE_PROMPT = ("photorealistic, realistic, photograph, 3d render, messy, blurry, low quality, bad art, "
                   "ugly, sketch, grainy, unfinished, chromatic aberration")

# Prompt dipakai SAMA PERSIS di generate_simple_image() dan generate_advanced_image().
# Elemen kunci diletakkan di depan: astronaut + white spacesuit, moon surface, Earth in the sky, gaya 2D digital art.
# Dipilih dari 8 kandidat eksplorasi (P4, seed 222): simple & advanced memuat keempat elemen (docs/DECISIONS.md §1).
PROMPT = ("astronaut in a white spacesuit on the moon surface with craters, planet Earth in the night sky, "
          "2D digital art, cartoon illustration, vibrant colors")

n_tokens = count_prompt_tokens(PROMPT)
print(f"Jumlah token prompt: {n_tokens}/75")
assert n_tokens <= 75, "Prompt > 75 token: bagian akhir akan terpotong. Persingkat prompt!"


def generate_simple_image(prompt, negative_prompt, seed):
    """Text-to-image standar dengan StableDiffusionPipeline (stable-diffusion-v1-5).
    Hanya 3 parameter dasar; sisanya memakai default pipeline (50 inference steps, guidance scale 7.5)."""
    generator = make_generator(seed)
    result = pipe(prompt=prompt, negative_prompt=negative_prompt, generator=generator)
    warn_if_nsfw(result, "simple")
    return result.images[0]


simple_image = generate_simple_image(PROMPT, NEGATIVE_PROMPT, SEED)
save_image(simple_image, "k1_simple_image.png")
show_images([simple_image], [f"generate_simple_image() | seed {SEED}"], size=6)
