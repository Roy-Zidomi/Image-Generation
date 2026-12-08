# BFGAI Claude Code Kit — Submission "Proyek Image Generation" (target Bintang 5)

Kit ini berisi semua yang dibutuhkan **Claude Code** untuk mengerjakan submission kelas *Belajar Fundamental Generative AI* (Dicoding) sampai level **Advanced di ketiga kriteria**. Isinya: PRD, matriks rubrik, spesifikasi teknis, rencana tugas, draf kode teruji, skrip validasi, dan panduan video.

## Isi singkat

| Folder/file | Isi |
|---|---|
| `CLAUDE.md` | instruksi utama untuk agent (dibaca otomatis oleh Claude Code) |
| `docs/` | 01 PRD · 02 Rubric Matrix · 03 Tech Spec · 04 Tasks · 05 Experiment Plan · 06 Runbook/Handoff · 07 Prompts · 08 Observasi · 09 Skrip Video · 10 Risiko · 11 QA · DECISIONS (log) |
| `reference/` | rubrik asli (markdown), brief berkas, peta sel template, gambar referensi |
| `templates/` | 2 template notebook asli (read-only) |
| `src/` | draf kode tiap sel notebook (sudah lulus dry-run & tes) + sel eksplorasi + kerangka observasi |
| `scripts/` | build notebook, validator rubrik, ekstrak output, penghitung token CLIP, cek/konversi video, requirements, packaging zip |
| `tests/` | 29 tes CPU (dry-run notebook dengan model palsu, tes Streamlit `AppTest`, tes skrip) |
| `runs/` | tempat Anda menaruh hasil dari Colab |
| `submission/` | hasil akhir (4 file + zip) |
| `.claude/` | skill `/colab-handoff`, `/rubric-audit`, `/package-submission` + subagent `rubric-reviewer` |

## Prasyarat

- Claude Code terpasang; Python **3.11+**; (disarankan) `ffmpeg` untuk konversi video.
- Akun Google (Colab, GPU T4 gratis) dan akun **ngrok** gratis (authtoken).
- Waktu: ± 2–3 jam total, sebagian besar menunggu Colab.

## Cara mulai

1. Ekstrak folder ini, buka terminal di dalamnya, jalankan `claude`.
2. Ketik:
   > Baca CLAUDE.md, lalu kerjakan docs/04_TASKS.md mulai Fase 0. Target Bintang 5.
3. Jawab pertanyaan awal agent: nama untuk file (mis. `Budi-Santoso`), mode eksekusi (Colab), kesiapan ngrok, OS perekam layar.

## Bagian yang Anda kerjakan sendiri (agent akan memandu tiap langkah)

| Handoff | Yang Anda lakukan | ± Waktu |
|---|---|---|
| A — Eksplorasi | upload notebook eksplorasi ke Colab (T4) → Run all → simpan `exploration_outputs.zip` ke `runs/exploration/` | 20–30 mnt |
| B — (opsional) | eksplorasi ulang bila agent meminta | 15–25 mnt |
| C — Pipeline final | upload → Restart session and run all → Download .ipynb ke `runs/final/` | 15–25 mnt |
| D — Streamlit + video | set Colab Secret `NGROK_AUTHTOKEN` → **Run before** sel terakhir → buka URL → rekam 60–120 dtk → jalankan sel `ngrok.kill()` → Download .ipynb & video ke `runs/` | 20–30 mnt |

Penting: jangan tempel token ngrok di notebook atau chat; di notebook Streamlit **jangan Run all** (sel terakhir menutup tunnel); pakai jenis GPU yang sama untuk semua run.

## Verifikasi kit (opsional)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest -q tests                             # 29 passed
```

## Fakta per 8 Desember 2026 yang sudah ditangani kit

- Repo `runwayml/stable-diffusion-v1-5` sudah dihapus dari Hugging Face → loader template Streamlit diganti ke `stable-diffusion-v1-5/*` (nama yang juga disebut rubrik).
- Versi dikunci & diverifikasi dari source: diffusers 0.43.0, transformers 5.27.0, accelerate 1.16.0, streamlit 1.68.0, pyngrok 9.1.5, streamlit_drawable_canvas 0.8.0.
- Durasi video: brief 30 dtk–2 mnt vs rubrik 1–5 mnt → kit menargetkan **60–120 dtk**.
