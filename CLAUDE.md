# CLAUDE.md — Submission "Proyek Image Generation" (BFGAI, Dicoding) · Target: ⭐⭐⭐⭐⭐

Kamu (Claude Code) mengeksekusi kit ini sampai menghasilkan `submission/BFGAI_<Nama>.zip` yang lolos **Advanced (4 pts) di ketiga kriteria** = Bintang 5. Komunikasi dengan peserta dalam **Bahasa Indonesia**.

## Mulai dari sini (urutan baca)
1. `docs/01_PRD.md` — tujuan, deliverable, DoD
2. `docs/02_RUBRIC_MATRIX.md` — setiap syarat rubrik → implementasi → bukti → cek (sumber kebenaran harian)
3. `docs/03_TECH_SPEC.md` — desain teknis & versi
4. `docs/04_TASKS.md` — rencana kerja bertahap (centang di sana)
5. Saat dibutuhkan: `05_EXPERIMENT_PLAN` · `06_RUNBOOK_HANDOFF` · `07_PROMPTS` · `08_OBSERVATION_GUIDE` · `09_VIDEO_SCRIPT` · `10_RISKS_PITFALLS` · `11_QA_CHECKLIST`
6. Rubrik asli: `reference/kriteria.md`; brief berkas: `reference/submission_brief.md`; gambar target: `reference/images/`, `reference/rubric_images/`

## Aturan emas (tidak bisa ditawar)
1. **Rubrik adalah hukum.** Prioritas bila bertentangan: `reference/kriteria.md` > `reference/submission_brief.md` > template > dokumen kit. Ambigu → pilih tafsiran yang menghasilkan bukti lebih banyak/ketat.
2. **Nilai terkunci** — jangan diubah: nama & parameter `generate_simple_image(prompt, negative_prompt, seed)`, `generate_advanced_image(prompt, negative_prompt, seed, guidance_scale, num_inference_steps)`, `load_scheduler(pipe, scheduler_name)`, `inpaint_engine(image, mask, prompt, …)`, `prepare_outpainting(...)`; **seed 222** (K1) & **seed 9** (inpainting); negative prompt K1 persis rubrik; model `stable-diffusion-v1-5/stable-diffusion-v1-5` & `stable-diffusion-v1-5/stable-diffusion-inpainting`; `streamlit_drawable_canvas==0.8.0`.
3. **Kode hidup di `src/`**, notebook dibangun dengan `scripts/build_notebook.py` dari `templates/` (read-only). Jangan mengedit JSON notebook manual. Markdown template (heading, instruksi, gambar referensi) tidak boleh berubah — kecuali 3 sel observasi via `scripts/fill_markdown.py`.
4. **Jujur & berbasis bukti.** Observasi, catatan trial-and-error mask, dan klaim kualitas hanya ditulis **setelah** kamu membuka gambar output nyata (Read PNG). Dilarang mengarang isi gambar, angka waktu, atau hasil yang belum dijalankan.
5. **Setelah run final, kode beku.** Hanya markdown boleh diubah. Mengubah kode = build ulang + run ulang di GPU.
6. **Tidak ada GPU di sini.** Eksekusi model lewat **handoff** ke peserta (`docs/06_RUNBOOK_HANDOFF.md`, skill `/colab-handoff`). Hemat waktu peserta: target 3–4 run Colab total. Mode GPU lokal hanya bila `nvidia-smi` membuktikan ada GPU ≥ 12 GB.
7. **Keamanan:** token ngrok/HF tidak pernah ditulis ke file atau diminta ditempel di chat. Notebook membaca `NGROK_AUTHTOKEN` dari Colab Secrets.
8. **Gerbang kualitas tiap fase:** `python -m pytest -q tests` hijau + `scripts/validate_notebook.py` 0 FAIL. Jangan serahkan apa pun ke peserta sebelum gerbang hijau.
9. **Catat** setiap keputusan/penyimpangan + alasannya di `docs/DECISIONS.md`.
10. Bahasa notebook (komentar, judul plot, observasi): Indonesia. Nama fungsi/parameter: sesuai rubrik.

## Peta folder
```
templates/            template asli (read-only) — jangan disentuh
src/pipeline/         cell_NN.py → sel kode notebook Pipeline (draf teruji; konstanta TODO(agent) diisi dari eksplorasi)
src/streamlit/        cell_NN.py → sel kode notebook Streamlit (logic.py, app.py, ngrok)
src/exploration/      sel tambahan notebook eksplorasi (contact sheet) — tidak dikumpulkan
src/observations/     kerangka observasi (isi [ISI…] setelah run final)
scripts/              build / validate / fill_markdown / extract_outputs / count_clip_tokens / check_video / make_requirements / package_submission / nb_inspect
tests/                pytest: dry-run notebook dengan fakes, AppTest Streamlit, tes skrip
runs/                 tempat peserta menaruh hasil Colab: exploration/, final/, video/
submission/           hasil akhir (4 file + zip)
reference/            rubrik, brief, peta sel template, gambar referensi
docs/                 PRD, matrix, spec, tasks, dst. + DECISIONS.md (log)
.claude/              skills (/colab-handoff, /rubric-audit, /package-submission) + agent rubric-reviewer
```

