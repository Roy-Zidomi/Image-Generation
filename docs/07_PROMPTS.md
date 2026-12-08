# 07 — Prompt Library (semua ≤ 75 token CLIP, dihitung dengan `scripts/count_clip_tokens.py`)

Aturan umum: elemen kunci di **depan**; ringkas; tanpa unsur SARA/negatif; **satu `PROMPT` yang sama** dipakai di semua eksperimen K1 (simple, advanced, CFG, steps, batch, scheduler).

## 1. Negative prompt wajib (K1) — JANGAN diubah satu karakter pun

```
photorealistic, realistic, photograph, 3d render, messy, blurry, low quality, bad art, ugly, sketch, grainy, unfinished, chromatic aberration
```
(33 token)

## 2. Kandidat `PROMPT` K1 (seed 222) — dipakai di `src/exploration/insert_after_10_a_prompt_search.py`

| ID | Prompt | Token |
|---|---|---|
| P0 (default) | 2D digital art illustration of an astronaut in a white spacesuit standing on the moon surface, planet Earth in the starry black sky, flat vector style, clean lines | 33 |
| P1 | flat 2D cartoon illustration, astronaut in a white space suit on the moon, the Earth visible in the starry sky, digital art, simple shapes | 29 |
| P2 | digital art of an astronaut wearing a white spacesuit on the lunar surface, planet Earth rising in the black starry sky, 2D illustration, vector art | 30 |
| P3 | a cute astronaut in a white suit standing on the moon, big planet Earth in the sky, stars, 2D flat digital illustration, minimalist | 28 |
| P4 | astronaut in a white spacesuit on the moon surface with craters, planet Earth in the night sky, 2D digital art, cartoon illustration, vibrant colors | 31 |
| P5 | vector illustration of an astronaut in a white spacesuit on the moon surface, the blue planet Earth in a black sky full of stars, 2D digital art | 31 |
| P6 | 2D digital painting of an astronaut in a white spacesuit on the dusty lunar surface, Earth glowing in the starry sky, illustration | 26 |
| P7 | children's book illustration of an astronaut in a white spacesuit on the moon, planet Earth in the starry sky, 2D digital art, flat colors | 30 |

## 3. Prompt tahap lain

| Tahap | Konstanta | Prompt | Token |
|---|---|---|---|
| Inpainting (seed 9) | `INPAINT_PROMPT` (I0, default) | a broken satellite with cracked solar panels lying on the moon surface, debris, digital art | 17 |
| | I1 | a damaged old satellite with bent solar panels crashed on the lunar ground, scattered debris | 16 |
| | I2 | broken satellite, solar panels, wreckage on the moon surface | 12 |
| | `INPAINT_NEGATIVE_PROMPT` | blurry, low quality, distorted, deformed, text, watermark, frame, border | – |
| Auto-inpaint | `AUTO_INPAINT_PROMPT` (target "the planet earth") | a detailed planet earth with blue oceans, swirling white clouds and a glowing atmosphere | 16 |
| | alternatif (target "the starry sky") | a black starry sky with a colorful purple nebula and the milky way | 13 |
| Outpainting kanan | `OUTPAINT_PROMPT` | an american flag planted on the moon surface next to a broken satellite, planet earth in the starry black sky, digital art | 24 |
| | `OUTPAINT_NEGATIVE_PROMPT` | frame, border, split screen, panel, text, watermark, blurry, low quality, distorted | 21 |
| Zoom out | `ZOOM_PROMPT` | wide angle view of the vast moon surface with craters, astronaut, broken satellite and american flag, planet earth in the black starry sky, digital art | 30 |
| | `ZOOM_NEGATIVE_PROMPT` | frame, border, picture frame, photo frame, canvas, vignette, window, panel, split screen, collage, text, watermark, blurry, low quality | 33 |
| Refiner | `REFINER_PROMPT` | a cyberpunk man in a leather jacket standing in a neon-lit city street at night, rain, reflections, highly detailed digital art | 26 |
| | alternatif | `PROMPT` K1 (astronaut) | – |

Catatan: bendera Amerika mengikuti contoh output rubrik (konteks pendaratan Apollo, bukan unsur SARA). Jika peserta ingin netral, ganti "american flag" → "a flag" dan catat di DECISIONS.

## 4. Resep membuat kandidat baru (bila tidak ada yang lulus V-01/V-02)

Struktur: `[gaya 2D] + [subjek: astronaut in a white spacesuit] + [aksi/posisi] + [latar: on the moon surface/lunar surface] + [planet Earth in the (starry/black) sky] + [penguat gaya: flat vector / cartoon / digital art / clean lines / flat colors]`.

Kiat bila elemen hilang:
- Bumi tidak muncul → taruh "planet Earth" lebih awal, tambah "big", "blue", "in the top right of the sky".
- Terlalu realistis → awali dengan "flat 2D vector illustration", tambah "cartoon", "clean outlines", "flat colors" (negative prompt sudah menolak photorealistic).
- Baju tidak putih → "white spacesuit" dekat kata "astronaut".
- Permukaan tidak seperti bulan → "grey/dusty lunar surface with craters".
Selalu cek token: `python scripts/count_clip_tokens.py "<prompt baru>"`.

## 5. Prompt untuk demo Streamlit (video)

| Adegan | Prompt | Negative |
|---|---|---|
| Generate (1 & batch 4) | `PROMPT` K1 yang terpilih (atau default template: "a cute robot in a futuristic city, 8k, masterpiece") | "blurry, bad anatomy, worst quality" (default template) |
| Inpainting (coret area kanan) | "a broken satellite on the moon surface" | – |
| Zoom out | "wide angle view of an astronaut on the moon surface, planet earth in the starry sky, detailed background, 8k" | – |
