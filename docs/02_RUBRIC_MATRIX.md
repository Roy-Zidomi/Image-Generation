# 02 — Rubric Matrix (Rubrik → Implementasi → Bukti → Verifikasi)

> Target: **Advanced (4 pts) di ketiga kriteria = Bintang 5**. Setiap baris di bawah harus berstatus ✅ sebelum packaging.
> Kolom **Auto** = ID cek di `scripts/validate_notebook.py` (stage `pre`/`post`). Kolom **Visual** = cek mata (lihat bagian V-xx di bawah) — skrip tidak bisa menilai isi gambar.
> Sumber rubrik: `reference/kriteria.md`. Nomor sel = indeks sel di template (lihat `reference/template_cell_map.md`).

## Kriteria 1 — Text-to-Image (notebook Pipeline)

| ID | Level | Syarat rubrik (ringkas) | Implementasi | Auto | Visual | Status |
|---|---|---|---|---|---|---|
| K1-B1 | Basic | `generate_simple_image(prompt, negative_prompt, seed)` memakai `StableDiffusionPipeline` + model `stable-diffusion-v1-5/stable-diffusion-v1-5` | sel 4 (`pipe`), sel 7 | K1-B1 | – | ☐ |
| K1-B2 | Basic | `generate_advanced_image(prompt, negative_prompt, seed, guidance_scale, num_inference_steps)`, pipeline & model sama | sel 10 | K1-B2 | – | ☐ |
| K1-B3 | Basic | Kedua fungsi **dipanggil**, prompt **sama**, seed **222**, negative prompt **persis** rubrik; gambar memuat 4 elemen kunci; simple = **ilustrasi 2D** | sel 7, 10 | K1-B3 | V-01, V-02 | ☐ |
| K1-B4 | Basic | Prompt ≤ 75 token (tidak terpotong) | sel 7 (`count_prompt_tokens` + assert) | K1-B4 (post) | – | ☐ |
| K1-S1 | Skilled | Eksperimen beberapa nilai CFG (rendah & tinggi), gambar berlabel | sel 12 | K1-S1 | V-03 | ☐ |
| K1-S2 | Skilled | Eksperimen steps: rendah **5–15** vs tinggi **30–50**, gambar berlabel | sel 15 | K1-S2 | V-04 | ☐ |
| K1-S3 | Skilled | Observasi tertulis di sel yang disediakan (CFG rendah/tinggi; steps rendah/tinggi), spesifik & sesuai gambar | sel 13, 16 | OBS/K1-S3 (post) | V-15 | ☐ |
| K1-S4 | Skilled | Prompt konsisten di setiap eksperimen | sel 12, 15, 18, 20 memakai `PROMPT` | (dry-run test) | – | ☐ |
| K1-A1 | Advanced | Batch inference **4 gambar sekaligus** (satu pemanggilan) → grid **2×2** | sel 18 (`num_images_per_prompt=4`) | K1-A1 | V-05 | ☐ |
| K1-A2 | Advanced | `load_scheduler(pipe, scheduler_name)` ganti sampler **tanpa reload model**: Euler A, DPM++, DDIM | sel 20 | K1-A2 | – | ☐ |
| K1-A3 | Advanced | Perbandingan gambar 3 scheduler + observasi per scheduler | sel 20, 21 | K1-A3 (post) | V-06, V-15 | ☐ |

## Kriteria 2 — Image-to-Image (notebook Pipeline)

