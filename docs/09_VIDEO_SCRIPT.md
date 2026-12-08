# 09 — Skrip Video Demo (target 90–115 detik; batas aman 60–120 detik)

Tujuan video: bukti otentik aplikasi berjalan **dan** memperlihatkan setiap komponen Kriteria 3 (Basic → Advanced). Brief: 30 dtk–2 menit; rubrik: 1–5 menit → ambil irisan **60–120 detik**. Nama akhir: `video_demo_aplikasi_BFGAI.mp4` (H.264).

## 1. Persiapan sebelum menekan Record

- [ ] App sudah terbuka via URL ngrok dan model **sudah termuat** (pemanasan 1× generate sudah dilakukan).
- [ ] Browser: satu tab saja, zoom 80–90% agar sidebar + 2 kolom terlihat; tutup notifikasi; jangan tampilkan token/secret.
- [ ] Siapkan prompt di clipboard (`docs/07_PROMPTS.md` §5).
- [ ] Set **Quality Steps 20–25** & scheduler **DPM++** agar menunggu sebentar (T4: ±4–6 dtk/gambar; batch 4 ±15–20 dtk).
- [ ] Alat rekam: Windows `Win+Alt+R` (Xbox Game Bar, .mp4) atau OBS; macOS `Cmd+Shift+5` (.mov → dikonversi agent ke .mp4); Linux OBS/SimpleScreenRecorder. Rekam area jendela browser.

## 2. Storyboard

| Waktu | Adegan | Yang harus terlihat (rubrik) |
|---|---|---|
| 0:00–0:06 | Tampilkan tab Colab sekilas: output sel URL ngrok, lalu klik/beralih ke tab app | app berjalan dari notebook Streamlit (bukti otentik) |
| 0:06–0:14 | Arahkan kursor ke sidebar: slider **Quality Steps** & **Creativity (CFG)**, **Seed**, dropdown **Scheduler** (buka, tunjukkan Euler A/DPM++/DDIM), slider **Batch Size**, tombol **Clear Memory** | K3-B2 slider, K3-S2 selectbox, K3-S1 input num_images, K3-S3 tombol |
| 0:14–0:32 | Tab **GENERATE**: ketik/tempel **Prompt** & **Negative Prompt** → Batch 1 → klik **🚀 Initialize Generation** → gambar muncul di "Visual Output" | K3-B2 text input + tombol Generate + hasil tampil |
| 0:32–0:55 | Ubah **Batch Size = 4**, scheduler **Euler A** (atau lainnya) → Generate → **grid 2×2** muncul → klik **Select Img 2** (toast) | K3-S1 grid 2×2, K3-S2 scheduler berfungsi |
| 0:55–1:00 | Klik **🧹 Clear Memory** → toast "Memory Cleared!" | K3-S3 |
| 1:00–1:25 | Tab **🛠️ EDIT** → mode **Inpainting**: coret area di canvas (drawable canvas) → prompt "a broken satellite…" → **⚡ Execute Inpainting** → hasil baru tampil (boleh buka expander "Lihat Masker Final") | K3-A1 tab edit, K3-A2 canvas → mask → inpainting |
| 1:25–1:50 | Mode **Outpainting (Zoom Out)** → isi prompt deskriptif → **🔍 Zoom Out (Expand)** → gambar diperluas | K3-A1 outpainting/zoom out |
| 1:50–1:55 | Diam 2–3 detik pada hasil akhir, stop rekaman | – |

Jika total > 120 detik: kurangi jeda, turunkan steps ke 20, atau agent memotong bagian kosong di awal/akhir (`--start/--end`). **Jangan** mempercepat/memotong di tengah proses generate secara menyesatkan.

## 3. Checklist verifikasi isi (dipakai agent pada frame hasil ekstraksi, T6.2)

- [ ] URL ngrok/Colab terlihat di awal (bukti berjalan).
- [ ] Input Prompt & Negative Prompt terlihat dipakai.
- [ ] Slider guidance scale (Creativity/CFG) & num_inference_steps (Quality Steps) terlihat.
- [ ] Tombol Generate ditekan dan gambar tampil.
- [ ] Batch 4 tampil grid 2×2.
- [ ] Dropdown scheduler dengan 3 opsi terlihat & dipakai.
- [ ] Tombol Clear Memory ditekan (toast terlihat).
- [ ] Tab EDIT: coretan pada canvas terlihat → hasil inpainting tampil.
- [ ] Zoom out dijalankan → hasil perluasan tampil.
- [ ] Durasi 60–120 dtk; format mp4 H.264 (`scripts/check_video.py` PASS).

## 4. Pasca-produksi (agent)

```bash
python scripts/check_video.py runs/video/<rekaman.ext> --convert-to submission/video_demo_aplikasi_BFGAI.mp4 \
    [--start <detik_awal>] [--end <detik_akhir>] [--max-width 1920]
mkdir -p runs/video/frames && ffmpeg -i submission/video_demo_aplikasi_BFGAI.mp4 -vf fps=1/4 runs/video/frames/f_%03d.png
```
Ukuran ideal < 60 MB (pakai `--max-width 1280 --crf 26` bila perlu).
