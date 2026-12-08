        # 11 — QA Checklist Final (semua harus ✅ sebelum zip diserahkan)

## A. Otomatis (jalankan & tempel ringkasannya ke DECISIONS §5)

```bash
python -m pytest -q tests
python scripts/validate_notebook.py submission/Pipeline_submission_BFGAI_<Nama>.ipynb  --kind pipeline  --stage post --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb
python scripts/validate_notebook.py submission/Streamlit_submission_BFGAI_<Nama>.ipynb --kind streamlit --stage post --template templates/Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb
python scripts/check_video.py submission/video_demo_aplikasi_BFGAI.mp4
python scripts/package_submission.py --name <Nama>
```
- [ ] pytest hijau
- [ ] validator Pipeline: 0 FAIL (WARN dijelaskan)
- [ ] validator Streamlit: 0 FAIL (WARN dijelaskan)
- [ ] video PASS (60–120 dtk, mp4/H.264)
- [ ] zip dibuat; isi tepat 4 file dengan nama benar

## B. Visual (buka gambar hasil `extract_outputs.py`)

- [ ] V-01 simple: astronaut putih, bulan, Bumi di langit, gaya 2D
- [ ] V-02 advanced: 3 elemen + prompt sama
- [ ] V-03/V-04 CFG & steps berlabel, perbedaan terlihat
- [ ] V-05 batch 2×2 "Image 1–4"
- [ ] V-06 3 scheduler berlabel
- [ ] V-07 trial & error mask terlihat (≥2 percobaan + final, koordinat tercetak)
- [ ] V-08 broken satellite jelas (seed 9)
- [ ] V-09/V-10 auto-mask wajar + hasil berubah
- [ ] V-11/V-12 outpainting satu sisi natural & tidak gepeng
- [ ] V-13 zoom out semua arah, **tanpa bingkai**
- [ ] V-14 refiner before/after, komposisi sama
- [ ] V-15 observasi sesuai gambar, tanpa `[ISI`
- [ ] V-16 checklist adegan video lengkap (`09_VIDEO_SCRIPT.md` §3)

## C. Kepatuhan & kebersihan

- [ ] Prompt K1 identik di `generate_simple_image` & `generate_advanced_image`; seed 222; negative prompt persis
- [ ] Inpainting seed 9; input = gambar K1
- [ ] Tidak ada `runwayml/` di kode
- [ ] Tidak ada token/secret di source maupun output (cek juga output sel ngrok)
- [ ] Markdown template utuh (heading, instruksi, gambar referensi)
- [ ] Execution count berurutan (Restart & Run all)
- [ ] `requirements.txt` dibuat dari blok versi output (bukan dikarang)
- [ ] Prompt bebas SARA/negatif
- [ ] Subagent rubric-reviewer: K1 Advanced, K2 Advanced, K3 Advanced, tanpa temuan blocking

## D. Serah terima

- [ ] Path zip + ukuran disampaikan ke peserta
- [ ] Ringkasan per kriteria (1–2 baris) + hal yang perlu diperhatikan saat unggah
