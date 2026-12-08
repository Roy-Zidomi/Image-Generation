# Brief Submission — Proyek Image Generation (kelas Belajar Fundamental Generative AI)

> Disalin dari brief yang diberikan peserta. Ringkasan tujuan + ketentuan berkas (verbatim untuk bagian ketentuan).

## Ringkasan proyek

- Fokus: Generative AI untuk **gambar**, pendekatan *engineering-oriented* dengan **Stable Diffusion 1.5** (bukan layanan siap pakai).
- Aspek teknis yang dinilai: pengaturan **seed** agar hasil bisa diulang, **komparasi konfigurasi parameter**, manipulasi **kanvas dan masker** untuk **inpainting** dan **outpainting**.
- Produk akhir: aplikasi sederhana **"Generative Image Suite"** (nama bebas) yang *end-to-end*: text-to-image + inpainting + outpainting dalam satu antarmuka **Streamlit**.

## Ketentuan berkas (verbatim)

Beberapa poin ini perlu diperhatikan ketika mengirimkan berkas submission salah satunya menggunakan bahasa pemrograman Python. Lalu dokumen yang dikumpulkan adalah sebagai berikut.

* Notebook Pipeline tempat Anda bereksperimen dengan format .ipynb.
   * Template Notebook Pipeline: [Template]_Pipeline_submission_BFGAI_Nama-siswa.ipynb (Colab: https://colab.research.google.com/drive/1LrsNIPwbgM4bg2bLYNbvy9eX_AEgnX1U?usp=sharing)
* Notebook Streamlit yang digunakan untuk membuat interface dengan format .ipynb.
   * Template Notebook Streamlit: [Template]_Streamlit_submission_BFGAI_Nama-siswa.ipynb (Colab: https://colab.research.google.com/drive/13ULZSc8FA-zVoOUkcDFk7RCRIRgqWB6M?usp=sharing)
* Video Demo Singkat dari aplikasi Streamlit dengan format .mp4 sebagai bukti otentik bahwa aplikasi pernah berjalan lancar.
   * Video menampilkan dua tab berikut yang secara fungsional berjalan:
      * Tab Generation
      * Tab Edit (Opsional)
   * Berdurasi setidaknya 30 detik - 2 menit.
* Kumpulkan seluruh pekerjaan Anda dalam 1 folder dan kirim dalam bentuk yang telah di-zip.
* File .ipynb yang dikirim telah dijalankan terlebih dahulu sehingga output ada tanpa reviewer perlu menjalankan ulang notebook.

```
BFGAI_Nama-siswa.zip
├── Pipeline_submission_BFGAI_Nama-siswa.ipynb
├── Streamlit_submission_BFGAI_Nama-siswa.ipynb
├── video_demo_aplikasi_BFGAI.mp4
├── requirements.txt
```

## Catatan rekonsiliasi (dibuat untuk kit ini)

| Topik | Brief berkas | Rubrik Kriteria 3 | Keputusan kit |
|---|---|---|---|
| Durasi video | 30 detik – 2 menit | "cukup 1-5 menit" | **60–120 detik** (memenuhi keduanya) |
| Tab Edit di video | Opsional | Advanced K3 butuh tab Inpainting/Outpainting + canvas | **Wajib ditampilkan** (bukti Advanced K3) |
| Nama file | `Nama-siswa` | – | Ganti dengan nama peserta, mis. `BFGAI_Budi-Santoso.zip` |
