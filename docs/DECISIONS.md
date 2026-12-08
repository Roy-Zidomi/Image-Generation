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

Sumber: `runs/exploration/run_A/k1_prompt_P0..P7.png` + resolusi penuh `run_A/full/k1_P*_*.png` (run A, Colab T4, seed 222, 8 Des 2026).

| Kandidat | Simple: astronaut putih | bulan | Bumi | 2D | Advanced (cfg, steps) terbaik: 3 elemen? | Catatan |
|---|---|---|---|---|---|---|
| P0 | ✗ (celana kuning) | ✗ (piringan bulan ungu di belakang, tanpa permukaan) | ✗ (hanya bulan sabit; Bumi kecil baru muncul di adv 9/40) | ✓ | ✗ (semua adv baju kuning, tanpa tanah) | astronaut menutupi tengah gambar |
| P1 | ✓ | ✗ (berdiri di planet oranye kecil) | ✗ | ✓ | ✗ (7.5/30 baju kuning) | langit ungu, banyak bulan kuning |
| P2 | ✓ | ✗ (planet oranye + piringan ungu) | ✗ (bola kecil hijau-kuning kanan atas, tidak jelas Bumi) | ✓ | ✗ | 9/40 astronaut melayang |
| P3 | ✓ | ✗ (planet oranye) | ✗ | ✓ | ✗ | langit ungu + bulan kuning |
| **P4** | ✓ | ✓ (bukit pasir krem-oranye, seperti `ref_k1_simple`) | ✓ (kanan atas) | ✓ (kartun datar, outline) | ✓ semua (7.5/30, 9/40, 11/50) | komposisi hampir sama dengan referensi simple |
| P5 | ✗ (baju kuning) | ✗ | ✗ (adv: Bumi hanya pantulan di visor) | ✓ | ✗ | |
| P6 | ✓ | ✓ | ✓ | ⚠ semi-realistis (tekstur tanah seperti foto) | ✓ semua | paling mirip `ref_k1_advanced`, tetapi simple berisiko gagal syarat "ilustrasi 2D" |
| P7 | ✗ (baju kuning) | ✗ (piringan magenta) | ✓ kecil (kanan atas) | ✓ | ✗ | gaya buku anak |

**Terpilih:** `PROMPT = "astronaut in a white spacesuit on the moon surface with craters, planet Earth in the night sky, 2D digital art, cartoon illustration, vibrant colors"` (P4, 31 token) · `ADV_GUIDANCE_SCALE = 9.0` · `ADV_NUM_INFERENCE_STEPS = 40` · alasan: satu-satunya kandidat yang simple-nya jelas ilustrasi 2D **dan** memuat astronaut putih + permukaan bulan + Bumi; adv 9/40 paling bersih (7.5/30: bercak gelap di tanah + astronaut memegang cakram; 11/50: kaki menyatu dengan tanah), komposisi selaras dengan simple (`run_A/full/k1_P4_adv_cfg9.0_st40.png`). Karena `PROMPT` berubah dari default run A (P0) → gambar dasar K2 berubah → **HANDOFF B** (T2.5).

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
| 2026-12-08 | `src/pipeline/cell_28.py`: catatan default `MASK_TRIALS` diganti "belum diverifikasi …" (koordinat tetap) | Catatan lama berisi klaim hasil yang belum pernah dilihat (aturan jujur); catatan final ditulis dari hasil eksplorasi nyata |
| 2026-12-08 | Eksplorasi: kandidat mask 3 → 6 (A/B/C + D kecil, E lebar menimpa astronaut, F latar depan) | Percobaan "gagal" di `MASK_TRIALS` final harus berasal dari hasil nyata seed 9 yang terlihat di sheet, dan run final mereproduksinya |
| 2026-12-08 | Eksplorasi: semua kandidat juga disimpan resolusi penuh di `exploration/full/` (PNG; kanvas outpaint/zoom .jpg q92) | Thumbnail sheet terlalu kecil untuk menilai bingkai zoom out & detail refiner, dan untuk menyusun koordinat mask bila `PROMPT` berubah |
| 2026-12-08 | Eksplorasi: sakelar `EXPLORE_K1_PROMPTS` (default `True`) | Bila HANDOFF B diperlukan, pencarian prompt K1 (± 5 menit) bisa dilewati — hemat waktu peserta |
| 2026-12-08 | **Bug CLIPSeg (run A): mask 0% untuk semua kueri & threshold** (`run_A/k2_seg_search.png`). Akar masalah: CLIPSeg dilatih pada foto; pada ilustrasi 2D kueri pendek memberi logit negatif di semua piksel ("the planet earth": puncak −3.75 → sigmoid 0.02), threshold absolut 0.3–0.5 tidak pernah terlewati. Direproduksi lokal di CPU (venv terpisah, torch CPU) dengan transformers 4.57.1 dan 5.27.0 → logit identik (bukan regresi library; eager = sdpa; foto COCO "a cat" +3.16). Perbaikan `cell_35`: kueri deskriptif ("a blue planet" puncak 0.96 → Bumi ±7%; "an astronaut in a white spacesuit" 0.97 → ±12%, diuji pada `k1_P4_adv_cfg9.0_st40.png`) + normalisasi heatmap relatif (`relative=True`) + skor puncak dicetak. Fake CLIPSeg di `tests/fakes.py` kini meniru logit negatif nyata + tes regresi `test_segment_mask_survives_low_clipseg_scores` (kode lama terbukti gagal: "mask otomatis tidak boleh kosong") | Aturan 8: cari akar masalah, perbaiki di `src/`, tambah tes; fake lama (blob logit positif) membuat bug lolos dry-run |
| 2026-12-08 | Inpainting run A (gambar dasar P0): tidak ada satelit di 18 kombinasi (6 mask × 3 prompt, CFG 7.5) — model hanya menyambung astronaut/piringan bulan di sekitar mask (`run_A/k2_inpaint_search.png`). Run B: 6 mask baru untuk gambar dasar P4 (koordinat dari grid `run_A/full/k1_P4_adv_cfg9.0_st40.png`: astronaut x≈115–262, Bumi x≈340–512 y≤140), 3 prompt bergaya 2D cartoon, CFG 7.5 vs 12 (`INPAINT_GUIDANCE_SCALE` baru di `cell_30`) | Gambar dasar P4 punya ruang tanah kosong di kanan astronaut seperti referensi; CFG tinggi memperkuat kepatuhan pada prompt |
| 2026-12-08 | Refiner: parameter opsional `upscale` (`REFINER_UPSCALE`, default 1.0 = perilaku lama) di `generate_with_refiner`; crop detail & skor ketajaman kini dihitung pada resolusi yang sama. Run B menguji base 25/15 langkah × strength 0.3/0.4 × upscale 1.0/1.5 | Run A (`run_A/k2_refiner_search.png`): pada ukuran sama, refiner 0.2–0.4 hanya mengubah sedikit (kacamata muncul, skor ketajaman 1051 → 916–986), belum jelas "lebih detail" |

Cek T1.2 (8 Des 2026): seluruh prompt di `src/` + prompt demo Streamlit dihitung dengan `count_clip_tokens.py --backend bundled` → semua ≤ 75 token (terpanjang 33: P0 & negative prompt rubrik).

## §5 Hasil validasi akhir

```
(tempel ringkasan pytest, validate_notebook post ×2, check_video, package_submission)
```

## §6 Laporan rubric-reviewer

```
(tempel ringkasan level per kriteria + temuan)
```
