# Kriteria Penilaian Submission — Proyek Image Generation (BFGAI)

> Sumber: dokumen kriteria resmi yang diberikan peserta (`kritereia.docx`), dikonversi ke Markdown.
> Teks dipertahankan apa adanya; hanya struktur (heading/indentasi) yang dirapikan.
> Gambar contoh disimpan di `reference/rubric_images/` dan `reference/images/`.

## Catatan umum

Submission ini mengharuskan Anda untuk melalui dua tahapan, yaitu eksperimen dan pembuatan interface. Oleh karena itu, penting untuk memperhatikan beberapa hal berikut ini sebelum memulai pengerjaan proyek.

- Pastikan notebook dapat dijalankan sepenuhnya tanpa *error* sebelum dikirimkan, agar seluruh proses berjalan dengan baik dan hasil dapat diverifikasi.
- Penuhi terlebih dahulu kriteria **Basic submission** sebelum melanjutkan ke level **Skilled** dan **Advanced**.
- Jika mengalami keterbatasan komputasi, Anda sangat dianjurkan untuk memanfaatkan GPU *free tier* yang tersedia di Google Colab atau Kaggle.
- Anda bebas menggunakan *prompt* apa pun selama tidak mengandung unsur SARA atau hal-hal negatif. Namun, untuk keperluan perbandingan, sangat disarankan menggunakan prompt yang sama.

---

## Kriteria 1: Melakukan Image Generation dari Teks (Text-to-Image)

### Reject (0 pts)
- Tidak membuat fungsi `generate_simple_image()` standar menggunakan *Stable Diffusion Pipeline* dari library *Diffuser* atau justru menggunakan library dan model lain.
- Tidak membuat fungsi `generate_advanced_image()` dengan tetap menggunakan *Stable Diffusion Pipeline*, tanpa menambahkan parameter selain prompt.
- Tidak melakukan *proses image generation* menggunakan kedua fungsi yang telah dibuat atau gambar yang dihasilkan sama sekali tidak mendekati gambar contoh yang diberikan. Selain itu, menggunakan *prompt* yang berbeda pada kedua fungsi yang dibuat.
- Gambar yang dihasilkan sama sekali tidak mendekati gambar contoh yang diberikan, misalnya menghasilkan pemandangan alam, objek acak, atau tokoh realistis.

### Basic (2 pts)
- Membuat fungsi `generate_simple_image()` standar menggunakan *Stable Diffusion Pipeline* dari library *Diffuser* menggunakan model [stable-diffusion-v1-5/stable-diffusion-v1-5](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5) dan berisi parameter dasar berikut.
  - Prompt
  - Negative_prompt
  - Seed
- Membuat fungsi `generate_advanced_image()` dengan tetap menggunakan *Stable Diffusion Pipeline* dan model yang sama, serta berisi beberapa parameter tambahan berikut.
  - Prompt
  - Negative_prompt
  - Seed
  - Guidance_scale
  - num_inference_step
- Melakukan *proses image generation* untuk menghasilkan gambar yang semirip mungkin dengan gambar berikut yang juga telah disediakan di template Notebook menggunakan kedua fungsi yang telah dibuat. Gunakan **Seed bernilai 222** dan negative prompt *"photorealistic, realistic, photograph, 3d render, messy, blurry, low quality, bad art, ugly, sketch, grainy, unfinished, chromatic aberration"*.
  - **Gambar untuk fungsi `generate_simple_image()`** → `reference/images/ref_k1_simple_image_seed222.png`
  - **Gambar untuk fungsi `generate_advanced_image()`** → `reference/images/ref_k1_advanced_image_seed222.png`
  - Pastikan prompt yang digunakan pada fungsi `generate_simple_image()` dan `generate_advanced_image()` sama, sehingga hasilnya dapat dibandingkan secara objektif. Fokus penilaian bukan pada kemiripan piksel yang sempurna, melainkan pada kesesuaian elemen visual utama berikut:
    - Subjek berupa astronaut dengan setelan luar angkasa berwarna putih.
    - Latar berupa permukaan bulan.
    - Bumi tampak di langit.
    - Untuk simple image, pastikan gaya visual berupa digital art atau ilustrasi 2D, bukan foto realistis.
  - **Note:** *"Stable Diffusion v1.5 memiliki batas 75 token untuk prompt. Apabila prompt Anda melebihi batas tersebut, bagian akhir prompt akan dipotong secara otomatis dan elemen kunci yang Anda tuliskan di akhir dapat hilang tanpa peringatan. Susun prompt secara ringkas dan letakkan elemen terpenting di bagian awal."*