| ID | Level | Syarat rubrik (ringkas) | Implementasi | Auto | Visual | Status |
|---|---|---|---|---|---|---|
| K2-B1 | Basic | Masking **manual hardcode** dengan **trial & error** | sel 28 (`MASK_TRIALS`, overlay tiap percobaan + alasan) | (post: gambar ada) | V-07 | ☐ |
| K2-B2 | Basic | `inpaint_engine(image, mask, prompt, …)` memakai `stable-diffusion-v1-5/stable-diffusion-inpainting` | sel 26, 30 | K2-B2 | – | ☐ |
| K2-B3 | Basic | `image` = hasil `generate_simple_image()`/`generate_advanced_image()` (variabel sesi yang sama, bukan gambar baru) | sel 28 (`BASE_IMAGE = advanced_image`) | (dry-run test) | – | ☐ |
| K2-B4 | Basic | Hasil inpainting menambahkan **(broken) satellite**, berhubungan dengan gambar dasar, **seed 9** | sel 30 | K2-B4 | V-08 | ☐ |
| K2-S1 | Skilled | Mask otomatis dari **model segmentation** | sel 33, 35 (CLIPSeg) | K2-S1 | V-09 | ☐ |
| K2-S2 | Skilled | Inpainting dengan auto-mask **pada hasil inpainting manual** | sel 37 (`SEG_SOURCE_IMAGE = inpainted_manual`) | (post: gambar ada) | V-10 | ☐ |
| K2-S3 | Skilled | `prepare_outpainting()` bisa memperluas ke **satu arah** (kiri/kanan/atas/bawah) | sel 41 (demo 4 arah) | K2-S3 | V-11 | ☐ |
| K2-S4 | Skilled | Outpainting **satu sisi** dari hasil inpainting; natural; mendekati contoh (bendera di sisi kanan) | sel 43 | (post: gambar ada) | V-12 | ☐ |
| K2-A1 | Advanced | Logika **Zoom Out** (berbagai arah) diterapkan pada **hasil outpainting satu sisi** | sel 46, 48 (`ZOOM_SOURCE = outpainted`) | K2-A1 | V-13 | ☐ |
| K2-A2 | Advanced | Area perluasan **nyambung** (permukaan bulan + langit berbintang), **tanpa efek bingkai** | sel 48 | (post: gambar ada) | V-13 | ☐ |
| K2-A3 | Advanced | Refiner 2 tahap: Stage 1 `StableDiffusionPipeline`, Stage 2 `StableDiffusionImg2ImgPipeline` model `stable-diffusion-v1-5/stable-diffusion-v1-5`, **strength kecil** | sel 50 | K2-A3 | V-14 | ☐ |
| K2-A4 | Advanced | Tampilkan Stage 1 & 2 berdampingan "Before (Base)" / "After (Refiner)" | sel 50 | (post: gambar ada) | V-14 | ☐ |

## Kriteria 3 — Streamlit (notebook Streamlit + video)

| ID | Level | Syarat rubrik (ringkas) | Implementasi | Auto | Visual | Status |
|---|---|---|---|---|---|---|
| K3-B1 | Basic | Logic generate dilengkapi; memakai interface template | sel 6, 7, 9, 11 (`logic.py`), sel 13 (`app.py`) | K3-B1 | – | ☐ |
| K3-B2 | Basic | Input prompt & negative prompt; slider guidance_scale & num_inference_steps; tombol Generate; gambar tampil setelah selesai | `app.py` (template) | K3-B2 | V-16 | ☐ |
| K3-B3 | Basic | Screen record antarmuka → **.mp4** (durasi target **60–120 dtk**) | `submission/video_demo_aplikasi_BFGAI.mp4` | `check_video.py` | V-16 | ☐ |
| K3-S1 | Skilled | Input `num_images` + hasil batch (4) tampil **grid 2×2** | `generate_image` (sel 9) + slider Batch Size | K3-S1 | V-16 | ☐ |
| K3-S2 | Skilled | Selectbox scheduler Euler A / DPM++ / DDIM terhubung ke logic | `set_scheduler` (sel 9) | K3-S2 | V-16 | ☐ |
| K3-S3 | Skilled | Tombol **"Clear Memory"** → `gc.collect()` + `torch.cuda.empty_cache()` | `flush_memory` (sel 9) + label tombol (sel 13) | K3-S3 | V-16 | ☐ |
| K3-A1 | Advanced | Tab baru untuk **Inpainting & Outpainting (zoom out)** pada gambar hasil generate | tab "🛠️ EDIT" + `run_inpainting`/`prepare_outpainting` (sel 11) | K3-A1 | V-16 | ☐ |
| K3-A2 | Advanced | **streamlit-drawable-canvas**: coret mask di browser → dikirim ke inpainting | `st_canvas` di `app.py`, pip `streamlit_drawable_canvas==0.8.0` | K3-A2 | V-16 | ☐ |

## Ketentuan umum (gagal di sini = risiko ditolak walau kode benar)

