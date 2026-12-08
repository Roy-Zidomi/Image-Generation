# Model khusus inpainting (UNet 9 channel: latent + mask + masked image) sesuai rubrik.
inpaint_pipe = StableDiffusionInpaintPipeline.from_pretrained(INPAINT_MODEL_ID, torch_dtype=DTYPE, **FP16_KWARGS).to(DEVICE)
inpaint_pipe.set_progress_bar_config(disable=True)
print("Pipeline :", type(inpaint_pipe).__name__, "|", INPAINT_MODEL_ID)
print("UNet in_channels:", inpaint_pipe.unet.config.in_channels, "(9 = model inpainting khusus)")
