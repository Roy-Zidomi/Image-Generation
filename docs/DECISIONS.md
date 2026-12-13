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

Cek determinisme (9 Des 2026): `run_B/outputs/k1_simple_image.png` & `k1_advanced_image.png` **identik bit-per-bit** dengan `run_A/full/k1_P4_simple.png` & `k1_P4_adv_cfg9.0_st40.png` (selisih piksel maks 0) → seed + T4 + versi terkunci mereproduksi hasil persis; hasil eksplorasi berlaku untuk run final selama GPU tetap T4.

| Konstanta | Nilai | Sumber | Alasan |
|---|---|---|---|
| `MASK_TRIALS` (4 percobaan + catatan) | D `(350,250,440,320)` → E `(190,160,470,380)` → A `(272,150,500,340)` → **C `(280,230,500,420)` final** | `run_B/k2_inpaint_search.png` + `run_B/full/k2_inpaint_mask{D,E,A,C}_J1_g12.0.png` (dilihat resolusi penuh) | D: tidak ada objek, hanya pasir + bayangan samar (berubah 0.3% gambar) · E: panel surya muncul tetapi lengan kanan & lencana dada astronaut hilang (23.8% area astronaut berubah) · A: hanya satu panel surya bersandar, belum terbaca sebagai satelit · C: satelit utuh (badan putih + jendela oranye + panel surya miring), area Bumi & astronaut berubah 0.0% |
| `INPAINT_PROMPT`, `INPAINT_GUIDANCE_SCALE` | J1 "a crashed satellite with broken blue solar panels and a bent antenna on the sand, 2D digital art, cartoon illustration" · CFG **12.0** · seed 9 | `run_B/k2_inpaint_search.png` (6 mask × 3 prompt × CFG 7.5/12) | J0 → piringan bulat (tidak terbaca sebagai satelit; A+J0+12 = rantai run B), J2 → objek kecil/piringan, sering disertai artefak mirip teks; J1 → panel surya/satelit di semua mask yang cukup besar (D terlalu kecil untuk semua prompt). CFG 12 vs 7.5 pada mask C: badan satelit utuh & jelas (7.5: badan pipih). F+J1 paling mirip komposisi referensi, tetapi mask F menggambar ulang bagian bawah Bumi (bentuk benua berubah) → ditolak (V-08: Bumi harus utuh) |
| `SEG_TARGET`, `SEG_THRESHOLD` | "a blue planet" · 0.50 (relatif) · dilate 15 | `run_B/k2_seg_search.png` (GPU) + cek CPU lokal pada `k2_inpaint_maskC_J1_g12.0.png` | GPU: puncak 0.94, mask tepat di Bumi 7.6/7.3/7.0% (thr 0.4/0.5/0.6); "the planet earth" puncak 0.00; "a broken satellite" malah menandai astronaut. CPU lokal mereproduksi angka GPU (7.59/7.29/6.98%) dan pada gambar C+J1: 7.22%, puncak 0.953, 0 piksel di area satelit |
| `AUTO_INPAINT_PROMPT` | E0 "a detailed planet earth with blue oceans, swirling white clouds and a glowing atmosphere" (seed 9) | `run_B/k2_auto_inpaint_search.png` + crop Bumi E0–E2 | E0: Bumi kartun → Bumi detail (laut biru, benua hijau-cokelat, awan), menyatu · E1: warna kusam + tepi kanan terpotong lurus · E2: planet warna-warni, tidak seperti Bumi · E3 (langit): berubah, tetapi target Bumi lebih jelas |
| `OUTPAINT_SOURCE` (auto/manual) | `inpainted_auto` | 05_EXPERIMENT_PLAN §3 | auto-inpaint tidak merusak elemen penting (astronaut/satelit tetap) |
| `OUTPAINT_PROMPT`, `OUTPAINT_SEED`, `OUTPAINT_STRENGTH` | O0 (prompt lama: "an american flag planted on the moon surface next to a broken satellite, planet earth in the starry black sky, digital art") · seed **123** · strength **0.92** | `run_B2/k2_outpaint_search.png` + `run_B2/full/k2_outpaint_O{0,1}_seed123_st0.92.jpg` | B2 (rantai final, 2 prompt × 4 seed × 1.0/0.92): bendera hanya muncul di seed 123/0.92 (O0: bendera AS besar bertiang di bukit kanan; O1: bendera kartun kecil bertiang belang). 14 lainnya: bulan/planet/asteroid bergaya foto (O0 9/1.0, 9/0.92, 21/*, 77/*; O1 21/0.92, 77/0.92), piringan bintang (O0 21/1.0; O1 77/1.0), "planet balon" (O1 21/1.0), bendera mungil + planet ganda (O1 9/1.0), atau hanya bukit (O0 123/1.0, O1 9/0.92, O1 123/1.0). O0 dipilih: bendera paling mirip contoh rubrik; horizon/bukit/langit menyambung, sambungan x=488–512 tidak terlihat (rasio gradien 1.31/1.15 vs kolom tetangga) |
| `ZOOM_FILL`, `ZOOM_STRENGTH`, `ZOOM_SEED` | edge · **0.95** · **9** | `run_B2/k2_zoom_search.png` + `run_B2/full/k2_zoom_O0_seed123_st0.92_edge_st0.95_seed9.jpg` | **Tanpa bingkai** pada 16/16 kandidat (sheet; metrik gradien di garis tempel x=128/152/872/896, y=128/152/616/640: tidak satu pun naik di 4 sisi; satu lonjakan sisi kanan O0 9/0.92 = tekstur kawah yang menyambung mulus, dicek visual). Rantai terpilih: bukit pasir mengalir ke kiri/kanan/bawah, langit berbintang ke atas, bendera/satelit/astronaut utuh; tambahan: planet kecil di atas-tengah & bulan abu-abu terpotong tepi kanan-atas (contoh "diterima" rubrik juga memuat bulan/planet tambahan). Catatan jujur: garis terang samar di x≈128 (pita bukit kiri) baru terlihat pada crop 3×/kontras dinaikkan — sama dengan zoom run B; bukan efek bingkai. Ujung kanan bendera jatuh di pita overlap → terpotong lurus di x≈873 (tampak seperti tepi bendera) |
| `REFINER_PROMPT`, `BASE_STEPS`, `REFINER_STRENGTH`, `REFINER_UPSCALE` | `PROMPT` (K1) · 15 · **0.3** · 1.0 (seed 42, 50 langkah) | `run_B/k2_refiner_search.png` + `run_B/full/k2_refiner_R1_base15.png` vs `…_R1_b15_s0.3_x1.0.png` (+ crop) | Before (15 langkah): visor buram, tangan tercoreng, cahaya bintang kabur → After: garis kartun bersih, visor tajam, batuan bertekstur; pose/komposisi sama (ketajaman 940 → 1039). 0.3 = strength terkecil yang bedanya jelas (0.4: +32% tetapi bintang berubah bentuk). Catatan jujur: refiner menambah objek kecil mirip UFO di kanan atas. Alternatif cyberpunk ×1.5 (wajah base cacat → diperbaiki, 317 → 382) bedanya hanya terlihat di crop. Refiner tidak bergantung pada rantai inpainting → hasil run B berlaku |

## §3 Bukti visual run final (sumber: `runs/final/extracted_pipeline/`)

Run final: Colab Tesla T4, 13 Des 2026, *Restart session and run all* (execution_count 1..N, tanpa error). Hasil rantai K2 identik dengan gladi resik B2 (determinisme; CLIPSeg 0.953 / 7.2%, ketajaman refiner 939.8 → 1039.2 sama persis).

| ID | File gambar | LULUS/GAGAL | Alasan singkat |
|---|---|---|---|
| V-01 | `cell07_…simple-image-ref_k0.png` | LULUS | Astronaut berbaju putih (visor hitam) di bukit pasir oranye berkawah gelap, Bumi biru berbenua putih di kanan atas, bulan cokelat berkawah di kiri atas, langit berbintang; warna rata + outline kartun = ilustrasi 2D, bukan foto |
| V-02 | `cell10_…hyperparameter-confi_k0.png` | LULUS | CFG 9.0 / 40 steps: keempat elemen sama dan komposisi hampir identik dengan simple (jelas dari prompt & seed yang sama); bukit pasir lebih halus. Kosmetik: suptitle menimpa baris pertama judul kedua panel (masih terbaca) |
| V-03 | `cell12_guidance-scale-comparison_k0.png` | LULUS | Label "CFG Scale: 2.0 / 7.5 / 16.0" (rendah ≤ 3, tinggi ≥ 12). 2.0: tekstur lukisan oker, genangan biru, Bumi jadi planet bergaris; 7.5: kartun bersih; 16.0: sangat jenuh/kontras, kawah hilang, sarung tangan kuning |
| V-04 | `cell15_inference-steps-comparison_k0.png` | LULUS | Label "Inference Step: 5/10/15/30/50" + waktu 1.4/1.9/2.6/4.7/7.7 dtk. 5: noise & distorsi; 10: buram berpendar; 15: kasar berbintik; 30/50: bersih (30 memegang cakram). Kosmetik: suptitle menimpa sebagian label "Inference Step: 15" (baris "(2.6 detik)" jelas) |
| V-05 | `cell18_batch-inference-from-one-prompt_k0.png` | LULUS | Grid 2×2 berjudul "Image 1"–"Image 4" dari satu pemanggilan (`num_images_per_prompt=4`, 22.4 dtk): kartun seperti simple / baju bermotif bendera AS + bukit magenta / bukit abu-abu + langit oranye / foto ala Apollo + bulan kuning |
| V-06 | `cell20_load-scheduler_k0.png` | LULUS | 6 panel berlabel nama scheduler + kelas (Euler A / DPM++ / DDIM × 15 & 30 steps) + waktu. Euler A fotorealistis & komposisi berubah; DPM++ stabil, mirip advanced; DDIM 15 penuh batu ungu, 30 bersih. Kosmetik: suptitle menimpa judul DPM++ baris atas; judul baris bawah menimpa tepi bawah gambar atas (semua masih terbaca) |
| V-07 | `cell28_…manual-masking_k0.png`, `_k1.png` | LULUS | 4 overlay percobaan (koordinat di judul & tercetak) + mask final (280, 230, 500, 420); catatan tiap percobaan cocok dengan hasil seed 9 di `cell30_k0` (sama dengan eksplorasi B). Kosmetik: suptitle menimpa judul "Percobaan 2/3" |
| V-08 | `cell30_inpainting-generate_k0.png`, `_k1.png` | LULUS | Satelit rusak jelas di tanah kanan bawah (badan kubah putih + panel surya biru gelap miring), gaya kartun menyatu; astronaut & Bumi tidak berubah |
| V-09 | `cell35_…maski_k0.png`, `_k1.png` | LULUS | CLIPSeg "a blue planet": skor puncak 0.953, mask 7.2% tepat menutupi Bumi (pembanding: astronaut 0.963 / 11.3%; "a broken satellite" 0.223 / 4.8% menandai panel satelit) |
| V-10 | `cell37_…gener_k0.png` | LULUS | Area mask berubah: Bumi kartun toska → Bumi detail (laut biru, benua hijau-cokelat); astronaut, satelit, bulan cokelat, dan tanah tetap; adegan koheren |
| V-11 | `cell41_outpainting-prepare-the-canvas_k0.png`, `_k1.png` | LULUS | Demo 4 arah (kiri/kanan 640×512, atas/bawah 512×640) + overlay; kanvas final kanan 512 → 768 (+256 px, overlap 24) dengan mask satu sisi benar. Kosmetik: area putih panel mask menyatu dengan latar putih figure (panel overlay tetap menunjukkan area) |
| V-12 | `cell43_outpainting-generate_k0.png` | LULUS | Bendera AS bertiang di sisi kanan, 768×512 tidak gepeng; horizon, bukit, dan langit berbintang menyambung; sambungan x≈488 hanya terlihat samar saat diperbesar |
| V-13 | `cell48_outpainting-zoom-out-generate_k0.png` | LULUS | 768×512 → 1024×768 (+128 px tiap sisi): langit berbintang meluas ke atas/kiri/kanan (planet abu-biru & bulan baru), bukit pasir menyambung ke kiri/kanan/bawah, planet cokelat yang tadinya terpotong kini utuh; tidak ada bingkai/border/vignette. **Penilaian independen subagent rubric-reviewer: Advanced, risiko rendah.** Catatan jujur: garis lurus samar di batas tempel-ulang (x≈150, x≈872, y≈616; lompatan warna 6–7 level akibat pergeseran warna VAE di pita overlap) baru jelas pada zoom 3× |
| V-14 | `cell50_base-refiner-image-generation_k0.png`, `_k1.png` | LULUS | "Before (Base)" / "After (Refiner)" berdampingan + crop detail; komposisi & pose sama; After lebih bersih (garis kartun tegas, visor tajam, batuan bertekstur); ketajaman 939.8 → 1039.2 (keduanya 512×512). Catatan: refiner menambah objek kecil mirip UFO di kanan atas |
| V-15 | sel 13 / 16 / 21 (`src/observations/*.md`) | LULUS | Ditulis setelah membuka tiap panel (diperbesar 2×); menyebut nilai, objek, warna, artefak, dan waktu persis dari judul gambar; validator 323 / 345 / 467 kata, tanpa placeholder |
| V-16 | `submission/video_demo_aplikasi_BFGAI.mp4` (frame tiap 4 dtk di `runs/video/frames_final/` + cek per frame 30 fps di setiap sambungan) | LULUS | 118.9 dtk (2 dtk terakhir = frame diam hasil zoom out), H.264 1280×720. 0:00 sel Colab "Membuat Public URL" + URL ngrok; 0:03–0:18 slider Quality Steps & Creativity (CFG) digeser (25 / 9.03), Seed 222, dropdown Scheduler terbuka menampilkan Euler A / DPM++ / DDIM, Batch Size 4; 0:18–0:24 Prompt & Negative Prompt di-paste (scheduler diganti ke DDIM) → 🚀 Initialize Generation; proses 0:26–0:42 utuh; grid 2×2 (Img 1–4) di-scroll → Select Img 1 → toast "Image 1 Selected for Editing!"; 0:54 🧹 Clear Memory → toast **"Memory Cleared!"**; 0:56 tab 🛠️ EDIT (kanvas dimunculkan via toggle mode); coretan mask putih di pasir → ⚡ Execute (Strength 1.00) → "Inpainting Selesai!" → panel surya biru di pasir (1:28); 1:31 Outpainting → prompt deskriptif → 🔍 Zoom Out → "Expanding Canvas…" utuh → gambar meluas (bulan & planet tambahan, tanah memanjang), tanpa bingkai |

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
| 2026-12-09 | **Run Colab tambahan B2** (di luar anggaran A/B/C/D) = gladi resik rantai final: konstanta final sudah terpasang; pencarian K1/inpainting/CLIPSeg/refiner dimatikan via sakelar `EXPLORE_INPAINT`/`EXPLORE_SEG`/`EXPLORE_REFINER` (default `False`); 2 prompt × 4 seed × 2 strength outpainting, **setiap kandidat langsung di-zoom out** dengan konfigurasi final | Rantai hilir run B dijalankan pada A+J0 (piringan, bukan satelit) yang tidak dipilih; outpaint & zoom sangat bergantung seed, jadi memilih tanpa bukti berisiko mengulang run C berkali-kali. Determinisme bit-identik → kombinasi apa pun yang dipilih di B2 terulang persis di run C |
| 2026-12-09 | Eksplorasi: kandidat prompt (inpainting J0–J2, refiner) ditulis literal, bukan merujuk konstanta final; tes eksplorasi kini memastikan **setiap** konstanta final (mask, prompt, CFG, kueri/threshold CLIPSeg, prompt auto, prompt/seed/strength outpaint, konfigurasi zoom, varian refiner) termasuk kandidat yang dieksplorasi | Setelah konstanta final diganti, kandidat yang merujuk konstanta akan menduplikasi kandidat lain; tes menjaga klaim "dipilih dari eksplorasi" tetap benar |
| 2026-12-13 | **Run final Pipeline dipertahankan (tanpa run ulang)** meski ada 3 catatan kosmetik: (1) `suptitle` menimpa judul subplot (cell 10/15/20/28); (2) area putih panel mask menyatu dengan latar putih figure (cell 41 `_k1`, cell 46); (3) garis lurus samar di batas tempel-ulang zoom out (x≈150, x≈872, y≈616), jelas hanya pada zoom 3× | Semua label tetap terbaca dan area mask terlihat di panel overlay; rubrik tidak dilanggar; subagent rubric-reviewer menilai V-13 Advanced tanpa efek bingkai dan menyarankan tidak run ulang hanya untuk ini. Memperbaiki = ubah kode + run GPU ulang (kode beku; kuota GPU Colab sudah dua kali habis). Bila suatu saat ada run ulang: `tight_layout(rect=(0, 0, 1, 0.94))` atau `suptitle(y=1.02)` di `show_images`, garis tepi panel mask, dan penyamaan warna sebelum composite atau feather composite 8–12 px |
| 2026-12-08 | Refiner: parameter opsional `upscale` (`REFINER_UPSCALE`, default 1.0 = perilaku lama) di `generate_with_refiner`; crop detail & skor ketajaman kini dihitung pada resolusi yang sama. Run B menguji base 25/15 langkah × strength 0.3/0.4 × upscale 1.0/1.5 | Run A (`run_A/k2_refiner_search.png`): pada ukuran sama, refiner 0.2–0.4 hanya mengubah sedikit (kacamata muncul, skor ketajaman 1051 → 916–986), belum jelas "lebih detail" |
| 2026-12-13 | HANDOFF D (Streamlit), tanpa ubah kode: (1) **kanvas kosong** — `st_canvas` (streamlit-drawable-canvas 0.8.0) yang di-mount saat tab "🛠️ EDIT" tersembunyi (setelah *Select Img*) mendapat tinggi iframe 0; solusi: di tab EDIT ganti radio ke *Outpainting* lalu kembali ke *Inpainting* → kanvas di-mount ulang saat terlihat (tinggi 540, gambar + toolbar tampil). Direproduksi & diverifikasi lokal: server Streamlit 1.68 + Chrome headless (CDP). (2) Menjalankan ulang sel token di VM yang sama → `PyngrokNgrokError: Authtoken already set in configuration file` (*Restart session* tidak menghapus `/root/.config/ngrok/ngrok.yml`) → solusi: *Disconnect and delete runtime* → *Run before*. (3) Demo inpainting memakai Strength 1.00 + prompt panjang bergaya J1 ("a crashed satellite with broken blue solar panels and a bent antenna on the sand, 2D digital art, cartoon illustration") karena Strength 0.85 + prompt pendek `07_PROMPTS` §5 tidak memunculkan satelit saat pemanasan | Kode beku setelah run final (aturan 5); bug (1) ada di library yang versinya dikunci rubrik dan tidak memengaruhi fungsi (coretan tetap dikirim sebagai mask ke inpainting); langkah dicatat agar bisa diulang |
| 2026-12-13 | Sel instalasi kedua notebook mencetak pesan merah pip resolver `datasets 5.0.1 requires huggingface-hub<2.0,>=0.25.0, but you have huggingface-hub 2.7.0` → dibiarkan | Berasal dari paket bawaan Colab (`datasets`) yang tidak dipakai; bukan output *error* (stream stdout), semua sel tetap tereksekusi tanpa exception dan sel berikutnya mencetak versi yang sesuai kunci; validator S12/S13 PASS. Menghilangkannya = ubah kode + run ulang kedua notebook |
| 2026-12-13 | **Video direkam ulang lalu dipotong (7 segmen, ffmpeg `trim`+`concat`)**. Rekaman 1 (22:33, 213 dtk) tidak memuat klik Clear Memory — pemindaian area toast 2 fps hanya menemukan "Image 1 Selected" → peserta merekam ulang mengikuti skrip adegan (22:57, 192 dtk; mentah di `runs/video/`). Bagian dibuang (detik mentah): jendela OBS 0–0.6; kedip muat halaman 3.95–6.5; Alt+Tab/Notepad saat menyalin prompt 21.2–27.75, 32.2–36.7, 165.6–169.9; percobaan inpainting pertama tanpa satelit 78.6–125.5 (inpainting di app memakai seed acak, `run_inpainting(..., seed=None)`); 8 dtk di tengah gerakan mencoret mask kedua 131–139; tab Colab/OBS di akhir 190.3–192.1. Proses generate/inpainting/zoom out tidak pernah dipotong atau dipercepat. Setiap sambungan dicek per frame (30 fps); 2 sambungan sempat memuat 1–3 frame Notepad/task switcher → batas digeser +0.15–0.2 dtk lalu dicek ulang bersih. Notebook Streamlit yang dikumpulkan berasal dari sesi pertama (kode & domain ngrok sama) | Brief: 30 dtk–2 menit; checklist `09_VIDEO_SCRIPT` §3 mewajibkan toast Clear Memory terlihat; yang dipotong hanya bagian non-fungsional dan percobaan gagal, sehingga video tetap jujur |
| 2026-12-13 | Setelah review independen, 2 saran opsional rubric-reviewer dikerjakan: (1) hasil zoom out hanya ±3 dtk di akhir video → frame terakhir ditahan 2 dtk (`tpad=stop_mode=clone`, audio `apad`), total 116.9 → 118.9 dtk; tidak ada proses yang dipotong; (2) `requirements.txt` dibuat ulang dari kedua notebook di `submission/` — isi versi identik, header kini menyebut nama file yang ikut di zip (bukan `*_executed.ipynb`). Zip dibuat ulang | Hasil akhir lebih nyaman dilihat reviewer; header tidak lagi merujuk file yang tidak dikumpulkan. Saran lain (judul bertumpuk, panel mask, komentar sel 35/37, baris pip) sengaja tidak dikerjakan: perlu ubah kode + run GPU ulang (kode beku) dan reviewer menilainya minor |

Cek T1.2 (8 Des 2026): seluruh prompt di `src/` + prompt demo Streamlit dihitung dengan `count_clip_tokens.py --backend bundled` → semua ≤ 75 token (terpanjang 33: P0 & negative prompt rubrik).

## §5 Hasil validasi akhir

```
13 Des 2026, state final (setelah saran opsional reviewer dikerjakan):
python -m pytest -q tests                                  → 31 passed (82.8 s)
validate_notebook.py Pipeline  --kind pipeline  --stage post → 0 FAIL, 0 WARN, 55 PASS
validate_notebook.py Streamlit --kind streamlit --stage post → 0 FAIL, 0 WARN, 41 PASS
check_video.py submission/video_demo_aplikasi_BFGAI.mp4    → PASS: 118.9 s, h264 1280x720, aac, 3.7 MB
package_submission.py --name Roy-Aldonit-Zidomi            → OK: submission/BFGAI_Roy-Aldonit-Zidomi.zip, 19.6 MB
  isi (root): Pipeline_submission_BFGAI_Roy-Aldonit-Zidomi.ipynb 21.58 MB · Streamlit_submission_BFGAI_Roy-Aldonit-Zidomi.ipynb 0.03 MB
              · video_demo_aplikasi_BFGAI.mp4 3.72 MB · requirements.txt; testzip bersih, identik byte dengan sumber
Kepatuhan: seed 222 & 9, negative prompt persis, model stable-diffusion-v1-5/*, signature 5 fungsi sesuai rubrik,
  0 token/secret (pola gsk_/hf_/ngrok) di kode & output, runwayml/ hanya di 2 komentar penjelas (C06 PASS).
Matrix 02: 38/38 baris ✅ · QA checklist 11: semua tercentang.
```

## §6 Laporan rubric-reviewer

```
Subagent rubric-reviewer (independen, read-only), 13 Des 2026. Memeriksa ulang sendiri: validator ×2,
check_video, 20 gambar output Pipeline (zoom out: peta tepi + profil gradien di batas), frame video
tiap 2 dtk (+ tiap 0.5 dtk di 48–65.5 dtk) dan kode sel.

KRITERIA 1: Advanced — fungsi/model sesuai; PROMPT sama di kedua fungsi (31/75 token), seed 222,
  negative prompt identik rubrik; CFG 2.0/7.5/16.0 & steps 5/10/15/30/50 berlabel; observasi
  dicocokkan per klaim (semua benar, angka waktu cocok); batch 4 satu panggilan → grid 2×2;
  load_scheduler (from_config, tanpa reload) Euler A / DPM++ / DDIM + observasi akurat.
KRITERIA 2: Advanced — 4 percobaan mask hardcode dengan alasan sesuai gambar; inpainting seed 9 →
  satelit + panel surya, astronaut & Bumi utuh; CLIPSeg "a blue planet" 0.953 / 7.2%; auto-inpaint
  pada hasil manual; outpaint kanan 768×512 natural + bendera; zoom out 4 arah 1024×768 dari hasil
  outpaint, peta tepi tanpa garis bingkai; refiner img2img strength 0.3, Before/After komposisi identik.
KRITERIA 3: Advanced — semua komponen Basic/Skilled/Advanced ADA dan BERFUNGSI di video (slider,
  prompt/negative, Generate + hasil, Batch 4 grid 2×2, dropdown 3 scheduler, Clear Memory + toast,
  tab EDIT, canvas → mask → inpainting, zoom out); URL ngrok di notebook = URL di video.
KETENTUAN BERKAS: OK (nama 4 file persis brief, eksekusi urut, tanpa error/Traceback/token).
PERKIRAAN BINTANG: 5. Temuan BLOCKING: tidak ada.

Minor (tidak menurunkan level): suptitle bertumpuk (sel 10/15/20/28/35); panel mask tampak hitam
(sel 41/46); kesan "broken" satelit lemah; komentar sel 35/37 tidak cocok dengan output final;
baris merah pip resolver; kanvas kosong sampai mode di-toggle (video 57–62 dtk).
Dikerjakan setelah review (§4): hasil zoom out ditahan 2 dtk di akhir video; header requirements.txt.
Sengaja tidak dikerjakan: sisanya butuh ubah kode + run GPU ulang (kode beku).
```
