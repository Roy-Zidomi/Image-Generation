# Peta Sel Template → File Sumber

Indeks = posisi sel (0-based) di template asli (`templates/`). Cek ulang dengan `python scripts/nb_inspect.py <template>`.
Sel markdown **tidak boleh diubah**, kecuali 3 sel observasi (diisi pasca-run lewat `scripts/fill_markdown.py`).

## Template Pipeline (51 sel, nbformat 4.0, metadata Colab T4)

| Sel | Tipe | Heading / isi template | Diisi oleh | Rubrik |
|---|---|---|---|---|
| 0 | md | # Preparing Dependancies | – | |
| 1 | code | (kosong) | `src/pipeline/cell_01.py` | setup |
| 2 | md | # Kriteria 1: … Text-to-Image | – | |
| 3 | md | ## Load Base Pipeline Model | – | |
| 4 | code | (kosong) | `cell_04.py` | K1-B1 |
| 5 | md | ## Generate Image (generate_simple_image) + instruksi (seed 222, 4 elemen) + ### Referensi output | – | |
| 6 | md | gambar referensi simple (base64) | – | |
| 7 | code | (kosong) | `cell_07.py` | K1-B1, K1-B3, K1-B4 |
| 8 | md | ## Generate Image with Hyperparameter Configuration (generate_advanced_image) | – | |
| 9 | md | gambar referensi advanced (base64) | – | |
| 10 | code | (kosong) | `cell_10.py` | K1-B2, K1-B3 |
| 11 | md | ## Guidance Scale Comparison | – | |
| 12 | code | (kosong) | `cell_12.py` | K1-S1 |
| 13 | md | ### Guidance Scale Explanation (placeholder rendah/tinggi) | **`src/observations/obs_cfg.md` (pasca-run)** | K1-S3 |
| 14 | md | ## Inference Steps Comparison | – | |
| 15 | code | (kosong) | `cell_15.py` | K1-S2 |
| 16 | md | ### Inference Step Explanation (placeholder) | **`obs_steps.md` (pasca-run)** | K1-S3 |
| 17 | md | ## Batch Inference from One Prompt | – | |
| 18 | code | (kosong) | `cell_18.py` | K1-A1 |
| 19 | md | ## Load Scheduler | – | |
| 20 | code | (kosong) | `cell_20.py` | K1-A2, K1-A3 |
| 21 | md | ### Scheduler Comparation (placeholder Euler A / DPM++ / DDIM) | **`obs_scheduler.md` (pasca-run)** | K1-A3 |
| 22 | md | # Kriteria 2: Menyempurnakan Gambar Melalui Image-to-Image | – | |
| 23 | md | ## Inpainting + instruksi (pakai gambar K1, broken satellite, seed 9) | – | |
| 24 | md | gambar referensi inpainting (base64) | – | |
| 25 | md | ### Load Model Inpainting | – | |
| 26 | code | (kosong) | `cell_26.py` | K2-B2 |
| 27 | md | ### Manual Masking | – | |
| 28 | code | (kosong) | `cell_28.py` | K2-B1, K2-B3 |
| 29 | md | ### Generate | – | |
| 30 | code | (kosong) | `cell_30.py` | K2-B2, K2-B4 |
| 31 | md | ## Inpainting Menggunakan Automasking + instruksi | – | |
| 32 | md | ### load Model Segmentation Untuk Masking | – | |
| 33 | code | (kosong) | `cell_33.py` | K2-S1 |
| 34 | md | ### Masking with Segmentation Model | – | |
| 35 | code | (kosong) | `cell_35.py` | K2-S1 |
| 36 | md | ### Generate | – | |
| 37 | code | (kosong) | `cell_37.py` | K2-S2 |
| 38 | md | ## Outpainting + instruksi (input hasil inpainting) + ### Referensi Expected Output | – | |
| 39 | md | gambar referensi outpainting (base64) | – | |
| 40 | md | ### Prepare the Canvas | – | |
| 41 | code | (kosong) | `cell_41.py` | K2-S3 |
| 42 | md | ### Generate | – | |
| 43 | code | (kosong) | `cell_43.py` | K2-S4 |
| 44 | md | ## Outpainting Zoom Out + contoh (base64) | – | |
| 45 | md | ### Prepare Canvas for Zoom Out | – | |
| 46 | code | (kosong) | `cell_46.py` | K2-A1 |
| 47 | md | ### Generate | – | |
| 48 | code | (kosong) | `cell_48.py` | K2-A1, K2-A2 |
| 49 | md | ## Base + Refiner Image Generation | – | |
| 50 | code | (kosong) | `cell_50.py` | K2-A3, K2-A4 |

Notebook eksplorasi menambah sel dari `src/exploration/` (sebelum sel 0, setelah sel 1, 10, 30, 37, 43, 48, 50).

## Template Streamlit (22 sel)

| Sel | Tipe | Isi template | Diisi oleh | Catatan |
|---|---|---|---|---|
| 0 | md | **Penting** (cukup kerjakan logic.py; perubahan struktur dipersilakan) | – | |
| 1 | md | # Prepare Dependencies | – | |
| 2 | code | `!pip install …` (canvas==0.8.0) | `src/streamlit/cell_02.py` | versi dikunci |
| 3 | code | `from pyngrok import ngrok; import subprocess` | `cell_03.py` | + blok versi |
| 4 | md | # Streamlit | – | |
| 5 | md | ## logic.py (Basic) | – | |
| 6 | code | `%%writefile logic.py` loader "JANGAN DIUBAH" + stub | `cell_06.py` | **model ID diganti** (runwayml 404) + variant fp16 |
| 7 | code | `%%writefile -a` generate_image Basic (2 blank) | `cell_07.py` | K3-B1 |
| 8 | md | ## logic.py (Skilled) | – | |
| 9 | code | `%%writefile -a` flush_memory / set_scheduler / generate_image (8 blank) | `cell_09.py` | K3-S1/S2/S3 |
| 10 | md | ## logic.py (Advanced) | – | |
| 11 | code | `%%writefile -a` run_inpainting / prepare_outpainting (9 blank) | `cell_11.py` | K3-A1 |
| 12 | md | ## app.py (tidak perlu diubah) | – | |
| 13 | code | `%%writefile app.py` (UI lengkap: 2 tab, canvas, batch grid, scheduler, Flush RAM) | `cell_13.py` | 3 perubahan kecil (lihat TECH_SPEC §4) |
| 14 | md | # Menggunakan Ngrok Untuk Deployment | – | |
| 15 | md | ## Konfigurasi Autentikasi Ngrok … | – | |
| 16 | code | `auth_token = "YOUR_AUTHENTICATION_KEY"` + Popen | `cell_16.py` | token via Colab Secrets |
| 17 | md | ## Membuat Public URL | – | |
| 18 | code | `ngrok.connect(8501).public_url` | `cell_18.py` | sama |
| 19 | md | info limit ngrok | – | |
| 20 | md | ## Menutup Semua Tunnel Ngrok yang Aktif | – | |
| 21 | code | `ngrok.kill()` | `cell_21.py` | sama — jalankan **setelah** rekam video |
