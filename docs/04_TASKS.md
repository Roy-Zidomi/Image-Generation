# 04 — Task Plan (urut, dengan kriteria selesai)

Legenda pemilik: **[A]** = Claude Code (agent), **[U]** = peserta (user), **[A→U]** = agent menyiapkan, user mengeksekusi.
Centang `[x]` saat selesai dan catat hal penting di `docs/DECISIONS.md`. Jangan lompat fase: setiap fase punya gerbang (gate).

---

## Fase 0 — Kickoff & setup

- [x] **T0.1 [A]** Baca `CLAUDE.md`, `docs/01_PRD.md`, `docs/02_RUBRIC_MATRIX.md`, `docs/03_TECH_SPEC.md`, `reference/kriteria.md`. Lihat gambar di `reference/images/` & `reference/rubric_images/`.
- [x] **T0.2 [A→U]** Tanyakan dalam **satu** pesan (pakai AskUserQuestion bila ada):
  1. Nama untuk file (format `Nama-Lengkap`, tanpa spasi, mis. `Budi-Santoso`).
  2. Mode eksekusi: Colab T4 (default) / GPU lokal NVIDIA ≥12 GB / Kaggle.
  3. Sudah punya akun ngrok + authtoken? (jika belum: daftar gratis di dashboard.ngrok.com → *Your Authtoken*).
  4. OS untuk merekam layar (Windows/macOS/Linux).
  → Catat jawaban di `DECISIONS.md` §0.
- [x] **T0.3 [A]** Tooling lokal: `python -m venv .venv` → aktifkan → `pip install -r requirements-dev.txt` → `python -m pytest -q tests`.
  **Selesai jika:** 29 test lulus (AppTest boleh *skip* bila streamlit tidak terpasang, tapi usahakan terpasang).
- [x] **T0.4 [A]** Pastikan template tidak berubah dari yang diasumsikan: `python scripts/nb_inspect.py templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb` (51 sel) dan Streamlit (22 sel; blank di sel 7, 9, 11). Jika peserta memberi template versi lain → perbarui `reference/template_cell_map.md` & pemetaan `src/` dulu.

**Gate 0:** nama, mode eksekusi, kesiapan ngrok diketahui; semua test hijau.

---

## Fase 1 — Build notebook eksplorasi (integration test di GPU)

- [x] **T1.1 [A]** Review draf `src/pipeline/*.py` terhadap `03_TECH_SPEC.md` (signature, seed, model ID, rantai gambar). Perbaiki bila perlu — draf sudah lulus dry-run, jadi perubahan harus beralasan.
- [x] **T1.2 [A]** Cek token semua prompt: `python scripts/count_clip_tokens.py --file <daftar prompt>` (semua ≤75).
- [x] **T1.3 [A]** Build: `python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb --cells src/pipeline --overlay src/exploration --out runs/exploration/Exploration_BFGAI.ipynb --strict`
- [x] **T1.4 [A]** `python -m pytest -q tests` + `python scripts/validate_notebook.py runs/exploration/Exploration_BFGAI.ipynb --kind pipeline --stage pre` → 0 FAIL.
- [x] **T1.5 [A→U] HANDOFF A** — jalankan skill `/colab-handoff exploration`. User: upload `runs/exploration/Exploration_BFGAI.ipynb` ke Colab → T4 → Run all (± 20–30 menit) → simpan `exploration_outputs.zip` ke `runs/exploration/` (lihat `06_RUNBOOK_HANDOFF.md` §2).

**Gate 1:** zip eksplorasi ada di `runs/exploration/`, notebook berjalan tanpa error di GPU (jika error → perbaiki → ulangi T1.3–T1.5).

---

## Fase 2 — Analisis eksplorasi & keputusan parameter

