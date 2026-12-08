# Model segmentation berbasis teks (CLIPSeg): mask dibuat otomatis dari deskripsi objek.
seg_processor = CLIPSegProcessor.from_pretrained(SEG_MODEL_ID)
seg_model = CLIPSegForImageSegmentation.from_pretrained(SEG_MODEL_ID).to(DEVICE).eval()
print("Model segmentation:", SEG_MODEL_ID, "|", type(seg_model).__name__)
