# 05 — Experiment Plan (notebook eksplorasi & cara memilih parameter)

## 1. Kenapa ada notebook eksplorasi

- Seed dikunci rubrik (**222** untuk K1, **9** untuk inpainting) → satu-satunya tuas adalah prompt, mask, dan hyperparameter. Kualitas hanya bisa dinilai dari gambar nyata di GPU.
- Notebook eksplorasi = notebook final **+ sel tambahan** yang membuat *contact sheet*. Sekali jalan, ia juga berfungsi sebagai **integration test** semua kode di GPU sebelum run final.
- Notebook eksplorasi **tidak dikumpulkan**.

## 2. Isi output `exploration_outputs.zip`

| File | Isi | Dipakai untuk |
|---|---|---|
| `k1_prompt_P0..P7.png` | per kandidat prompt: SIMPLE (default) + 3 ADVANCED (cfg 7.5/30, 9/40, 11/50), label jumlah token | pilih `PROMPT`, `ADV_GUIDANCE_SCALE`, `ADV_NUM_INFERENCE_STEPS` |
| `k2_base_image_grid.png` | `BASE_IMAGE` + grid koordinat 64 px | menentukan box mask manual |
| `k2_inpaint_search.png` | 3 mask × 3 prompt inpainting (seed 9) | pilih mask final + prompt + bahan `MASK_TRIALS` |
| `k2_seg_search.png` | 5 kueri CLIPSeg × threshold 0.3/0.4/0.5 (+ % area) | pilih `SEG_TARGET`, `SEG_THRESHOLD` |
| `k2_auto_inpaint_search.png` | 2 kandidat auto-inpainting (Bumi / langit) | pilih target & `AUTO_INPAINT_PROMPT` |
| `k2_outpaint_search.png` | outpainting kanan: 4 seed × strength 1.0/0.92 | pilih `OUTPAINT_SEED`, `OUTPAINT_STRENGTH` |
| `k2_zoom_search.png` | zoom out: fill edge/blur × strength 1.0/0.92 × 3 seed | pilih `ZOOM_FILL`, `ZOOM_STRENGTH`, `ZOOM_SEED` |
| `k2_refiner_search.png` | 2 prompt × strength 0.2/0.3/0.4 (+ skor ketajaman) | pilih `REFINER_PROMPT`, `REFINER_STRENGTH` |
| `outputs/*.png` | semua output sel final dengan nilai default | pembanding |
| `exploration_log.json` | parameter tiap eksperimen | jejak keputusan |

## 3. Aturan memilih (urut prioritas)

### K1 — prompt (seed 222)
1. **Simple** wajib: astronaut **baju putih**, **permukaan bulan**, **Bumi terlihat di langit**, gaya **2D/ilustrasi** (outline/warna rata; bukan foto). Semua wajib — satu hilang = gugur.
2. **Advanced** (prompt sama): 3 elemen pertama wajib ada; gaya boleh lebih detail.
3. Tie-breaker: kemiripan komposisi dengan `reference/images/ref_k1_*.png` (astronaut kiri-tengah, Bumi kanan atas), kebersihan anatomi, tidak ada teks/artefak.
4. Jika tidak ada kandidat lulus: buat 4–6 kandidat baru (resep di `07_PROMPTS.md` §4) — ganti eksplorasi K1 saja.

### K2 — inpainting (seed 9)
- Pilih kombinasi mask+prompt yang menghasilkan **satelit rusak yang jelas** (panel surya/antena/puing) di permukaan bulan, gaya menyatu, astronaut & Bumi utuh.
- `MASK_TRIALS` = 3 percobaan nyata (mis. terlalu kecil / menimpa astronaut / final) dengan catatan **yang benar-benar terlihat** di sheet.

### K2 — auto-mask
- Mask harus menutupi objek target dengan rapi (area wajar, mis. Bumi 3–15% gambar). Hindari threshold yang membuat mask menyebar ke seluruh langit.
- Hasil auto-inpaint harus terlihat berubah **dan** tidak menghilangkan elemen yang dibutuhkan tahap berikut (Bumi/astronaut/satelit). Jika merusak → pakai `inpainted_manual` sebagai input outpainting.

### K2 — outpainting & zoom out
- Outpainting: horizon & langit menyambung tanpa garis tegas; konten baru relevan (bendera/tanah bulan); tidak ada objek ganda aneh.
- Zoom out (paling kritis): bandingkan dengan `rubric_k2_zoom_out_ACCEPTED.png` vs `…_NOT_ACCEPTED_frame.png`. **Gugur** bila gambar asal tampak seperti foto/kanvas berbingkai, ada border/garis persegi, atau area luar berbeda dunia. Pilih yang tanah & langit mengalir mulus ke tepi.
- Jika semua kandidat zoom berbingkai: naikkan overlap (32–48), coba fill `blur`, strength 0.9, perkuat prompt "seamless, continuous landscape", atau seed lain — tambah sel eksplorasi lalu ulangi.

### Refiner
- Komposisi Before/After **harus sama**; After lebih tajam/halus. Strength terkecil yang perbedaannya masih terlihat jelas (biasanya 0.3). Skor ketajaman hanya pendukung, keputusan tetap visual.

## 4. Pencatatan

Setiap keputusan → `docs/DECISIONS.md` (nilai, file sheet sumber, alasan visual 1 kalimat). Jangan menulis klaim tentang gambar yang belum dilihat.

## 5. Anggaran run Colab (hemat waktu peserta)

| Run | Isi | Estimasi |
|---|---|---|
| A | eksplorasi penuh | 20–30 mnt |
| B (opsional) | eksplorasi ulang bila `PROMPT` berubah / zoom gagal | 15–25 mnt |
| C | Pipeline final, Restart & Run all | 15–25 mnt |
| D | Streamlit + rekam video | 20–30 mnt |

Gunakan **jenis GPU yang sama** untuk A/B/C (seed menghasilkan gambar berbeda di GPU berbeda).