- [x] **T2.1 [A]** Ekstrak zip ke `runs/exploration/run_A/`. Buka (Read) setiap contact sheet: `k1_prompt_P*.png`, `k2_base_image_grid.png`, `k2_inpaint_search.png`, `k2_seg_search.png`, `k2_auto_inpaint_search.png`, `k2_outpaint_search.png`, `k2_zoom_search.png`, `k2_refiner_search.png`.
- [x] **T2.2 [A]** K1: nilai tiap kandidat prompt dengan tabel skor di `DECISIONS.md` §1 (astronaut putih / bulan / Bumi di langit / 2D untuk simple / kualitas). Pilih `PROMPT` + (`ADV_GUIDANCE_SCALE`, `ADV_NUM_INFERENCE_STEPS`) yang membuat **kedua** gambar lulus V-01 & V-02. Bila tak ada yang lulus → buat kandidat baru (`07_PROMPTS.md` §4) dan ulangi eksplorasi K1.
- [x] **T2.3 [A]** K2: pilih box mask (pakai grid koordinat), prompt inpainting (seed 9 tetap), kueri CLIPSeg + threshold, prompt auto-inpaint, seed/strength outpainting, fill/strength/seed zoom out (**wajib tanpa bingkai**, V-13), prompt/strength refiner (V-14). Aturan memilih: `05_EXPERIMENT_PLAN.md` §3. — *Selesai 9 Des: inpainting/CLIPSeg/auto-inpaint/refiner dari run B, outpaint & zoom dari run B2 (gladi resik rantai final, DECISIONS §2 & §4).*
- [x] **T2.4 [A]** Tulis nilai terpilih ke konstanta sel di `src/pipeline/` (hapus komentar `TODO(agent)` yang sudah selesai). Isi `MASK_TRIALS` dengan 3 percobaan **nyata** dari sheet + catatan yang benar-benar terlihat. — *Selesai 9 Des: tidak ada `TODO(agent)` tersisa di `src/`; `MASK_TRIALS` = 4 percobaan nyata.*
- [x] **T2.5 [A]** Jika `PROMPT` berubah dari default run A → gambar dasar K2 berubah → koordinat mask tidak valid. Lakukan **HANDOFF B** (eksplorasi ulang, cukup sekali). Jika tidak berubah → lanjut.

**Gate 2:** semua konstanta final terisi & tercatat di `DECISIONS.md` dengan alasan visual.

---

## Fase 3 — Build notebook Pipeline final

- [x] **T3.1 [A]** Build tanpa overlay → `submission/Pipeline_submission_BFGAI_<Nama>.ipynb` (`--strict`). — *Selesai 9 Des: 51 sel (19 kode).*
- [x] **T3.2 [A]** `python -m pytest -q tests` + `validate_notebook.py … --kind pipeline --stage pre --template …` → 0 FAIL, 0 WARN (WARN harus dijelaskan di DECISIONS bila tersisa). — *Selesai 9 Des: pre 0 FAIL / 0 WARN / 30 PASS, dry-run OK, pytest 31 passed.*
- [x] **T3.3 [A→U] HANDOFF C** — `/colab-handoff pipeline-final`. User: upload → T4 (GPU sama dengan eksplorasi) → **Runtime › Restart session and run all** → setelah selesai **File › Download › Download .ipynb** → taruh di `runs/final/` (nama bebas, mis. `Pipeline_executed.ipynb`). — *Selesai 13 Des: Colab T4, disalin ke `runs/final/Pipeline_executed.ipynb`.*

**Gate 3:** file executed ada di `runs/final/`.

---

## Fase 4 — Verifikasi output Pipeline & observasi

- [x] **T4.1 [A]** `python scripts/validate_notebook.py runs/final/Pipeline_executed.ipynb --kind pipeline --stage post --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb` — pada tahap ini FAIL yang wajar hanya OBS (observasi belum diisi). — *Selesai 13 Des: 3 FAIL (hanya 3 sel observasi), 0 WARN, 52 PASS.*
- [x] **T4.2 [A]** `python scripts/extract_outputs.py runs/final/Pipeline_executed.ipynb --out runs/final/extracted_pipeline` → buka **setiap** PNG; isi tabel bukti V-01…V-14 di `DECISIONS.md` §3 (LULUS/GAGAL + alasan singkat). — *Selesai 13 Des: 20 PNG dibuka, V-01…V-14 LULUS; V-13 juga dinilai subagent rubric-reviewer (Advanced, tanpa bingkai).*
- [x] **T4.3 [A]** Jika ada V-xx GAGAL → ubah parameter di `src/` → kembali ke T3.1 (maks. 2 iterasi; bila masih gagal, diskusikan opsi dengan user). — *Tidak diperlukan: tidak ada V-xx GAGAL; catatan kosmetik tanpa run ulang di DECISIONS §4.*
- [x] **T4.4 [A]** Tulis observasi dari gambar nyata: salin `src/observations/obs_*.md` → isi semua `[ISI…]` mengikuti `08_OBSERVATION_GUIDE.md`. Suntikkan:
  `python scripts/fill_markdown.py --nb runs/final/Pipeline_executed.ipynb --out submission/Pipeline_submission_BFGAI_<Nama>.ipynb --by-heading "Guidance Scale Explanation" src/observations/obs_cfg.md --by-heading "Inference Step Explanation" src/observations/obs_steps.md --by-heading "Scheduler Comparation" src/observations/obs_scheduler.md`
- [x] **T4.5 [A]** Validasi post pada file di `submission/` → **0 FAIL**. — *Selesai 13 Des: 0 FAIL, 0 WARN, 55 PASS (observasi 323/345/467 kata); hanya sel markdown 13/16/21 yang berbeda dari notebook executed.*

**Gate 4:** notebook Pipeline final (executed + observasi) di `submission/`, 0 FAIL, V-01…V-15 LULUS.

