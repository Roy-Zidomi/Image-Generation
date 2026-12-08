---
name: colab-handoff
description: Siapkan notebook BFGAI untuk dijalankan peserta di Google Colab (GPU) — build, validasi, dry-run, lalu kirim instruksi langkah demi langkah. Pakai setiap kali butuh GPU (eksplorasi, run final Pipeline, atau Streamlit + rekam video).
argument-hint: "<exploration|pipeline-final|streamlit>"
---

# /colab-handoff $ARGUMENTS

Tujuan: peserta cukup mengikuti instruksi singkat tanpa berpikir; hasil kembali ke folder `runs/` dalam format yang bisa diverifikasi.

## 1. Pra-syarat (hentikan bila gagal)
- `docs/DECISIONS.md` §0 terisi (nama `<Nama>`, mode eksekusi, ngrok).
- `python -m pytest -q tests` hijau.

## 2. Build + validasi sesuai jenis

### `exploration`
```bash
python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb \
  --cells src/pipeline --overlay src/exploration --out runs/exploration/Exploration_BFGAI.ipynb --strict
python scripts/validate_notebook.py runs/exploration/Exploration_BFGAI.ipynb --kind pipeline --stage pre
python tests/run_notebook_with_fakes.py runs/exploration/Exploration_BFGAI.ipynb
```
Hasil yang diminta: `exploration_outputs.zip` → `runs/exploration/` (run kedua: `runs/exploration/run_B/`). Estimasi 20–30 menit.

### `pipeline-final`
Pastikan semua `TODO(agent)` di `src/pipeline/` sudah diputuskan (lihat DECISIONS §1–§2).
```bash
python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb \
  --cells src/pipeline --out submission/Pipeline_submission_BFGAI_<Nama>.ipynb --strict
python scripts/validate_notebook.py submission/Pipeline_submission_BFGAI_<Nama>.ipynb --kind pipeline --stage pre \
  --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb
python tests/run_notebook_with_fakes.py submission/Pipeline_submission_BFGAI_<Nama>.ipynb
```
Hasil yang diminta: .ipynb ber-output → `runs/final/Pipeline_executed.ipynb`. Estimasi 15–25 menit. Wajib **Restart session and run all**, GPU sama dengan eksplorasi.

### `streamlit`
```bash
python scripts/build_notebook.py --template templates/Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb \
  --cells src/streamlit --out submission/Streamlit_submission_BFGAI_<Nama>.ipynb --strict
python scripts/validate_notebook.py submission/Streamlit_submission_BFGAI_<Nama>.ipynb --kind streamlit --stage pre \
  --template templates/Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb
```
Hasil yang diminta: `runs/final/Streamlit_executed.ipynb` + video mentah di `runs/video/`. Sertakan isi ringkas `docs/09_VIDEO_SCRIPT.md` (storyboard + persiapan) di pesan. Tekankan: **Run before** pada sel terakhir (jangan Run all), Colab Secret `NGROK_AUTHTOKEN`, pemanasan sebelum merekam, `ngrok.kill()` setelah merekam.

## 3. Pesan ke peserta
Gunakan template `docs/06_RUNBOOK_HANDOFF.md` §6, isi langkah dari §2/§3/§4 runbook yang relevan. Maksimal ±12 baris, bernomor, sebut path file sumber, path tujuan hasil, estimasi waktu, dan apa yang harus dibalas ("selesai" / teks error). Jangan meminta token ditempel ke chat.

## 4. Setelah peserta membalas
- Pastikan file hasil ada di path yang diminta; bila tidak, minta dengan sopan (sebut path persis).
- Lanjutkan ke fase berikutnya di `docs/04_TASKS.md` dan centang tugas handoff.