### Skilled (3 pts)
- Semua ketentuan Basic terpenuhi.
- Melakukan eksperimen dengan beberapa nilai *Guidance Scale* atau *CFG scale* yang berbeda untuk melihat pengaruhnya terhadap tingkat kesesuaian gambar dengan prompt. Contoh: `reference/rubric_images/rubric_k1_cfg_scale_example.png` (CFG Scale: 2 vs CFG Scale: 16).
- Melakukan eksperimen pada jumlah *inference steps* dengan membandingkan hasil dari step rendah (5–15) dan step tinggi (30–50). Contoh: `reference/rubric_images/rubric_k1_inference_steps_example.png`.
- Menuliskan hasil perbandingan dari masing-masing eksperimen tersebut secara jelas pada bagian notebook yang telah disediakan, disertai dengan observasi terhadap perubahan visual yang terlihat.
  - **Guidance Scale**
    - **Gambar dengan "Scale" Rendah:** "Jelaskan karakteristik gambar yang dihasilkan, seperti tingkat detail, kesesuaian dengan prompt, dan variasi visual yang terlihat."
    - **Gambar dengan "Scale" Tinggi:** "Jelaskan perbedaan yang terlihat dibandingkan guidance scale rendah, terutama pada detail gambar dan kedekatannya dengan prompt."
  - **Jumlah Inference Step**
    - **Gambar dengan "Step" Rendah:** "Jelaskan karakteristik gambar yang dihasilkan, seperti tingkat detail, ketajaman, serta kemungkinan munculnya noise atau artefak."
    - **Gambar dengan "Step" Tinggi:** "Jelaskan perbedaan yang terlihat dibandingkan step rendah, terutama pada detail gambar, kehalusan hasil, dan stabilitas visual."
- **Note:** *"Pada tahap ini Anda bebas menghasilkan gambar baru dari prompt atau tetap menggunakan prompt gambar Astronot sebelumnya. Namun, gunakan prompt yang konsisten pada setiap eksperimen agar perbandingan tetap adil."*

### Advanced (4 pts)
- Semua ketentuan Skilled terpenuhi.
- Melakukan *batch inference* untuk menghasilkan empat gambar sekaligus, kemudian menampilkannya dalam bentuk *grid* 2×2 agar hasilnya mudah dibandingkan. Contoh: `reference/rubric_images/rubric_k1_batch_grid_2x2_example.png` (judul "Image 1" … "Image 4").
- Mengimplementasikan fungsi `load_scheduler(pipe, scheduler_name)` yang memungkinkan pergantian algoritma sampling secara fleksibel tanpa perlu memuat ulang model. Berikut beberapa algoritma sampling yang perlu disertakan.
  - Euler A
  - DPM++
  - DDIM
- Menuliskan hasil perbandingan gambar yang dihasilkan oleh 3 Scheduler yang berbeda tersebut pada bagian yang telah disediakan pada notebook.
  - **Gambar dengan "Euler A Scheduler":** "Jelaskan karakteristik gambar yang dihasilkan."
  - **Gambar dengan "DPM++ Scheduler":** "Jelaskan karakteristik gambar yang dihasilkan."
  - **Gambar dengan "DDIM Scheduler":** "Jelaskan karakteristik gambar yang dihasilkan."
- **Note:** *"Pada tahap ini Anda bebas menghasilkan gambar baru dari prompt atau tetap menggunakan prompt gambar Astronot sebelumnya. Namun, gunakan prompt yang konsisten pada setiap eksperimen agar perbandingan tetap adil."*