---

## Fase 5 — Notebook Streamlit & video

- [x] **T5.1 [A]** Review `src/streamlit/*.py` (lihat §4 TECH_SPEC). Build → `submission/Streamlit_submission_BFGAI_<Nama>.ipynb` (`--strict`); `validate_notebook.py --kind streamlit --stage pre` → 0 FAIL; pytest hijau. — *Selesai 13 Des: 22 sel (10 kode), pre 0 FAIL / 0 WARN / 33 PASS, pytest 31 passed.*
- [x] **T5.2 [A→U] HANDOFF D** — `/colab-handoff streamlit`. User (detail `06_RUNBOOK_HANDOFF.md` §4 & `09_VIDEO_SCRIPT.md`):
  1. Colab Secrets: `NGROK_AUTHTOKEN` (+ Notebook access ON). 2. Pilih sel terakhir (`ngrok.kill()`), jalankan **Runtime › Run before** (jangan *Run all* — sel terakhir menutup tunnel). 3. Buka URL ngrok → *Visit Site* → tunggu model termuat → **pemanasan** 1× generate. 4. Rekam layar mengikuti skrip (60–120 dtk). 5. Jalankan sel terakhir `ngrok.kill()`. 6. Download .ipynb → `runs/final/Streamlit_executed.ipynb`; video mentah → `runs/video/`. — *Selesai 13 Des: notebook sesi 1 diunduh 22:40; rekaman 1 tanpa klik Clear Memory → rekam ulang 22:57 (192 dtk) → `runs/video/raw_demo_2026-12-13_22-57-11.mp4` (DECISIONS §4).*
- [x] **T5.3 [A]** `validate_notebook.py runs/final/Streamlit_executed.ipynb --kind streamlit --stage post --template …` → 0 FAIL; salin ke `submission/Streamlit_submission_BFGAI_<Nama>.ipynb`. — *Selesai 13 Des: post 0 FAIL / 0 WARN / 41 PASS (eksekusi 1..10, URL ngrok tercetak, 0 beda kode vs build, token tidak tersimpan — hanya karakter penyamar getpass); disalin ke submission.*

**Gate 5:** notebook Streamlit executed + video mentah tersedia.

---

## Fase 6 — Video & requirements

- [x] **T6.1 [A]** `python scripts/check_video.py runs/video/<file> --convert-to submission/video_demo_aplikasi_BFGAI.mp4 [--start S --end E] [--max-width 1920]` → PASS (60–120 dtk, H.264). — *Selesai 13 Des: 7 segmen dipotong dulu dengan ffmpeg (DECISIONS §4) → PASS 116.9 dtk; setelah saran reviewer frame terakhir ditahan 2 dtk → 118.9 dtk, H.264 1280×720 + AAC, 3.7 MB.*
- [x] **T6.2 [A]** Verifikasi isi video: `ffmpeg -i submission/video_demo_aplikasi_BFGAI.mp4 -vf fps=1/4 runs/video/frames/f_%03d.png` → buka frame → centang checklist adegan di `09_VIDEO_SCRIPT.md` §3 (V-16). Adegan kurang → minta user rekam ulang bagian itu. — *Selesai 13 Des: frame di `runs/video/frames_final/` + cek per frame tiap sambungan; 10/10 butir §3 terpenuhi (V-16 LULUS).*
- [x] **T6.3 [A]** `python scripts/make_requirements.py runs/final/Pipeline_executed.ipynb runs/final/Streamlit_executed.ipynb --out submission/requirements.txt`. — *Selesai 13 Des: 13 paket, versi persis dari output notebook.*

---

## Fase 7 — Audit independen, packaging, serah terima

- [x] **T7.1 [A]** Jalankan subagent **rubric-reviewer** (`.claude/agents/rubric-reviewer.md`) atas `submission/`. Perbaiki semua temuan *blocking*; temuan minor dicatat. — *Selesai 13 Des: Advanced ×3, tanpa blocking, perkiraan Bintang 5; 2 saran opsional dikerjakan (DECISIONS §4, §6).*
- [x] **T7.2 [A]** `python scripts/package_submission.py --name <Nama>` → `submission/BFGAI_<Nama>.zip`. — *Selesai 13 Des: `BFGAI_Roy-Aldonit-Zidomi.zip` 19.6 MB, 4 entri di root, identik byte dengan sumber.*
- [x] **T7.3 [A]** Jalani `docs/11_QA_CHECKLIST.md` sampai semua tercentang. — *Selesai 13 Des.*
- [x] **T7.4 [A→U]** Serahkan: lokasi zip, ringkasan 3–5 baris (apa yang dicapai per kriteria), dan pengingat unggah di halaman submission Dicoding.

**Definition of Done:** lihat `01_PRD.md` §11.
