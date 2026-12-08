# load_scheduler(): ganti algoritma sampling TANPA memuat ulang model (UNet/VAE/text encoder tetap di GPU).
SCHEDULERS = {
    "Euler A": (EulerAncestralDiscreteScheduler, {}),
    "DPM++": (DPMSolverMultistepScheduler, {"algorithm_type": "dpmsolver++", "use_karras_sigmas": True}),  # DPM++ 2M Karras
    "DDIM": (DDIMScheduler, {}),
}


def load_scheduler(pipe, scheduler_name):
    """Pasang scheduler baru dari config scheduler asli pipeline (beta schedule SD 1.5 tetap sama)."""
    if scheduler_name not in SCHEDULERS:
        raise ValueError(f"Scheduler '{scheduler_name}' tidak dikenal. Pilihan: {list(SCHEDULERS)}")
    cls, kwargs = SCHEDULERS[scheduler_name]
    if not hasattr(pipe, "_base_scheduler_config"):
        pipe._base_scheduler_config = pipe.scheduler.config
    pipe.scheduler = cls.from_config(pipe._base_scheduler_config, **kwargs)
    return pipe


SCHEDULER_STEP_SET = [15, 30]   # baris 1: step sedikit, baris 2: step lebih banyak
SCHEDULER_NAMES = ["Euler A", "DPM++", "DDIM"]
scheduler_images, scheduler_titles = [], []
for steps in SCHEDULER_STEP_SET:
    for name in SCHEDULER_NAMES:
        load_scheduler(pipe, name)
        t0 = time.time()
        img = generate_advanced_image(PROMPT, NEGATIVE_PROMPT, SEED, ADV_GUIDANCE_SCALE, steps)
        dt = time.time() - t0
        scheduler_images.append(save_image(img, f"k1_scheduler_{name.replace(' ', '').replace('+', 'p')}_{steps}.png"))
        scheduler_titles.append(f"{name} ({type(pipe.scheduler).__name__})\n{steps} steps | {dt:.1f} detik")

show_images(scheduler_images, scheduler_titles, cols=len(SCHEDULER_NAMES), size=4.4,
            suptitle=f"Scheduler Comparison (prompt, seed {SEED}, CFG {ADV_GUIDANCE_SCALE} sama)")

pipe.scheduler = ORIGINAL_SCHEDULER  # pulihkan scheduler bawaan agar sel berikutnya konsisten
print("Scheduler dipulihkan ke:", type(pipe.scheduler).__name__)
