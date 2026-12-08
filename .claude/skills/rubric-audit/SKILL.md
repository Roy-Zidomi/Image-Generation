---
name: rubric-audit
description: Audit status submission BFGAI terhadap rubrik — jalankan semua cek otomatis, ekstrak & lihat gambar output, lalu laporkan status setiap baris docs/02_RUBRIC_MATRIX.md (✅/❌ + bukti). Pakai setelah run Colab final dan sebelum packaging.
---

# /rubric-audit

## 1. Cek otomatis
```bash
python -m pytest -q tests
```
Untuk setiap notebook yang ada (utamakan `submission/`, lalu `runs/final/`):
```bash
python scripts/validate_notebook.py <Pipeline nb> --kind pipeline --stage post --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb
python scripts/validate_notebook.py <Streamlit nb> --kind streamlit --stage post --template templates/Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb
python scripts/check_video.py submission/video_demo_aplikasi_BFGAI.mp4      # bila sudah ada
```
Notebook belum dijalankan? pakai `--stage pre` dan tandai item post sebagai "belum bisa dinilai".

## 2. Cek visual (wajib melihat sendiri)
```bash
python scripts/extract_outputs.py <Pipeline nb executed> --out runs/final/extracted_pipeline
```
Buka **setiap** PNG di `runs/final/extracted_pipeline/` dengan Read dan nilai V-01…V-14 memakai kriteria LULUS/GAGAL di `docs/02_RUBRIC_MATRIX.md`. Bandingkan dengan `reference/images/*` dan `reference/rubric_images/*` (terutama zoom out ACCEPTED vs NOT_ACCEPTED). Baca 3 sel observasi dan cocokkan tiap klaim dengan gambar (V-15). Bila video ada: ekstrak frame (`ffmpeg -i … -vf fps=1/4 runs/video/frames/f_%03d.png`) dan cek checklist `docs/09_VIDEO_SCRIPT.md` §3 (V-16).

## 3. Laporan
Tulis tabel ringkas (ID · status · bukti/alasan 1 kalimat) untuk semua baris K1/K2/K3/G, lalu:
- **Perkiraan level** per kriteria (Reject/Basic/Skilled/Advanced) — level = level tertinggi yang SEMUA syaratnya ✅.
- **Blocking issues** (menghalangi Advanced) + tindakan perbaikan konkret (file `src/…`, parameter, perlu run ulang atau tidak).
Simpan ringkasan ke `docs/DECISIONS.md` §3/§5. Jangan menandai ✅ untuk sesuatu yang belum benar-benar diperiksa.
