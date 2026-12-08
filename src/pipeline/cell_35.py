SEG_SOURCE_IMAGE = inpainted_manual   # wajib: gambar hasil inpainting manual (level Basic)
# Beberapa kueri teks dibandingkan; satu dipilih sebagai target auto-inpainting.
# TODO(agent): target/threshold final dari eksplorasi (docs/DECISIONS.md).
SEG_QUERIES = ["the planet earth", "the astronaut", "the broken satellite"]
SEG_TARGET = "the planet earth"
SEG_THRESHOLD = 0.40
SEG_DILATE = 15   # px, memperlebar mask agar tepi objek ikut tergenerate ulang


def segment_mask(image, text_query, threshold=0.4, dilate=15):
    """Mask otomatis dari CLIPSeg. Return (mask biner L, heatmap probabilitas L)."""
    inputs = seg_processor(text=[text_query], images=[image], padding=True, return_tensors="pt").to(DEVICE)
    with torch.no_grad():
        logits = seg_model(**inputs).logits
    if logits.ndim == 3:   # (batch, 352, 352) -> (352, 352)
        logits = logits[0]
    prob = torch.sigmoid(logits).float().cpu().numpy()
    heat = Image.fromarray((prob * 255).astype(np.uint8)).resize(image.size, Image.BILINEAR)
    mask = heat.point(lambda p: 255 if p >= threshold * 255 else 0)
    if dilate:
        mask = mask.filter(ImageFilter.MaxFilter(dilate if dilate % 2 == 1 else dilate + 1))
    return mask, heat


seg_results = {q: segment_mask(SEG_SOURCE_IMAGE, q, SEG_THRESHOLD, SEG_DILATE) for q in SEG_QUERIES}
show_images([seg_results[q][1] for q in SEG_QUERIES] + [overlay_mask(SEG_SOURCE_IMAGE, seg_results[q][0], (0, 200, 0)) for q in SEG_QUERIES],
            [f'heatmap: "{q}"' for q in SEG_QUERIES] + [f'mask (thr {SEG_THRESHOLD}): "{q}"' for q in SEG_QUERIES],
            cols=len(SEG_QUERIES), size=4, suptitle="CLIPSeg: mask otomatis dari kueri teks")

auto_mask, auto_heat = seg_results[SEG_TARGET]
coverage = np.asarray(auto_mask).mean() / 255 * 100
print(f'Target auto-mask: "{SEG_TARGET}" | luas area mask: {coverage:.1f}% gambar')
show_images([SEG_SOURCE_IMAGE, auto_heat, overlay_mask(SEG_SOURCE_IMAGE, auto_mask, (0, 200, 0))],
            ["Input: hasil inpainting manual", f'Heatmap "{SEG_TARGET}"', "Mask otomatis (terpilih)"], cols=3)
