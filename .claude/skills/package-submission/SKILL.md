---
name: package-submission
description: Finalisasi submission BFGAI — konversi/cek video, buat requirements.txt dari output notebook, audit independen, lalu buat BFGAI_<Nama>.zip dengan struktur persis brief. Pakai di Fase 6–7 setelah kedua notebook executed & video mentah tersedia.
argument-hint: "<Nama>"
---

# /package-submission $ARGUMENTS

`<Nama>` = nama peserta tanpa spasi (mis. `Budi-Santoso`), ambil dari `docs/DECISIONS.md` §0 bila argumen kosong.

1. **Video**
   ```bash
   python scripts/check_video.py runs/video/<rekaman> --convert-to submission/video_demo_aplikasi_BFGAI.mp4 [--start S --end E] [--max-width 1920]
   ```
   Harus PASS (60–120 dtk, mp4/H.264). Cek isi via frame (`docs/09_VIDEO_SCRIPT.md` §3). Adegan kurang → minta peserta merekam ulang (jelaskan adegan mana).
2. **Notebook** — pastikan `submission/Pipeline_submission_BFGAI_<Nama>.ipynb` (executed + observasi terisi) dan `submission/Streamlit_submission_BFGAI_<Nama>.ipynb` (executed) ada dan lolos `validate_notebook.py --stage post` (0 FAIL).
3. **requirements.txt**
   ```bash
   python scripts/make_requirements.py runs/final/Pipeline_executed.ipynb runs/final/Streamlit_executed.ipynb --out submission/requirements.txt
   ```
4. **Audit independen** — panggil subagent `rubric-reviewer` untuk folder `submission/`. Perbaiki semua temuan blocking (ulangi langkah terkait). Tempel ringkasan ke `docs/DECISIONS.md` §6.
5. **Zip**
   ```bash
   python scripts/package_submission.py --name <Nama>
   ```
   Default layout: 4 file langsung di dalam zip (sesuai pohon di brief). `--layout folder` hanya bila peserta meminta.
6. **QA** — jalani `docs/11_QA_CHECKLIST.md` sampai semua tercentang.
7. **Serah terima** ke peserta (singkat): path zip + ukuran, ringkasan 1 baris per kriteria, pengingat unggah zip di halaman submission Dicoding.
