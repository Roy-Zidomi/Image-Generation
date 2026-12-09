SEG_SOURCE_IMAGE = inpainted_manual   # wajib: gambar hasil inpainting manual (level Basic)
# CLIPSeg dilatih pada foto. Pada ilustrasi 2D, kueri pendek seperti "the planet earth" memberi skor sigmoid < 0.03
# di SEMUA piksel (eksplorasi run A: mask 0% di threshold 0.3/0.4/0.5), sedangkan kueri yang mendeskripsikan
# tampilan objek ("a blue planet") memberi skor puncak > 0.9. Karena itu: (1) kueri deskriptif, (2) heatmap
# dinormalisasi relatif (min-max) sebelum di-threshold agar mask tidak pernah kosong; skor puncak tetap dicetak
# sebagai indikator keyakinan model.
# Eksplorasi (GPU T4): "a blue planet" skor puncak 0.94 -> mask rapi tepat di Bumi (7.0-7.6% gambar pada threshold
# relatif 0.4-0.6); "the planet earth" puncak 0.00 dan "a broken satellite" justru menandai astronaut (docs/DECISIONS.md §2).
SEG_QUERIES = ["a blue planet", "an astronaut in a white spacesuit", "a broken satellite"]
SEG_TARGET = "a blue planet"   # Bumi di kanan atas
SEG_THRESHOLD = 0.50   # relatif terhadap rentang heatmap (0 = minimum, 1 = puncak)
SEG_DILATE = 15        # px, memperlebar mask agar tepi objek ikut tergenerate ulang


def segment_mask(image, text_query, threshold=0.5, dilate=15, relative=True):
    """Mask otomatis dari CLIPSeg. Return (mask biner L, heatmap L, skor puncak sigmoid 0-1)."""
    inputs = seg_processor(text=[text_query], images=[image], padding=True, return_tensors="pt").to(DEVICE)
    with torch.no_grad():
        logits = seg_model(**inputs).logits
    if logits.ndim == 3:   # (batch, 352, 352) -> (352, 352)
        logits = logits[0]
    prob = torch.sigmoid(logits).float().cpu().numpy()
    peak = float(prob.max())
    if relative:   # skala relatif per gambar (lihat catatan di atas)
        prob = (prob - prob.min()) / max(float(prob.max() - prob.min()), 1e-6)
    heat = Image.fromarray((prob * 255).astype(np.uint8)).resize(image.size, Image.BILINEAR)
    mask = heat.point(lambda p: 255 if p >= threshold * 255 else 0)
    if dilate:
        mask = mask.filter(ImageFilter.MaxFilter(dilate if dilate % 2 == 1 else dilate + 1))
    return mask, heat, peak


seg_results = {q: segment_mask(SEG_SOURCE_IMAGE, q, SEG_THRESHOLD, SEG_DILATE) for q in SEG_QUERIES}
for q, (m, _, peak) in seg_results.items():
    print(f'"{q}": skor puncak CLIPSeg {peak:.3f} | luas mask {np.asarray(m).mean() / 2.55:.1f}% gambar')
show_images([seg_results[q][1] for q in SEG_QUERIES] + [overlay_mask(SEG_SOURCE_IMAGE, seg_results[q][0], (0, 200, 0)) for q in SEG_QUERIES],
            [f'heatmap: "{q}"' for q in SEG_QUERIES] + [f'mask (thr relatif {SEG_THRESHOLD}): "{q}"' for q in SEG_QUERIES],
            cols=len(SEG_QUERIES), size=4, suptitle="CLIPSeg: mask otomatis dari kueri teks")

auto_mask, auto_heat, auto_peak = seg_results[SEG_TARGET]
coverage = np.asarray(auto_mask).mean() / 255 * 100
print(f'Target auto-mask: "{SEG_TARGET}" | skor puncak {auto_peak:.3f} | luas area mask: {coverage:.1f}% gambar')
if not 0.5 <= coverage <= 40:
    print("PERINGATAN: mask otomatis terlalu kecil/terlalu luas — periksa kueri & threshold.")
show_images([SEG_SOURCE_IMAGE, auto_heat, overlay_mask(SEG_SOURCE_IMAGE, auto_mask, (0, 200, 0))],
            ["Input: hasil inpainting manual", f'Heatmap "{SEG_TARGET}"', "Mask otomatis (terpilih)"], cols=3)
