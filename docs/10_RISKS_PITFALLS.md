# 10 — Risiko, Jebakan, dan Mitigasi

| # | Risiko / jebakan | Dampak ke nilai | Mitigasi (sudah di kit) | Cara mendeteksi |
|---|---|---|---|---|
| R1 | Repo `runwayml/stable-diffusion-v1-5` & `runwayml/stable-diffusion-inpainting` **sudah dihapus** (Agustus 2024) → 404 | App/notebook gagal total | Semua kode memakai `stable-diffusion-v1-5/*` (nama di rubrik); loader template Streamlit diganti + komentar alasan | C06 |
| R2 | Repo inpainting hanya punya `*.fp16.safetensors` (+ `.bin`) | Tanpa `variant` → unduh `.bin` fp32 ~5 GB, lambat | `variant="fp16"` di semua `from_pretrained` | tes loader |
| R3 | Prompt > 75 token → bagian akhir hilang diam-diam | Elemen kunci (mis. "2D") hilang → gagal V-01 | `count_prompt_tokens` + `assert` di sel 7; `count_clip_tokens.py`; elemen kunci di depan | K1-B4 (peringatan "truncated" di output) |
| R4 | Seed 222 + prompt tidak memunculkan Bumi/gaya 2D | Basic K1 bisa gagal | Eksplorasi 8 kandidat × 4 konfigurasi; resep kandidat baru | V-01/V-02 |
| R5 | Safety checker *false positive* → gambar hitam | Bukti hilang | `warn_if_nsfw`; validator mencari "Potential NSFW content was detected"; ganti prompt/parameter (safety checker tetap aktif) | P16 |
| R6 | Lupa `height/width` di inpainting → output 512×512 (kanvas 768×512 gepeng / zoom out mengecil) | Outpainting tidak natural | `inpaint_engine`/`run_inpainting` selalu mengoper ukuran input (kelipatan 8); fake pipeline di tes meniru perilaku 512×512 | tes ukuran 768×512 & 1024×768 |
| R7 | **Efek bingkai** pada zoom out (contoh TIDAK diterima) | Advanced K2 gagal | prior warna tepi, overlap mask, strength < 1, prompt adegan utuh, negative "frame/border…", pemilihan seed dari eksplorasi | V-13 (wajib dilihat) |
| R8 | Scheduler tertinggal dalam kondisi berubah (state bocor) | Eksperimen berikutnya tidak sebanding | `load_scheduler` membuat dari config asli; sel 20 memulihkan `ORIGINAL_SCHEDULER` | tes dry-run |
| R9 | DDIM dari config yang salah (`clip_sample=True`) → gambar pudar | Perbandingan scheduler tidak adil | config asli SD 1.5 memuat `clip_sample=false`; diffusers mempertahankan key tersembunyi saat `from_config` | tes `clip_sample is False` |
| R10 | OOM di T4 | Run gagal | fp16, progress bar off, hapus pipeline tak terpakai sebelum refiner, resolusi ≤ 1024, batch 4 @512 | error di output |
| R11 | Output notebook tidak tersimpan (setting Colab "Omit code cell output") | Reviewer melihat notebook kosong | runbook §1; validator post P10/P14 | P10–P14 |
| R12 | Urutan eksekusi acak / sel dijalankan ulang | Terlihat tidak rapi, state tidak konsisten | Restart session & run all; validator P11 | P11 |
| R13 | Token ngrok tertulis di notebook | Kebocoran kredensial | Colab Secrets `NGROK_AUTHTOKEN` / getpass; validator C04 | C04 |
| R14 | "Run all" di notebook Streamlit → sel terakhir `ngrok.kill()` langsung menutup tunnel | Tidak bisa merekam | Runbook: pakai **Run before** pada sel terakhir, jalankan sel terakhir setelah merekam | – |
| R15 | `streamlit-drawable-canvas` tidak tampil | Advanced K3 tidak terbukti | Versi 0.8.0 (inline background, tanpa `image_to_url`); Streamlit 1.68 masih melayani component v1; AppTest lulus; cadangan: `streamlit-drawable-canvas-fix`/pin streamlit lama | uji manual saat handoff D |
| R16 | `use_container_width` dihapus di Streamlit versi mendatang | App error | Streamlit dikunci 1.68.0 (masih menerima, hanya warning console) | AppTest |
| R17 | Zoom out berulang di app (512→768→1024→…) | OOM / lambat | `prepare_outpainting` app dibatasi `max_side=1024` | tes cap |
| R18 | Durasi video bertentangan (brief ≤2 mnt vs rubrik 1–5 mnt) | Bisa dianggap tidak sesuai | Target 60–120 dtk; `check_video.py` | check_video |
| R19 | Rekaman macOS `.mov` | Format salah | konversi H.264 via `check_video.py --convert-to` | check_video |
| R20 | Observasi generik/tidak sesuai gambar | Skilled/Advanced K1 turun | ditulis setelah run final dari gambar nyata; panduan 08; validator cek placeholder & panjang | OBS + V-15 |
| R21 | Markdown/gambar referensi template terhapus | Struktur dianggap tidak mengikuti template | `build_notebook.py` melindungi markdown; C02 | C02 |
| R22 | Hasil seed berbeda antar GPU/versi | Parameter eksplorasi tidak berlaku di run final | GPU sama, versi dikunci; validasi visual ulang di Fase 4 | V-xx |
| R23 | Pip di Colab meminta restart | Run all terhenti | runbook: restart lalu run all lagi | – |
| R24 | `transformers` 5.x butuh `torchvision` untuk `CLIPImageProcessor` | Error memuat feature extractor (bila menjalankan lokal) | Colab sudah punya torchvision; mode GPU lokal: install torchvision sesuai torch | error import |
| R25 | Konten sensitif (SARA) di prompt | Ditolak | daftar prompt netral (07); bendera mengikuti contoh rubrik, boleh dinetralkan | review manual |
| R26 | Ukuran zip besar | Gagal unggah | video ≤ 60 MB (`--max-width 1280 --crf 26`), package script memberi peringatan > 100 MB | package_submission |