| ID | Syarat | Verifikasi | Status |
|---|---|---|---|
| G1 | Kedua .ipynb **sudah dijalankan**, output tersimpan, **tanpa error**, urut (Restart & Run all) | `validate_notebook.py --stage post` (P10–P13 / S10–S13) | ☐ |
| G2 | `requirements.txt` sesuai versi yang benar-benar dipakai | `make_requirements.py` dari blok `=== LIBRARY VERSIONS ===` | ☐ |
| G3 | Tidak ada token/secret (ngrok/HF) di notebook | C04 | ☐ |
| G4 | Struktur & teks markdown template utuh (heading, instruksi, gambar referensi) | C02 | ☐ |
| G5 | Nama file & struktur zip persis brief | `package_submission.py` | ☐ |
| G6 | Prompt bebas SARA/konten negatif | review manual `docs/07_PROMPTS.md` | ☐ |
| G7 | Repo `runwayml/*` tidak dipakai (sudah 404) | C06 | ☐ |

---

## Cek visual (V-xx) — wajib dilihat langsung (Claude Code: buka PNG hasil `extract_outputs.py` dengan Read)

| ID | Gambar | LULUS jika… | GAGAL jika… |
|---|---|---|---|
| V-01 | simple image (sel 7) | astronaut **berbaju putih** + **permukaan bulan** + **Bumi di langit** + gaya **ilustrasi 2D/digital art** (warna rata/outline, bukan foto) | salah satu elemen hilang, tampak seperti foto, objek acak/pemandangan lain |
| V-02 | advanced image (sel 10) | 4 elemen ada (astronaut putih, bulan, Bumi di langit); jelas berasal dari prompt yang sama | Bumi/astronaut hilang; gambar tidak terkait |
| V-03 | CFG (sel 12) | ≥2 nilai, rendah (≤3) & tinggi (≥12) berlabel "CFG Scale: X"; perbedaan terlihat | label tidak ada; hanya 1 nilai |
| V-04 | Steps (sel 15) | ada step 5–15 dan 30–50, berlabel "Inference Step: N"; step rendah terlihat noise/buram | tidak ada nilai di rentang |
| V-05 | Batch (sel 18) | 4 gambar, grid 2×2, judul Image 1–4 | 1×4 / kurang dari 4 |
| V-06 | Scheduler (sel 20) | 3 scheduler berlabel (Euler A, DPM++, DDIM) | label hilang / hanya 1–2 |
| V-07 | Manual mask (sel 28) | ≥2 overlay percobaan + mask final; koordinat tercetak; alasan tiap percobaan **sesuai yang terlihat** | hanya 1 mask tanpa jejak trial & error |
| V-08 | Inpainting (sel 30) | **satelit (rusak) jelas terlihat** di permukaan bulan; gaya menyatu; astronaut & Bumi utuh | tidak ada satelit; objek lain; area rusak/blur |
| V-09 | Seg mask (sel 35) | heatmap/mask menutupi objek target (mis. Bumi) dengan wajar | mask kosong / menutupi hampir seluruh gambar |
| V-10 | Auto inpainting (sel 37) | perubahan terlihat di area mask; adegan tetap koheren | tidak berubah / merusak elemen kunci |
| V-11 | Kanvas outpainting (sel 41) | 4 arah ditunjukkan; kanvas & mask satu sisi benar | – |
| V-12 | Outpainting 1 sisi (sel 43) | sisi baru menyambung natural (horizon, langit, tanah), konten relevan (mis. bendera), tidak gepeng | ada garis sambungan tajam, konten tak terkait, gambar gepeng |
| V-13 | Zoom out (sel 48) | perluasan **ke semua arah**; tanah bulan & langit berbintang menyambung; **tidak ada bingkai/border/efek foto-dalam-foto** (bandingkan `reference/rubric_images/rubric_k2_zoom_out_NOT_ACCEPTED_frame.png`) | gambar asal tampak berbingkai/terpisah, area luar tidak terkait |
| V-14 | Refiner (sel 50) | "Before (Base)" & "After (Refiner)" berdampingan; komposisi sama; After lebih halus/detail | komposisi berubah total (strength terlalu besar); tanpa label |
| V-15 | Observasi (sel 13, 16, 21) | tiap poin menyebut ciri **yang benar-benar terlihat** (nilai, objek, warna, noise, waktu) | generik/copy-paste; bertentangan dengan gambar |
| V-16 | Video | lihat checklist adegan di `docs/09_VIDEO_SCRIPT.md` (semua komponen K3 terlihat bekerja) | ada komponen K3 yang tidak diperlihatkan |
