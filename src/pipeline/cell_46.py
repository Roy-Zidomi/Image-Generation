# Zoom Out = outpainting ke SEMUA arah sekaligus, diterapkan pada hasil outpainting satu sisi.
ZOOM_SOURCE = outpainted
ZOOM_EXPAND = 128      # px per sisi
ZOOM_OVERLAP = 24
ZOOM_FILL = "edge"
ZOOM_MAX_SIDE = 1024   # batas resolusi aman untuk SD 1.5 di GPU T4


def prepare_zoom_out(image, expand_pixels=128, overlap=24, fill="edge", max_side=1024):
    """Perluas kanvas ke kiri, kanan, atas, dan bawah. Jika hasil > max_side, gambar asli diperkecil dulu
    (efek 'zoom out' sesungguhnya) agar tetap dalam resolusi yang stabil untuk SD 1.5."""
    image = image.convert("RGB")
    e = int(expand_pixels) - int(expand_pixels) % 8
    w, h = image.size
    if max(w, h) + 2 * e > max_side:
        s = (max_side - 2 * e) / max(w, h)
        image = image.resize((int(w * s) // 8 * 8, int(h * s) // 8 * 8), Image.LANCZOS)
    return expand_canvas(image, left=e, top=e, right=e, bottom=e, overlap=overlap, fill=fill)


zoom_canvas, zoom_mask = prepare_zoom_out(ZOOM_SOURCE, ZOOM_EXPAND, ZOOM_OVERLAP, ZOOM_FILL, ZOOM_MAX_SIDE)
print(f"Input {ZOOM_SOURCE.size} -> kanvas zoom out {zoom_canvas.size} (+{ZOOM_EXPAND}px di setiap sisi)")
show_images([zoom_canvas, zoom_mask, overlay_mask(zoom_canvas, zoom_mask, (255, 160, 0))],
            ["Kanvas zoom out (prior warna)", "Mask (putih = generate)", "Overlay"], cols=3, size=4.8)