---

## Kriteria 2: Menyempurnakan Gambar Melalui Image-to-Image

### Reject (0 pts)
- Tidak membuat fungsi `inpaint_engine()` yang menerima input berupa image, mask, dan prompt, atau tidak menggunakan model yang berbeda dengan yang diberitahukan.
- Menggunakan gambar dari sumber lain, bukan gambar hasil dari `generate_simple_image()` atau `generate_advanced_image()` sebagai image.
- Tidak melakukan proses *masking* secara manual dengan menentukan area yang akan di-*mask* secara hardcode melalui pendekatan trial and error.
- Hasil Inpainting yang dilakukan tidak menggambarkan *satelite* atau *broken satelite* maupun tidak berhubungan dengan gambar dasarnya.

### Basic (2 pts)
- Melakukan proses *masking* secara manual dengan menentukan area yang akan di-mask secara *hardcode* melalui pendekatan *trial and error.*
- Membuat fungsi `inpaint_engine()` yang menerima input berupa *image*, *mask*, dan *prompt*, serta wajib menggunakan model khusus *Stable Diffusion Inpainting*, yaitu [stable-diffusion-v1-5/stable-diffusion-inpainting](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-inpainting).
- Gunakan gambar hasil dari `generate_simple_image()` atau `generate_advanced_image()` sebagai image, bukan gambar baru.
- Hasil Inpainting yang Anda lakukan perlu dibuat semirip mungkin atau setidaknya menambahkan *broken satelite* seperti pada Gambar yang ditetapkan berikut ini. (Gunakan **Seed bernilai 9**)
  - **Gambar yang Diharapkan** → `reference/images/ref_k2_inpainting_broken_satellite_seed9.png`

### Skilled (3 pts)
- Semua ketentuan Basic terpenuhi.
- Menerapkan *masking* menggunakan model *segmentation* untuk menghasilkan area *mask* secara otomatis.
- Menerapkan inpainting menggunakan *masking* yang dihasilkan secara otomatis melalui model segmentation pada gambar hasil inpainting manual di level basic sebelumnya.
- Membuat fungsi `prepare_outpainting()` yang mampu memperluas kanvas ke satu arah tertentu (kiri, kanan, atas, atau bawah) dari gambar hasil inpainting (manual atau otomatis).
- Melakukan proses outpainting pada satu sisi saja menggunakan gambar hasil inpainting (manual atau otomatis) sebagai input. Berikut adalah **beberapa contoh** gambar hasil perluasan satu sisi yang diharapkan (ini **BUKAN** *batch inference*) → `reference/rubric_images/rubric_k2_outpainting_one_side_examples.png` (lihat juga `reference/images/ref_k2_outpainting_one_side.png`).

### Advanced (4 pts)
- Semua ketentuan Skilled terpenuhi.
- Mengembangkan logika outpainting lebih lanjut untuk mendukung fitur "Zoom Out", sehingga gambar dapat diperluas ke berbagai arah. Terapkan pada gambar hasil outpainting satu sisi sebelumnya.
- Pastikan area perluasan terisi konten yang masih berhubungan dengan gambar asal, misalnya sama-sama menampilkan permukaan bulan dan langit berbintang. Pada tahap ini Anda tidak diharuskan untuk meniru spesifik satu gambar saja, tetapi berikut beberapa output yang dapat dijadikan referensi (ini **BUKAN** *batch inference*).
  - Beberapa contoh hasil "Zoom Out" yang **diterima** → `reference/rubric_images/rubric_k2_zoom_out_ACCEPTED.png`
  - Beberapa contoh hasil "Zoom Out" yang **TIDAK diterima** → `reference/rubric_images/rubric_k2_zoom_out_NOT_ACCEPTED_frame.png` (gambar asal tampak seperti foto berbingkai di tengah kanvas — efek "frame/border").
