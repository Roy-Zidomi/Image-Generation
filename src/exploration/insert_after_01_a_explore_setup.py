# [EKSPLORASI] utilitas contact sheet + log parameter
import json
import shutil
import textwrap

EXPLORE_DIR = "exploration"
FULL_DIR = os.path.join(EXPLORE_DIR, "full")   # kandidat resolusi penuh (detail, bingkai, koordinat mask)
os.makedirs(FULL_DIR, exist_ok=True)
EXPLORE_LOG = []
# Run B2 (gladi resik rantai final): PROMPT K1 (run A), inpainting, CLIPSeg, auto-inpaint & refiner (run B) sudah
# diputuskan (docs/DECISIONS.md §1-§2) -> pencariannya dilewati. Fokus: outpainting + zoom out pada gambar final.
EXPLORE_K1_PROMPTS = False
EXPLORE_INPAINT = False
EXPLORE_SEG = False
EXPLORE_REFINER = False


def save_full(name, img):
    """Simpan kandidat resolusi penuh ke exploration/full/ (.jpg untuk kanvas besar agar zip tetap kecil)."""
    path = os.path.join(FULL_DIR, name)
    if name.lower().endswith(".jpg"):
        img.convert("RGB").save(path, quality=92)
    else:
        img.save(path)
    return img


def make_sheet(images, labels, cols=4, cell=320, label_h=48, pad=8):
    rows = math.ceil(len(images) / cols)
    sheet = Image.new("RGB", (pad + cols * (cell + pad), pad + rows * (cell + label_h + pad)), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(size=13)
    except TypeError:  # Pillow lama
        font = ImageFont.load_default()
    for i, (img, lab) in enumerate(zip(images, labels)):
        r, c = divmod(i, cols)
        x, y = pad + c * (cell + pad), pad + r * (cell + label_h + pad)
        thumb = img.convert("RGB").copy()
        thumb.thumbnail((cell, cell))
        sheet.paste(thumb, (x, y + label_h))
        draw.multiline_text((x, y), "\n".join(textwrap.wrap(lab, width=max(20, cell // 7))[:3]), fill="black", font=font)
    return sheet


def save_sheet(name, images, labels, cols=4, cell=320):
    sheet = make_sheet(images, labels, cols, cell)
    path = os.path.join(EXPLORE_DIR, name)
    sheet.save(path)
    print("saved:", path)
    show_images([sheet], [name], cols=1, size=14)
    return path


def coord_grid(img, step=64):
    """Gambar + grid koordinat (untuk memilih box mask manual secara presisi)."""
    g = img.convert("RGB").copy()
    d = ImageDraw.Draw(g)
    for x in range(0, g.size[0], step):
        d.line([(x, 0), (x, g.size[1])], fill=(255, 255, 0), width=1)
        d.text((x + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(0, g.size[1], step):
        d.line([(0, y), (g.size[0], y)], fill=(0, 255, 255), width=1)
        d.text((2, y + 2), str(y), fill=(0, 255, 255))
    return g


def log(stage, **params):
    EXPLORE_LOG.append({"stage": stage, **params})
