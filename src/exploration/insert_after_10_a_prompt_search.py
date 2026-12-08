# [EKSPLORASI] Kriteria 1 — cari prompt yang memunculkan 4 elemen kunci pada seed 222.
# simple = default (50 steps, CFG 7.5); advanced = beberapa kombinasi (CFG, steps).
PROMPT_CANDIDATES = [
    "2D digital art illustration of an astronaut in a white spacesuit standing on the moon surface, planet Earth in the starry black sky, flat vector style, clean lines",
    "flat 2D cartoon illustration, astronaut in a white space suit on the moon, the Earth visible in the starry sky, digital art, simple shapes",
    "digital art of an astronaut wearing a white spacesuit on the lunar surface, planet Earth rising in the black starry sky, 2D illustration, vector art",
    "a cute astronaut in a white suit standing on the moon, big planet Earth in the sky, stars, 2D flat digital illustration, minimalist",
    "astronaut in a white spacesuit on the moon surface with craters, planet Earth in the night sky, 2D digital art, cartoon illustration, vibrant colors",
    "vector illustration of an astronaut in a white spacesuit on the moon surface, the blue planet Earth in a black sky full of stars, 2D digital art",
    "2D digital painting of an astronaut in a white spacesuit on the dusty lunar surface, Earth glowing in the starry sky, illustration",
    "children's book illustration of an astronaut in a white spacesuit on the moon, planet Earth in the starry sky, 2D digital art, flat colors",
]
ADV_SETTINGS = [(7.5, 30), (9.0, 40), (11.0, 50)]

if EXPLORE_K1_PROMPTS:
    for idx, p in enumerate(PROMPT_CANDIDATES):
        n = count_prompt_tokens(p)
        imgs = [save_full(f"k1_P{idx}_simple.png", generate_simple_image(p, NEGATIVE_PROMPT, SEED))]
        labs = [f"P{idx} SIMPLE (50 st, cfg 7.5) | {n} tok"]
        for g, st in ADV_SETTINGS:
            imgs.append(save_full(f"k1_P{idx}_adv_cfg{g}_st{st}.png",
                                  generate_advanced_image(p, NEGATIVE_PROMPT, SEED, g, st)))
            labs.append(f"P{idx} ADVANCED cfg {g}, {st} steps")
        save_sheet(f"k1_prompt_P{idx}.png", imgs, labs, cols=4, cell=300)
        log("k1_prompt", idx=idx, prompt=p, tokens=n, adv_settings=ADV_SETTINGS)
else:
    print("Pencarian prompt K1 dilewati (EXPLORE_K1_PROMPTS = False).")