- Menerapkan *Refiner Pattern Logic* dengan menggunakan teknik *Two-Stage Generation* (*Base* + *Refiner*). Pada tahap ini Anda akan menghasilkan gambar baru dari prompt (text-to-image dua tahap) dan tidak memerlukan gambar dari tahap sebelumnya.
  - **Stage 1:** menghasilkan gambar awal menggunakan `StableDiffusionPipeline` seperti pada Kriteria 1.
  - **Stage 2:** menyempurnakan hasil Stage 1 dengan mengopernya ke `StableDiffusionImg2ImgPipeline`. Gunakan model refiner yang sama dengan Base, yaitu `stable-diffusion-v1-5/stable-diffusion-v1-5`, dan gunakan nilai strength yang kecil agar refiner hanya menyempurnakan detail tanpa mengubah komposisi gambar.
  - Terakhir, tampilkan gambar hasil Stage 1 dan Stage 2 berdampingan, seperti pola "Before dan After". Contoh → `reference/rubric_images/rubric_k2_refiner_before_after_example.png` (judul "Before (Base)" dan "After (Refiner)").

---

## Kriteria 3: Membuat Interface dengan Streamlit

### Reject (0 pts)
- Tidak melengkapi logic generate gambar dan menggunakan interface yang memanfaatkan Streamlit yang telah disediakan di template notebook.
- *Interface* tidak memiliki beberapa komponen berikut:
  - *Text input* untuk memasukkan *prompt* dan *negative prompt*.
  - *Slider* untuk mengatur hyperparameter, yaitu:
    - guidance_scale
    - num_inference_steps
  - Tombol Generate untuk memulai proses pembuatan gambar.
- Gambar hasil generation tidak ditampilkan langsung pada layar setelah proses selesai.
- Tidak melakukan screen record hasil interface yang terbentuk dengan menampilkan tampilan interface-nya dan tidak menyimpan videonya dalam format .mp4

### Basic (2 pts)
- Melengkapi logic generate gambar dan menggunakan interface yang memanfaatkan Streamlit yang telah disediakan di template notebook.
- *Interface* wajib memiliki beberapa komponen berikut:
  - *Text input* untuk memasukkan *prompt* dan *negative prompt*.
  - *Slider* untuk mengatur hyperparameter, yaitu:
    - guidance_scale
    - num_inference_steps
  - Tombol Generate untuk memulai proses pembuatan gambar.
  - Gambar hasil generation harus ditampilkan langsung pada layar setelah proses selesai.
- Screen record hasil interface yang terbentuk dengan menampilkan tampilan interface-nya cukup 1-5 menit dan simpan videonya dalam format .mp4.

### Skilled (3 pts)
- Semua ketentuan Basic terpenuhi.
- Menambahkan input `num_images` untuk menghasilkan beberapa gambar dalam satu kali proses, kemudian menampilkan hasil batch generation (misalnya 4 gambar) dalam format Grid 2×2.
- Mengintegrasikan Dropdown (Selectbox) yang memungkinkan pengguna memilih di antara Scheduler berikut.
  - Euler A
  - DPM++
  - DDIM
- Menambahkan tombol "*Clear Memory*" pada *interface* pengguna yang berfungsi untuk memanggil `gc.collect()` dan `torch.cuda.empty_cache()`, untuk membantu manajemen memori dan VRAM GPU secara manual.

### Advanced (4 pts)
- Semua ketentuan Skilled terpenuhi.
- Menambahkan tab baru pada *interface* aplikasi yang secara khusus digunakan untuk melakukan proses Inpainting dan outpainting (zoom-out) terhadap gambar yang telah di-generate sebelumnya.
- Mengintegrasikan library **streamlit-drawable-canvas** ke dalam aplikasi, sehingga pengguna dapat mencoret atau menggambar langsung pada gambar hasil generasi di browser untuk membentuk *mask*, yang kemudian dikirimkan ke fungsi Inpainting.

---

## Target nilai

`reference/rubric_images/target_rating_bintang5.png`: **level 4 = Bintang 5 = A = Advanced ("Tingkat Lanjut")** — "Anda sudah memenuhi semua kompetensi dengan sangat baik atau tingkat lanjut."
Untuk aman, **ketiga kriteria harus mencapai Advanced (4 pts)**.
