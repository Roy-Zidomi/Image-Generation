# 01 — PRD: Submission "Proyek Image Generation" (BFGAI) — Target Bintang 5

| | |
|---|---|
| Versi | 1.0 (8 Desember 2026) |
| Pemilik | Peserta kelas *Belajar Fundamental Generative AI* (Dicoding) |
| Pelaksana | **Claude Code** (kode, validasi, analisis visual, dokumentasi, packaging) + **Peserta** (menjalankan di GPU Colab, akun ngrok, rekam layar) |
| Sumber kebenaran | `reference/kriteria.md` (rubrik), `reference/submission_brief.md` (ketentuan berkas), 2 template notebook di `templates/` |

## 1. Latar belakang

Submission ini menilai kemampuan membangun solusi Generative AI gambar *end-to-end* dengan **Stable Diffusion 1.5** (diffusers): text-to-image dengan kontrol seed & hyperparameter, inpainting/outpainting (manual & otomatis), zoom out, refiner dua tahap, lalu membungkusnya menjadi aplikasi **Streamlit** ("Generative Image Suite") yang dibuka via **ngrok**.

## 2. Tujuan & metrik keberhasilan

| Tujuan | Metrik / bukti |
|---|---|
| **Bintang 5** (level 4 "Advanced") | Ketiga kriteria mencapai Advanced (4 pts) — semua baris `docs/02_RUBRIC_MATRIX.md` ✅ |
| Notebook bisa diverifikasi tanpa dijalankan ulang | `validate_notebook.py --stage post` = 0 FAIL untuk kedua notebook |
| Hasil visual sesuai referensi | Cek visual V-01…V-15 lulus (dinilai dari gambar output nyata) |
| Bukti aplikasi berjalan | Video .mp4 H.264, **60–120 detik**, semua komponen K3 terlihat bekerja (V-16) |
| Paket benar | `package_submission.py` sukses; zip berisi tepat 4 file dengan nama sesuai brief |

## 3. Ruang lingkup

**Masuk:** isi seluruh sel kode template Pipeline (19 sel) + 3 sel observasi; lengkapi `logic.py` (4 sel) + penyesuaian minimal `app.py` & sel ngrok di template Streamlit; notebook eksplorasi (alat bantu, tidak dikumpulkan); video demo; `requirements.txt`; zip final.

**Tidak masuk:** model selain SD 1.5 untuk generasi (SDXL dsb.), deploy permanen, perubahan besar UI Streamlit, fine-tuning/LoRA.

## 4. Deliverables (nama final — ganti `<Nama>` dengan nama peserta, mis. `Budi-Santoso`)

```
BFGAI_<Nama>.zip
├── Pipeline_submission_BFGAI_<Nama>.ipynb      (sudah dijalankan, output lengkap)
├── Streamlit_submission_BFGAI_<Nama>.ipynb     (sudah dijalankan, output lengkap)
├── video_demo_aplikasi_BFGAI.mp4               (60–120 dtk, H.264)
└── requirements.txt                            (versi dari run sebenarnya)
```

## 5. Peran

| Peran | Tanggung jawab |
|---|---|
| Claude Code | Menyusun kode dari `src/` → notebook (build), validasi statis + dry-run CPU, menyiapkan instruksi handoff, menganalisis contact sheet & output (visual), mencatat keputusan, menulis observasi berbasis gambar nyata, memproses video, membuat requirements & zip, audit rubrik |
| Peserta | Memberi nama & preferensi; menjalankan notebook di **Colab T4** lalu mengunduh hasilnya ke `runs/`; menyimpan token ngrok di Colab Secrets; merekam layar demo; mengunggah zip ke Dicoding |
| Reviewer Dicoding | Menilai notebook (tanpa menjalankan ulang) + video, berdasarkan rubrik |

## 6. Kebutuhan fungsional (ringkas — detail per item di `02_RUBRIC_MATRIX.md`, desain di `03_TECH_SPEC.md`)

- **FR-1 (K1):** `generate_simple_image(prompt, negative_prompt, seed)` & `generate_advanced_image(prompt, negative_prompt, seed, guidance_scale, num_inference_steps)` dengan `StableDiffusionPipeline` + `stable-diffusion-v1-5/stable-diffusion-v1-5`; seed 222; negative prompt persis rubrik; prompt sama & ≤75 token; eksperimen CFG (rendah & tinggi) dan steps (5–15 vs 30–50) + observasi; batch 4 → grid 2×2; `load_scheduler(pipe, scheduler_name)` (Euler A/DPM++/DDIM) + observasi.
- **FR-2 (K2):** mask manual hardcode (trial & error terdokumentasi); `inpaint_engine(image, mask, prompt, …)` dengan `stable-diffusion-v1-5/stable-diffusion-inpainting` pada gambar dari K1, seed 9 → broken satellite; mask otomatis CLIPSeg + inpainting pada hasil manual; `prepare_outpainting()` 4 arah + outpainting satu sisi; zoom out multi-arah tanpa efek bingkai; refiner Base → Img2Img (model sama, strength kecil) + before/after.
- **FR-3 (K3):** `logic.py` lengkap; UI template (prompt, negative prompt, slider CFG & steps, tombol Generate, tampilan hasil, batch 2×2, selectbox scheduler, tombol **Clear Memory**, tab EDIT dengan **streamlit-drawable-canvas** untuk inpainting & zoom out); dijalankan di Colab + ngrok; video demo.

## 7. Kebutuhan non-fungsional