## Alur kerja (detail & checklist: `docs/04_TASKS.md`)
| Fase | Inti | Gate |
|---|---|---|
| 0 Kickoff | tanya: nama file, mode eksekusi, kesiapan ngrok, OS perekam; setup `.venv` + `pip install -r requirements-dev.txt`; pytest | test hijau |
| 1 Eksplorasi | build `runs/exploration/Exploration_BFGAI.ipynb` (`--overlay src/exploration`), validasi, **HANDOFF A** | zip eksplorasi diterima |
| 2 Keputusan | lihat semua contact sheet, pilih parameter (`05_EXPERIMENT_PLAN`), isi konstanta `src/`, catat DECISIONS; HANDOFF B bila PROMPT berubah | parameter final |
| 3 Final Pipeline | build `submission/Pipeline_submission_BFGAI_<Nama>.ipynb`, validasi pre, **HANDOFF C** (Restart & Run all) | executed di `runs/final/` |
| 4 Verifikasi | validate post, `extract_outputs`, cek V-01…V-14, tulis observasi → `fill_markdown` → 0 FAIL | Pipeline selesai |
| 5 Streamlit | build, validasi, **HANDOFF D** (Run before sel terakhir → rekam video → `ngrok.kill()`) | executed + video mentah |
| 6 Video & req | `check_video --convert-to`, cek frame (V-16), `make_requirements` | video PASS |
| 7 Audit & zip | subagent **rubric-reviewer**, `package_submission`, `11_QA_CHECKLIST` | DoD |

## Perintah kunci
```bash
python -m pytest -q tests
python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb --cells src/pipeline --out submission/Pipeline_submission_BFGAI_<Nama>.ipynb --strict
python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb --cells src/pipeline --overlay src/exploration --out runs/exploration/Exploration_BFGAI.ipynb --strict
python scripts/build_notebook.py --template templates/Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb --cells src/streamlit --out submission/Streamlit_submission_BFGAI_<Nama>.ipynb --strict
python scripts/validate_notebook.py <nb> --kind pipeline|streamlit --stage pre|post --template <template>
python tests/run_notebook_with_fakes.py <nb_pipeline>          # dry-run CPU (sudah dicakup pytest)
python scripts/extract_outputs.py runs/final/Pipeline_executed.ipynb --out runs/final/extracted_pipeline
python scripts/fill_markdown.py --nb runs/final/Pipeline_executed.ipynb --out submission/Pipeline_submission_BFGAI_<Nama>.ipynb --by-heading "Guidance Scale Explanation" src/observations/obs_cfg.md --by-heading "Inference Step Explanation" src/observations/obs_steps.md --by-heading "Scheduler Comparation" src/observations/obs_scheduler.md
python scripts/count_clip_tokens.py "<prompt>"
python scripts/check_video.py runs/video/<file> --convert-to submission/video_demo_aplikasi_BFGAI.mp4
python scripts/make_requirements.py runs/final/Pipeline_executed.ipynb runs/final/Streamlit_executed.ipynb --out submission/requirements.txt
python scripts/package_submission.py --name <Nama>
```

## Fakta teknis yang SUDAH diverifikasi (jangan diriset ulang kecuali muncul error nyata)
- `runwayml/stable-diffusion-v1-5` & `runwayml/stable-diffusion-inpainting` **dihapus dari Hugging Face (Agustus 2024)** → loader template Streamlit akan 404. Pakai `stable-diffusion-v1-5/*`.
- Repo inpainting hanya punya `*.fp16.safetensors` (+ `.bin`) → selalu `variant="fp16"`.
- Versi terkunci & teruji: diffusers 0.43.0, transformers 5.27.0, accelerate 1.16.0, streamlit 1.68.0, pyngrok 9.1.5, streamlit_drawable_canvas 0.8.0 (Python ≥ 3.11).
- `StableDiffusionInpaintPipeline` default output 512×512 → **selalu oper `height`/`width`** (kalau tidak, kanvas outpainting gepeng).
- `streamlit_drawable_canvas==0.8.0` mengirim background inline (tanpa `image_to_url`) → aman lewat ngrok; Streamlit 1.68 masih melayani component v1. `use_container_width` di 1.68 hanya warning console.
- CLIPSeg (transformers 5.x) mengembalikan logits `(B, 352, 352)`. Pada ilustrasi 2D skornya rendah (sigmoid < 0.03 untuk kueri pendek) → pakai kueri deskriptif ("a blue planet") + normalisasi heatmap relatif (`segment_mask(..., relative=True)`), lihat `03_TECH_SPEC` §3.1.
- Scheduler config SD 1.5 memuat `clip_sample=false`; diffusers mempertahankannya saat `from_config` (DDIM aman).
- Di notebook Streamlit **jangan Run all** — sel terakhir `ngrok.kill()` menutup tunnel. Pakai *Run before* lalu jalankan sel terakhir setelah merekam.
- Zoom out ditolak bila tampak **berbingkai** (`reference/rubric_images/rubric_k2_zoom_out_NOT_ACCEPTED_frame.png`).

## Skill & subagent
- `/colab-handoff <exploration|pipeline-final|streamlit>` — siapkan file + validasi + pesan instruksi untuk peserta.
- `/rubric-audit` — jalankan semua cek otomatis + visual, laporkan status per baris matrix.
- `/package-submission` — video, requirements, validasi akhir, zip, QA.
- Subagent `rubric-reviewer` — penilai independen ala reviewer Dicoding (read-only). Wajib di Fase 7.

## Definition of Done
Semua baris `docs/02_RUBRIC_MATRIX.md` ✅ (auto + visual) · pytest hijau · validator post 0 FAIL untuk kedua notebook · video 60–120 dtk mp4 · rubric-reviewer menilai Advanced ×3 tanpa blocking · `submission/BFGAI_<Nama>.zip` dibuat `package_submission.py` · peserta menerima ringkasan & lokasi zip.
