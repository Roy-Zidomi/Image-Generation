# Load base pipeline: Stable Diffusion v1.5 (text-to-image)
pipe = StableDiffusionPipeline.from_pretrained(BASE_MODEL_ID, torch_dtype=DTYPE, **FP16_KWARGS).to(DEVICE)
pipe.set_progress_bar_config(disable=True)

ORIGINAL_SCHEDULER = pipe.scheduler  # PNDM bawaan SD 1.5 (dipulihkan setelah eksperimen scheduler)
print("Pipeline :", type(pipe).__name__, "|", BASE_MODEL_ID)
print("Scheduler bawaan:", type(pipe.scheduler).__name__)
print("Batas prompt CLIP:", pipe.tokenizer.model_max_length - 2, "token")


def count_prompt_tokens(prompt):
    """Jumlah token CLIP (tanpa BOS/EOS). SD 1.5 hanya membaca 75 token pertama."""
    return len(pipe.tokenizer(prompt, add_special_tokens=False, truncation=False)["input_ids"])