| ID | Kebutuhan |
|---|---|
| NFR-1 Reproducible | Seed via `torch.Generator("cuda").manual_seed()`; versi library dikunci (`diffusers==0.43.0`, `transformers==5.27.0`, `accelerate==1.16.0`, `streamlit==1.68.0`, `pyngrok==9.1.5`, `streamlit_drawable_canvas==0.8.0`); run final = **Restart session & Run all** |
| NFR-2 Jujur & berbasis bukti | Observasi & label trial-and-error ditulis **setelah** melihat output nyata. Dilarang mengarang hasil. Setelah run final, hanya sel markdown yang boleh diubah (via `fill_markdown.py`) |
| NFR-3 Struktur template | Markdown template (heading, instruksi, gambar referensi) tidak diubah; kode hanya mengisi sel kode yang disediakan (pengecualian: 3 sel observasi) — dijaga `build_notebook.py` & cek C02 |
| NFR-4 Keamanan | Token ngrok via Colab Secrets/getpass; tidak ada token di source/output (cek C04) |
| NFR-5 Kinerja | Muat di GPU T4 gratis (fp16, resolusi ≤1024, pipeline yang tak terpakai dihapus); satu run notebook Pipeline final ± 15–25 menit termasuk unduh model |
| NFR-6 Bahasa | Narasi/komentar/observasi dalam **Bahasa Indonesia**; nama fungsi/parameter sesuai rubrik (bahasa Inggris) |
| NFR-7 Konten aman | Prompt bebas SARA/negatif |

## 8. Batasan & asumsi

- Claude Code **tidak memiliki GPU**; eksekusi model dilakukan peserta di Colab (atau GPU lokal bila tersedia — lihat `06_RUNBOOK_HANDOFF.md`). Karena itu alur kerja memakai **handoff** terstruktur.
- Repo `runwayml/*` sudah dihapus dari Hugging Face (Agustus 2024) → dipakai `stable-diffusion-v1-5/*` (nama yang juga disebut rubrik). Loader template Streamlit **harus** diganti.
- Hasil seed yang sama hanya identik pada GPU & versi library yang sama → keputusan parameter dibuat dari run eksplorasi dengan setup yang sama, lalu diverifikasi ulang pada run final.
- Peserta punya akun Google (Colab) dan akun ngrok (authtoken gratis).

## 9. Alur kerja (ringkas — detail tugas di `04_TASKS.md`)

```
Fase 0 Setup & konfirmasi ─► Fase 1 Build + dry-run ─► [HANDOFF A: Colab eksplorasi]
  ─► Fase 2 Pilih parameter (visual) ─► (opsional HANDOFF B: eksplorasi ulang)
  ─► Fase 3 Build final + validasi ─► [HANDOFF C: Colab Run all Pipeline]
  ─► Fase 4 Validasi output + observasi ─► Fase 5 Streamlit build ─► [HANDOFF D: Colab Streamlit + rekam video]
  ─► Fase 6 Video & requirements ─► Fase 7 Audit independen + packaging ─► serah terima
```

## 10. Risiko utama (detail & mitigasi: `10_RISKS_PITFALLS.md`)

Model ID 404 (runwayml) · prompt tidak memunculkan Bumi/2D pada seed 222 · gambar hitam (safety checker) · outpainting gepeng (lupa height/width) · zoom out berbingkai · OOM T4 · canvas tidak tampil · token bocor · video di luar 60–120 dtk · observasi tidak sesuai gambar.

## 11. Definition of Done

1. Semua baris `02_RUBRIC_MATRIX.md` ✅ (auto + visual), dicatat di `docs/DECISIONS.md`.
2. `python -m pytest -q tests` hijau; `validate_notebook.py --stage post` 0 FAIL untuk kedua notebook final.
3. Subagent **rubric-reviewer** menilai Advanced untuk K1, K2, K3 tanpa temuan blocking.
4. `submission/BFGAI_<Nama>.zip` dibuat oleh `package_submission.py` dan diserahkan ke peserta bersama ringkasan singkat.

## 12. Keputusan desain yang sudah diambil kit (boleh diubah dengan alasan di `DECISIONS.md`)

| Topik | Keputusan | Alasan |
|---|---|---|
| Model | `stable-diffusion-v1-5/stable-diffusion-v1-5`, `…/stable-diffusion-inpainting`, `variant="fp16"` | Sesuai rubrik; runwayml 404; repo inpainting hanya punya safetensors fp16 |
| Segmentation | CLIPSeg `CIDAS/clipseg-rd64-refined` (berbasis teks) | Ringan, ada di transformers 5.x, cukup akurat untuk Bumi/astronaut |
| Gambar dasar K2 | `advanced_image` | Referensi inpainting memakai gambar versi advanced |
| Outpainting 1 sisi | ke **kanan** +256 px, prompt menambah bendera | Meniru contoh rubrik (bendera di kanan) |
| Zoom out | +128 px tiap sisi, prior warna tepi, overlap mask, strength < 1, negative "frame/border", seed dipilih dari eksplorasi | Menghindari efek bingkai (contoh TIDAK diterima) |
| Refiner | `StableDiffusionImg2ImgPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5")`, strength 0.2–0.4 | Rubrik minta model sama & strength kecil |
| Streamlit | perubahan minimal: model ID, label "Clear Memory", strength zoom out 0.95, overlap mask, token via Secrets | Menjaga "memakai interface template" sambil memperbaiki bug/rubrik |
| Video | 60–120 dtk, tampilkan **kedua tab** | Memenuhi brief (≤2 menit) & rubrik (1–5 menit) + bukti Advanced K3 |
