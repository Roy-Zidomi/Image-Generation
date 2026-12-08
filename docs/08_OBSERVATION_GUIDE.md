# 08 — Panduan Menulis Observasi (sel 13, 16, 21 notebook Pipeline)

Rubrik Skilled/Advanced K1 menilai observasi yang **jelas** dan **sesuai perubahan visual**. Reviewer membandingkan teks dengan gambar di output — klaim yang tidak tampak di gambar adalah tanda bahaya.

## 1. Aturan wajib

1. Tulis **setelah** run final (Fase 4) dan **hanya** berdasarkan gambar di `runs/final/extracted_pipeline/` (buka tiap PNG).
2. Bahasa Indonesia, kalimat lengkap, spesifik: sebut **nilai** (CFG 2 / 16, 5 vs 50 steps), **objek** (astronaut, Bumi, kawah, bintang), **atribut** (warna, kontras, saturasi, ketajaman, noise, artefak, komposisi), dan **waktu** (detik, dari judul gambar).
3. Struktur per sel: kalimat pengaturan eksperimen → poin rendah → poin tinggi (atau per scheduler) → kesimpulan 1–2 kalimat. Pertahankan heading asli (`### **Guidance Scale Explanation:**`, dst.) — `fill_markdown.py` menolak bila heading berubah.
4. 3–5 kalimat per poin. Hindari teori panjang; boleh 1 kalimat penjelasan mekanisme (mis. "CFG mengatur seberapa kuat prediksi bersyarat prompt didorong menjauh dari prediksi tanpa prompt").
5. Tidak boleh tersisa `[ISI` atau kalimat placeholder template (validator memeriksa).
6. Jika hasil berlawanan dengan teori umum (mis. CFG tinggi justru kurang detail), **tulis yang terlihat** dan beri dugaan penyebab dengan kata "kemungkinan".

## 2. Kosakata yang membantu

- Detail: *tekstur kawah, garis helm, pantulan visor, gradasi langit, kepadatan bintang*.
- Kesesuaian prompt: *elemen X muncul/hilang, gaya 2D terjaga/berubah ke semi-realistis*.
- Kualitas: *tajam, halus, buram, noise berbintik, artefak warna, bentuk belum terbentuk, oversaturated, kontras berlebihan, burn-in*.
- Stabilitas: *komposisi berubah antar step* (khas Euler A — ancestral), *konvergen cepat* (DPM++), *halus & deterministik* (DDIM, eta=0).
- Diminishing returns: *30→50 step hanya beda tipis, waktu naik ~X detik*.

## 3. Pola kalimat (isi dengan pengamatan nyata — JANGAN disalin mentah)

- "Pada **CFG 2.0**, … (apa yang terlihat) … sehingga kesesuaian dengan prompt **rendah/sedang** karena …"
- "Dibanding CFG rendah, **CFG 16.0** menghasilkan … ; namun terlihat … (efek samping) …"
- "Pada **5 step**, gambar masih … ; pada **15 step** … mulai terbentuk …"
- "**30 dan 50 step** … ; perbedaannya … sementara waktu naik dari … ke … detik."
- "**Euler A** … (ciri) … ; antara 15 dan 30 step komposisinya … ."
- "**DPM++ (2M Karras)** … sudah … pada 15 step …"
- "**DDIM** … ; pada 15 step … dibanding 30 step …"
- Kesimpulan: "Untuk prompt ini, … paling seimbang karena …"

## 4. Alur teknis

```bash
# 1) edit langsung src/observations/obs_cfg.md, obs_steps.md, obs_scheduler.md — ganti semua [ISI…]
# 2) suntikkan ke notebook executed (output tidak tersentuh)
python scripts/fill_markdown.py --nb runs/final/Pipeline_executed.ipynb \
  --out submission/Pipeline_submission_BFGAI_<Nama>.ipynb \
  --by-heading "Guidance Scale Explanation" src/observations/obs_cfg.md \
  --by-heading "Inference Step Explanation" src/observations/obs_steps.md \
  --by-heading "Scheduler Comparation"      src/observations/obs_scheduler.md
python scripts/validate_notebook.py submission/Pipeline_submission_BFGAI_<Nama>.ipynb --kind pipeline --stage post \
  --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb
```

## 5. Self-check sebelum selesai

- [ ] Setiap kalimat bisa ditunjuk buktinya di gambar/judul gambar.
- [ ] Nilai (CFG/steps/scheduler/waktu) sama persis dengan yang tercetak di output.
- [ ] Ada kesimpulan untuk tiap sel.
- [ ] Tidak ada `[ISI`, "Jelaskan karakteristik…", atau teks bahasa Inggris campur aduk yang tidak perlu.
