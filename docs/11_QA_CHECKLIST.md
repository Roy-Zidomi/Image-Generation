        # 11 — QA Checklist Final (semua harus ✅ sebelum zip diserahkan)

## A. Otomatis (jalankan & tempel ringkasannya ke DECISIONS §5)

```bash
python -m pytest -q tests
python scripts/validate_notebook.py submission/Pipeline_submission_BFGAI_<Nama>.ipynb  --kind pipeline  --stage post --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb
python scripts/validate_notebook.py submission/Streamlit_submission_BFGAI_<Nama>.ipynb --kind streamlit --stage post --template templates/Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb
python scripts/check_video.py submission/video_demo_aplikasi_BFGAI.mp4
python scripts/package_submission.py --name <Nama>
```
- [x] pytest hijau — 31 passed
- [x] validator Pipeline: 0 FAIL (WARN dijelaskan) — 0 FAIL / 0 WARN / 55 PASS
- [x] validator Streamlit: 0 FAIL (WARN dijelaskan) — 0 FAIL / 0 WARN / 41 PASS
- [x] video PASS (60–120 dtk, mp4/H.264) — 118.9 dtk, H.264 1280×720 + AAC, 3.7 MB
- [x] zip dibuat; isi tepat 4 file dengan nama benar — `submission/BFGAI_Roy-Aldonit-Zidomi.zip` 19.6 MB, 4 entri di root, testzip bersih, identik byte dengan sumber

## B. Visual (buka gambar hasil `extract_outputs.py`)

- [x] V-01 simple: astronaut putih, bulan, Bumi di langit, gaya 2D
- [x] V-02 advanced: 3 elemen + prompt sama
- [x] V-03/V-04 CFG & steps berlabel, perbedaan terlihat
- [x] V-05 batch 2×2 "Image 1–4"
- [x] V-06 3 scheduler berlabel
- [x] V-07 trial & error mask terlihat (≥2 percobaan + final, koordinat tercetak)
- [x] V-08 broken satellite jelas (seed 9)
- [x] V-09/V-10 auto-mask wajar + hasil berubah
- [x] V-11/V-12 outpainting satu sisi natural & tidak gepeng
- [x] V-13 zoom out semua arah, **tanpa bingkai**
- [x] V-14 refiner before/after, komposisi sama
- [x] V-15 observasi sesuai gambar, tanpa `[ISI`
- [x] V-16 checklist adegan video lengkap (`09_VIDEO_SCRIPT.md` §3) — 10/10 butir (rincian & detik: DECISIONS §3)

## C. Kepatuhan & kebersihan

- [x] Prompt K1 identik di `generate_simple_image` & `generate_advanced_image`; seed 222; negative prompt persis
- [x] Inpainting seed 9; input = gambar K1 — `INPAINT_SEED = 9`, `BASE_IMAGE = advanced_image`
- [x] Tidak ada `runwayml/` di kode — tidak dipakai (C06 PASS); hanya disebut di 2 komentar yang menjelaskan repo itu sudah dihapus dari Hugging Face
- [x] Tidak ada token/secret di source maupun output (cek juga output sel ngrok) — pola gsk_/hf_/token ngrok 0 hit; output sel ngrok hanya karakter penyamar getpass
- [x] Markdown template utuh (heading, instruksi, gambar referensi)
- [x] Execution count berurutan (Restart & Run all)
- [x] `requirements.txt` dibuat dari blok versi output (bukan dikarang)
- [x] Prompt bebas SARA/negatif
- [x] Subagent rubric-reviewer: K1 Advanced, K2 Advanced, K3 Advanced, tanpa temuan blocking — perkiraan Bintang 5 (DECISIONS §6)

## D. Serah terima

- [x] Path zip + ukuran disampaikan ke peserta
- [x] Ringkasan per kriteria (1–2 baris) + hal yang perlu diperhatikan saat unggah
