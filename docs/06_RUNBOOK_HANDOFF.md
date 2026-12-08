# 06 — Runbook & Protokol Handoff (agent ↔ peserta)

Claude Code tidak bisa menjalankan Stable Diffusion tanpa GPU. Setiap kali butuh GPU, agent **menyiapkan** file + instruksi, peserta **menjalankan** di Colab, lalu **mengembalikan** hasil ke folder `runs/`. Agent wajib memakai teks instruksi yang jelas (skill `/colab-handoff`).

## 0. Mode eksekusi

| Mode | Kapan | Siapa menjalankan notebook |
|---|---|---|
| **A. Colab T4 (default)** | peserta tanpa GPU | peserta (handoff) |
| B. GPU lokal NVIDIA ≥ 12 GB | `nvidia-smi` menunjukkan GPU | agent sendiri: `jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 <nb> --output <out>` (install torch CUDA sesuai pytorch.org dulu). Video tetap direkam peserta |
| C. Kaggle | kuota Colab habis | peserta: upload notebook → Settings: Accelerator **GPU**, **Internet ON** → Run All → unduh .ipynb. Token ngrok via input `getpass` saat sesi interaktif |

Gunakan **jenis GPU yang sama** untuk eksplorasi dan run final.

## 1. Persiapan satu kali (peserta)

1. Akun Google (Colab) — buka https://colab.research.google.com
2. Akun ngrok gratis — dashboard ngrok → *Your Authtoken* → salin token (jangan dibagikan/ditempel di notebook).
3. Di Colab, **Edit › Notebook settings**: pastikan **"Omit code cell output when saving this notebook" TIDAK dicentang** (output harus ikut tersimpan).

## 2. HANDOFF A/B — Notebook eksplorasi

File dari agent: `runs/exploration/Exploration_BFGAI.ipynb`

1. Colab: **File › Upload notebook** → pilih file tersebut.
2. **Runtime › Change runtime type › T4 GPU › Save**.
3. **Runtime › Run all**. Bila muncul permintaan *Restart session* setelah `pip install`: klik restart, lalu **Run all** lagi.
4. Tunggu ± 20–30 menit. Di akhir, `exploration_outputs.zip` terunduh otomatis (izinkan unduhan jika browser bertanya). Jika tidak: ikon folder (panel kiri) → klik kanan `exploration_outputs.zip` → *Download*.
5. Simpan zip ke folder kit: `runs/exploration/` (untuk run kedua: `runs/exploration/run_B/`).
6. Jika ada sel error: **jangan** perbaiki sendiri — kirim screenshot/teks error ke agent, atau **File › Download .ipynb** dan simpan ke `runs/exploration/` agar agent bisa membaca error-nya.

## 3. HANDOFF C — Notebook Pipeline final

File dari agent: `submission/Pipeline_submission_BFGAI_<Nama>.ipynb`

1. Upload ke Colab (seperti §2), GPU **T4** (sama dengan eksplorasi).
2. **Runtime › Restart session and run all** (menjamin urutan eksekusi 1..N tanpa sisa state).
3. Setelah semua sel selesai tanpa error: **File › Download › Download .ipynb**.
4. Simpan sebagai `runs/final/Pipeline_executed.ipynb`. **Jangan** mengedit apa pun setelah run (observasi diisi agent ke sel markdown tanpa menyentuh output).

## 4. HANDOFF D — Notebook Streamlit + rekam video

File dari agent: `submission/Streamlit_submission_BFGAI_<Nama>.ipynb` + `docs/09_VIDEO_SCRIPT.md`

1. Upload ke Colab, GPU **T4**.
2. **Colab Secrets** (ikon kunci 🔑 di sidebar kiri) → *Add new secret* → Name `NGROK_AUTHTOKEN`, Value = token ngrok → aktifkan **Notebook access**.
3. Klik sel **terakhir** (`ngrok.kill()`), lalu **Runtime › Run before** (Ctrl/Cmd+F8). ⚠️ Jangan *Run all*: sel terakhir akan langsung menutup tunnel.
4. Tunggu output "Streamlit server siap…" lalu URL `https://….ngrok-free.app` (atau domain ngrok lain) tercetak. Buka URL → halaman peringatan ngrok → **Visit Site**.
5. Pemuatan pertama mengunduh & memuat 2 model (± 3–6 menit). Setelah UI muncul, lakukan **pemanasan**: generate 1 gambar (agar video tidak berisi menunggu unduhan).
6. **Rekam layar** mengikuti `docs/09_VIDEO_SCRIPT.md` (60–120 detik). Simpan video mentah ke `runs/video/`.
7. Kembali ke Colab, jalankan sel terakhir `ngrok.kill()`.
8. **File › Download › Download .ipynb** → simpan sebagai `runs/final/Streamlit_executed.ipynb`.

## 5. Troubleshooting cepat

| Gejala | Penyebab umum | Tindakan |
|---|---|---|
| `OSError … runwayml/stable-diffusion-v1-5 is not a valid model identifier` | memakai template asli | pakai notebook dari agent (`stable-diffusion-v1-5/*`) |
| Prompt *Restart session* setelah pip | paket ter-upgrade | restart, Run all lagi |
| `CUDA out of memory` | VRAM penuh | Runtime › Restart session; pastikan T4; di app: Clear Memory, batch ≤ 4, steps ≤ 30 |
| Gambar hitam + "Potential NSFW content was detected" | safety checker *false positive* | lapor ke agent (ubah prompt/parameter) |
| ngrok `ERR_NGROK_4018` / authtoken | secret belum diset / Notebook access mati | ulangi §4 langkah 2 |
| ngrok `ERR_NGROK_108` / batas sesi | tunnel lama masih hidup | jalankan sel `ngrok.kill()`, lalu sel `ngrok.connect` lagi |
| App: "Error loading models" | unduhan gagal/timeout | di Colab: `!tail -n 50 streamlit.log`; reload halaman |
| Canvas tidak menampilkan gambar | rerender awal | reload halaman / pindah tab EDIT lagi; bila tetap → lapor ke agent (lihat TECH_SPEC §4 rencana cadangan) |
| Unduhan zip tidak muncul | popup diblokir | ambil manual dari panel Files |

## 6. Template pesan handoff (agent → peserta)

```
✅ File siap: <path>
Tolong jalankan di Colab (± <estimasi> menit):
1) ...langkah singkat dari runbook...
Setelah selesai, simpan <nama file hasil> ke <folder> lalu balas "selesai".
Jika ada error, kirim teks error atau unduh .ipynb-nya ke <folder>.
```
