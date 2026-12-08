# DECISIONS — Log keputusan & bukti (diisi agent selama pengerjaan)

> Aturan: setiap nilai yang dipilih wajib punya sumber (file sheet/output) + alasan visual 1 kalimat. Jangan menulis klaim tentang gambar yang belum dilihat.

## §0 Kickoff

| Item | Nilai |
|---|---|
| Nama file peserta (`<Nama>`) | `Roy-Aldonit-Zidomi` (jawaban peserta "Roy Aldonit Zidomi"; spasi → `-` sesuai format wajib `package_submission.py`) |
| Mode eksekusi (Colab T4 / GPU lokal / Kaggle) | Colab T4 — GPU lokal peserta RTX 4050 Laptop **6 GB** (`nvidia-smi`, 8 Des 2026) < 12 GB → mode lokal tidak memenuhi syarat |
| Jenis GPU yang dipakai (harus sama untuk eksplorasi & final) | NVIDIA **T4** (Colab) untuk run A/B/C/D |
| Akun ngrok siap? | Sudah — token disimpan sendiri oleh peserta di Colab Secrets `NGROK_AUTHTOKEN` (tidak pernah ditulis di file/chat) |
| OS perekam video | Windows 11 (Xbox Game Bar `Win+Alt+R` atau OBS → .mp4) |

Tooling lokal (Fase 0, 8 Des 2026): Python 3.13 (`py -3.13`) + `.venv` dari `requirements-dev.txt` (streamlit 1.68.0, pytest 9.2.0); ffmpeg/ffprobe 9.1 via `winget install Gyan.FFmpeg`; `python -m pytest -q tests` → **29 passed**.
Template diperiksa dengan `nb_inspect.py`: Pipeline 51 sel, Streamlit 22 sel, blank `________` hanya di sel kode 7 (2), 9 (8), 11 (9) → sesuai `reference/template_cell_map.md`.

## §1 Kriteria 1 — pemilihan prompt (sumber: `runs/exploration/run_*/k1_prompt_P*.png`)

| Kandidat | Simple: astronaut putih | bulan | Bumi | 2D | Advanced (cfg, steps) terbaik: 3 elemen? | Catatan |
|---|---|---|---|---|---|---|
| P0 | | | | | | |
| P1 | | | | | | |
| … | | | | | | |

**Terpilih:** `PROMPT = "…"` · `ADV_GUIDANCE_SCALE = …` · `ADV_NUM_INFERENCE_STEPS = …` · alasan: …

## §2 Kriteria 2 — parameter

| Konstanta | Nilai | Sumber | Alasan |
|---|---|---|---|
| `MASK_TRIALS` (3 percobaan + catatan) | | k2_inpaint_search.png | |
| `INPAINT_PROMPT` | | | |
| `SEG_TARGET`, `SEG_THRESHOLD` | | k2_seg_search.png | |
| `AUTO_INPAINT_PROMPT` | | k2_auto_inpaint_search.png | |
| `OUTPAINT_SOURCE` (auto/manual) | | | |
| `OUTPAINT_SEED`, `OUTPAINT_STRENGTH` | | k2_outpaint_search.png | |
| `ZOOM_FILL`, `ZOOM_STRENGTH`, `ZOOM_SEED` | | k2_zoom_search.png | harus tanpa bingkai |
| `REFINER_PROMPT`, `REFINER_STRENGTH` | | k2_refiner_search.png | |

## §3 Bukti visual run final (sumber: `runs/final/extracted_pipeline/`)

| ID | File gambar | LULUS/GAGAL | Alasan singkat |
|---|---|---|---|
| V-01 | | | |
| V-02 | | | |
| V-03 | | | |
| V-04 | | | |
| V-05 | | | |
| V-06 | | | |
| V-07 | | | |
| V-08 | | | |
| V-09 | | | |
| V-10 | | | |
| V-11 | | | |
| V-12 | | | |
| V-13 | | | |
| V-14 | | | |
| V-15 | (observasi) | | |
| V-16 | (frame video) | | |

## §4 Penyimpangan dari kit / perubahan desain

| Tanggal | Apa | Kenapa |
|---|---|---|
| 2026-12-08 | Repo git dibuat (`main`, remote `github.com/Roy-Zidomi/Image-Generation`), `core.autocrlf=false` khusus repo ini; commit bertahap berbahasa Inggris tanpa trailer kredit AI | Permintaan peserta; `autocrlf=true` bawaan Git for Windows bisa mengubah line ending notebook/markdown saat checkout |
| 2026-12-08 | `.gitignore`: `.gitkeep` di `runs/*` ikut dilacak; `.ipynb_checkpoints/` & `*.log` diabaikan | Folder `runs/` tetap ada di clone baru; log/checkpoint bukan bagian kit |

## §5 Hasil validasi akhir

```
(tempel ringkasan pytest, validate_notebook post ×2, check_video, package_submission)
```

## §6 Laporan rubric-reviewer

```
(tempel ringkasan level per kriteria + temuan)
```
