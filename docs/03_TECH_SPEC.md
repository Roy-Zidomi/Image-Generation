# 03 — Technical Spec

## 1. Lingkungan eksekusi

| Komponen | Nilai | Catatan |
|---|---|---|
| Runtime | Google Colab, **GPU T4** (metadata template `gpuType: T4`) | Kaggle/GPU lokal ≥ 12 GB VRAM juga bisa |
| Python | ≥ 3.11 (diffusers 0.43 / transformers 5.27 / streamlit 1.68 mensyaratkan ≥ 3.11) | Colab 2026 memakai 3.12 |
| torch | bawaan Colab (≥ 2.6 wajib untuk memuat `.bin` lewat transformers 5.x) | jangan di-upgrade |
| diffusers | **0.43.0** | API `StableDiffusion*Pipeline`, scheduler & signature `__call__` sudah diverifikasi dari source |
| transformers | **5.27.0** | `CLIPSegProcessor`/`CLIPSegForImageSegmentation` ada; logits CLIPSeg berbentuk `(B, 352, 352)` |
| accelerate | **1.16.0** | memuat model lebih cepat/hemat RAM |
| streamlit | **1.68.0** | `use_container_width` masih diterima (deprecated, warning hanya di console) |
| streamlit_drawable_canvas | **0.8.0** (wajib, dari template) | background dikirim inline sebagai array → aman di balik ngrok |
| pyngrok | **9.1.5** | `ngrok.set_auth_token`, `ngrok.connect(8501).public_url`, `ngrok.kill()` |

Model:
- Base/refiner: `stable-diffusion-v1-5/stable-diffusion-v1-5` (scheduler bawaan PNDM; config memuat `clip_sample=false`, `set_alpha_to_one=false`, `steps_offset=1`).
- Inpainting: `stable-diffusion-v1-5/stable-diffusion-inpainting` (UNet 9 channel). **Hanya** tersedia `*.fp16.safetensors` + `.bin` → selalu `variant="fp16"`.
- Segmentation: `CIDAS/clipseg-rd64-refined`.
- **Jangan** pakai `runwayml/*` (dihapus Agustus 2024 → 404).

## 2. Struktur kode & cara build

Sumber kebenaran kode = file di `src/`, bukan notebook. Notebook dibangun dari template asli + file sel:

```
src/pipeline/cell_NN.py        -> mengganti sel kode NN template Pipeline   (19 file: 01,04,07,10,12,15,18,20,26,28,30,33,35,37,41,43,46,48,50)
src/streamlit/cell_NN.py       -> mengganti sel kode NN template Streamlit  (10 file: 02,03,06,07,09,11,13,16,18,21)
src/exploration/insert_*.py|md -> sel tambahan khusus notebook eksplorasi (tidak dikumpulkan)
src/observations/obs_*.md      -> kerangka observasi; diisi SETELAH run final lalu disuntik dengan fill_markdown.py
```

```bash
# notebook final (Pipeline)
python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb \
  --cells src/pipeline --out submission/Pipeline_submission_BFGAI_<Nama>.ipynb --strict
# notebook eksplorasi = final + overlay
python scripts/build_notebook.py --template templates/Template_Pipeline_submission_BFGAI_Nama-siswa.ipynb \
  --cells src/pipeline --overlay src/exploration --out runs/exploration/Exploration_BFGAI.ipynb --strict
# notebook Streamlit
python scripts/build_notebook.py --template templates/Template_Streamlit_submission_BFGAI_Nama-siswa.ipynb \
  --cells src/streamlit --out submission/Streamlit_submission_BFGAI_<Nama>.ipynb --strict
```

`build_notebook.py` menolak: mengganti sel markdown template (kecuali `--allow-md`), salah tipe sel, sisa `________` di sel kode. Metadata Colab (GPU T4) dipertahankan.

Verifikasi sebelum handoff (wajib, semuanya harus hijau):
```bash
python -m pytest -q tests                                   # 29 test: dry-run kedua notebook + AppTest Streamlit + skrip
python scripts/validate_notebook.py <nb> --kind pipeline|streamlit --stage pre --template <template>
python tests/run_notebook_with_fakes.py <nb_pipeline>       # dry-run manual (opsional, sudah dicakup pytest)
python scripts/count_clip_tokens.py "<prompt>" ...          # tiap prompt ≤ 75 token
```

## 3. Spesifikasi notebook Pipeline (sel template → isi)

Konvensi: setiap sel menaruh **konstanta yang bisa di-tuning di bagian atas** (huruf besar) dengan komentar `TODO(agent)`; nilai final dicatat di `docs/DECISIONS.md`. Variabel lintas sel (kontrak) dicetak tebal.

| Sel | Isi | Kontrak output (dipakai sel lain) |
|---|---|---|
| 1 | `pip install` versi terkunci; import; `DEVICE`, `DTYPE`; model ID; helper `make_generator`, `warn_if_nsfw`, `save_image`, `show_images`, `overlay_mask`, `flush_gpu`; cetak blok `=== LIBRARY VERSIONS ===` | **`BASE_MODEL_ID`, `INPAINT_MODEL_ID`, `SEG_MODEL_ID`, `FP16_KWARGS`** |
| 4 | `pipe = StableDiffusionPipeline.from_pretrained(BASE_MODEL_ID, torch_dtype=fp16, variant="fp16")`; simpan `ORIGINAL_SCHEDULER`; `count_prompt_tokens()` | **`pipe`**, **`ORIGINAL_SCHEDULER`** |
| 7 | `SEED=222`, `NEGATIVE_PROMPT` (persis rubrik), `PROMPT` (≤75 token, assert); `generate_simple_image(prompt, negative_prompt, seed)` → default pipeline (50 steps, CFG 7.5) | **`simple_image`**, **`PROMPT`** |
| 10 | `generate_advanced_image(prompt, negative_prompt, seed, guidance_scale, num_inference_steps)`; tampil berdampingan dgn simple | **`advanced_image`**, `ADV_*` |
| 12 | `CFG_VALUES=[2.0, 7.5, 16.0]`, steps dikunci; judul "CFG Scale: X" | `cfg_images` |
| 15 | `STEP_VALUES=[5,10,15,30,50]`, CFG dikunci; judul "Inference Step: N" + waktu | `step_images` |
| 18 | `generate_batch_images(...)` dgn `num_images_per_prompt=4` → grid 2×2 "Image 1..4" | `batch_images` |
| 20 | `load_scheduler(pipe, scheduler_name)` membuat scheduler dari **config scheduler asli** (`pipe._base_scheduler_config`), DPM++ = `algorithm_type="dpmsolver++", use_karras_sigmas=True`; bandingkan 3 scheduler × [15, 30] steps; **pulihkan** `ORIGINAL_SCHEDULER` di akhir | `scheduler_images` |
| 26 | `inpaint_pipe = StableDiffusionInpaintPipeline.from_pretrained(INPAINT_MODEL_ID, …)` | **`inpaint_pipe`** |
| 28 | `BASE_IMAGE = advanced_image`; `create_manual_mask(size, box, shape)`; `MASK_TRIALS` (≥3 percobaan + catatan hasil); overlay | **`manual_mask`**, `trial_masks` |
| 30 | `inpaint_engine(image, mask, prompt, negative_prompt, seed=9, num_inference_steps=50, guidance_scale=7.5, strength=1.0, preserve_unmasked=True)`; jalankan untuk tiap percobaan (bukti trial & error); hasil final | **`inpainted_manual`** |
| 33 | CLIPSeg processor + model | `seg_processor`, `seg_model` |
| 35 | `segment_mask(image, text_query, threshold, dilate, relative=True)` → (mask, heatmap, skor puncak); bandingkan beberapa kueri; pilih `SEG_TARGET` | **`auto_mask`** |
| 37 | `inpaint_engine(inpainted_manual, auto_mask, AUTO_INPAINT_PROMPT, seed=9)` | **`inpainted_auto`** |
| 41 | `expand_canvas(image, left, top, right, bottom, overlap, fill)` + `prepare_outpainting(image, direction, expand_pixels, overlap, fill)`; demo 4 arah; kanvas kanan +256 | `outpaint_canvas`, `outpaint_mask` |
| 43 | outpainting via `inpaint_engine` (prompt + bendera, negative anti-frame) | **`outpainted`** (768×512) |
| 46 | `prepare_zoom_out(image, expand_pixels=128, overlap, fill, max_side=1024)` (memanggil `expand_canvas` ke 4 arah) | `zoom_canvas`, `zoom_mask` |
| 48 | zoom out via `inpaint_engine` (strength < 1, negative anti-frame) | **`zoomed`** (1024×768) |
| 50 | hapus `seg_model`, `inpaint_pipe`; `refiner_pipe = StableDiffusionImg2ImgPipeline.from_pretrained(BASE_MODEL_ID, …)`; `generate_with_refiner(...)`; before/after + crop detail + metrik ketajaman | `base_img`, `refined_img` |
| 13, 16, 21 | **markdown** observasi — diisi pasca-run dari `src/observations/obs_*.md` | – |

### 3.1 Detail algoritma penting

**Seed & reproducibility** — semua generasi memakai `make_generator(seed)` = `torch.Generator(device=DEVICE).manual_seed(seed)`. Batch memakai satu generator → 4 latent berbeda dari satu seed.

**`generate_simple_image`** sengaja *tidak* menerima/mengoper `guidance_scale`/`num_inference_steps` (rubrik: "standar"). Signature persis 3 parameter; `generate_advanced_image` persis 5 parameter (validator memberi WARN bila ada parameter ekstra).

**`inpaint_engine`** — wajib mengoper `height`/`width` (= ukuran input dibulatkan ke kelipatan 8). Tanpa itu diffusers memakai 512×512 sehingga kanvas 768×512 menjadi gepeng (contoh outpainting di rubrik terlihat gepeng karena hal ini). `preserve_unmasked=True` menempel kembali piksel asli di luar mask (mask di-blur 3 px) untuk mencegah pergeseran warna akibat VAE.

**Manual mask (trial & error)** — gunakan `k2_base_image_grid.png` (grid koordinat 64 px dari notebook eksplorasi) untuk memilih box. Target: ruang kosong di samping astronaut, di atas tanah, tidak menimpa astronaut/Bumi. Simpan 3 percobaan nyata beserta alasan yang **teramati** di `MASK_TRIALS`.

**CLIPSeg** — `processor(text=[q], images=[img], padding=True, return_tensors="pt")` → `logits` (ambil `[0]` bila 3 dimensi) → `sigmoid` → **normalisasi min-max per gambar** (`relative=True`) → resize bilinear ke ukuran gambar → threshold relatif (0.4–0.6) → `MaxFilter` (dilasi ~15 px). Skor puncak sigmoid ikut dikembalikan & dicetak sebagai indikator keyakinan.
Alasan (run A, 8 Des 2026): CLIPSeg dilatih pada foto; pada ilustrasi 2D kueri pendek ("the planet earth", "the astronaut") memberi logit negatif di semua piksel (puncak −3.75 → sigmoid 0.02) sehingga threshold absolut 0.3–0.5 = mask 0% untuk semua kueri. Direproduksi di CPU dengan transformers 4.57.1 **dan** 5.27.0 (logit identik → bukan regresi library; foto COCO "a cat" memberi +3.16). Kueri deskriptif sesuai tampilan memberi puncak > 0.9: "a blue planet" (Bumi, ±7%), "an astronaut in a white spacesuit" (±12%). Kueri bawaan: "a blue planet" (Bumi tetap ada untuk tahap berikutnya). Hindari "the brown moon"/"the sand dunes" (menutup tanah). Catatan lokal: transformers 5.27 mengaktifkan *hub kernels* secara default (`USE_HUB_KERNELS`); di Windows dengan Application Control paket `kernels` diblokir → debug lokal pakai `USE_HUB_KERNELS=NO`.

**Outpainting (`expand_canvas`)** — area baru diisi *prior* warna: `np.pad(mode="edge")` (perpanjangan piksel tepi) → Gaussian blur → noise σ≈10 → gambar asli ditempel persis. Mask putih = area baru **+ overlap 24 px** ke dalam gambar asli di sisi yang diperluas (sambungan dibuat ulang). Pilihan `fill`: `edge` (default), `reflect`, `blur` (cara template Streamlit), `gray`.

**Zoom out anti-bingkai** — penyebab efek bingkai: model "mengira" gambar tengah adalah foto/lukisan. Mitigasi berlapis: prior warna kontinu, overlap mask, **strength 0.9–0.95** (pada strength 1.0 latent awal = noise murni sehingga prior warna diabaikan; < 1 membuat prior ikut memandu komposisi), prompt mendeskripsikan seluruh adegan ("wide angle view of the vast moon surface …"), negative prompt `frame, border, picture frame, photo frame, canvas, vignette, window, panel, split screen, collage`, dan pemilihan seed dari eksplorasi. Resolusi dijaga ≤ 1024 (`max_side`).

**Refiner** — Stage 1 `pipe` (PNDM bawaan, 25 steps) → Stage 2 `refiner_pipe` img2img strength 0.3, 50 steps (≈15 langkah efektif), seed sama. Ditampilkan "Before (Base)" | "After (Refiner)" + crop area sama + *variance of Laplacian* sebagai indikator ketajaman (pendukung observasi, bukan klaim mutlak).

**Manajemen VRAM T4** — fp16 semua pipeline; progress bar dimatikan; sebelum refiner `del seg_model, inpaint_pipe` + `gc.collect()` + `torch.cuda.empty_cache()`; resolusi maksimum 1024.

## 4. Spesifikasi notebook Streamlit

Prinsip: **pakai interface template**, isi blank `________`, perubahan lain minimal & beralasan (komentar di kode).

| Sel | Isi | Perubahan vs template |
|---|---|---|
| 2 | `pip install` | versi dikunci (lihat §1); tambah `accelerate` |
| 3 | import pyngrok/subprocess | + cetak blok versi |
| 6 | `%%writefile logic.py` (loader + stub) | **model ID → `stable-diffusion-v1-5/*` + `variant="fp16"`** (runwayml 404) |
| 7 | `generate_image` Basic | isi blank: `torch.Generator(device=pipe.device).manual_seed(int(seed))`; `pipe(...).images[0]` |
| 9 | Skilled | `flush_memory`: `gc.collect()` + `torch.cuda.empty_cache()`; `set_scheduler`: `from_config(pipe.scheduler.config)` per nama (DPM++ = dpmsolver++ + Karras); `generate_image` batch `num_images_per_prompt` → `.images` |
| 11 | Advanced | `run_inpainting`: RGB/L, resize mask NEAREST, kelipatan 8, **oper height/width**, negative prompt anti-frame default, `strength`, composite piksel asli; `prepare_outpainting`: isi blank (`w,h`, `+2*expand`, `-= %8`, `mask.paste(inner_box, …)`) + **overlap 16 px** + batas `max_side=1024` |
| 13 | `%%writefile app.py` | (1) typo judul, (2) label tombol **"🧹 Clear Memory"**, (3) strength zoom out 1.0 → **0.95** |
| 16 | ngrok + jalankan Streamlit | token dari **Colab Secrets `NGROK_AUTHTOKEN`** (fallback `getpass`), `--server.headless true`, log ke `streamlit.log`, tunggu `/_stcore/health` |
| 18, 21 | `ngrok.connect(8501)` / `ngrok.kill()` | tidak berubah |

Fakta komponen yang sudah diverifikasi (jangan "diperbaiki" tanpa bukti):
- `streamlit_drawable_canvas==0.8.0` **tidak** memakai `streamlit.elements.image.image_to_url` (sumber error terkenal pada 0.9.x); background dikirim sebagai list RGBA via JSON. Bila tidak ada coretan, `st_canvas` mengembalikan kelas `CanvasResult` dengan `image_data=None` — sudah ditangani `app.py`.
- Server Streamlit 1.68 berbasis Starlette dan tetap melayani custom component v1.
- Tes `tests/test_streamlit_mock.py` menjalankan `app.py` sungguhan dengan `streamlit.testing.v1.AppTest` (model & canvas palsu): generate batch 4 + DPM++, Clear Memory, inpainting dari coretan, zoom out 768×768.
- Rencana cadangan bila canvas gagal tampil di Colab: (1) cek `streamlit.log`; (2) coba `pip install streamlit-drawable-canvas-fix` lalu ganti import; (3) pin streamlit ke versi lebih lama. Catat di DECISIONS.

## 5. Kontrak data lintas tahap (rantai gambar)

```
PROMPT + seed 222 ─► simple_image, advanced_image
advanced_image ─(mask manual, seed 9)─► inpainted_manual ─(mask CLIPSeg)─► inpainted_auto
inpainted_auto ─(prepare_outpainting 'right' +256)─► outpainted (768x512) ─(prepare_zoom_out +128/sisi)─► zoomed (1024x768)
REFINER_PROMPT ─► base_img ─(img2img strength 0.3)─► refined_img
```
Jika `inpainted_auto` merusak elemen kunci, set `OUTPAINT_SOURCE = inpainted_manual` (rubrik mengizinkan manual atau otomatis) dan catat alasannya.

## 6. Testing

| Tes | Cakupan |
|---|---|
| `tests/test_pipeline_mock.py` | build notebook final & eksplorasi lalu eksekusi semua sel dengan fakes; memastikan kwargs valid (daftar diambil dari signature diffusers 0.43), seed 222/9, batch=4, 3 scheduler tanpa reload, height/width di inpainting, ukuran 768×512 & 1024×768, refiner strength ≤ 0.4, file output tersimpan; geometri `prepare_outpainting` 4 arah |
| `tests/test_streamlit_mock.py` | `logic.py` hasil rakitan `%%writefile`: loader, scheduler, batch, flush, inpaint/outpaint; `AppTest` end-to-end `app.py` |
| `tests/test_scripts.py` | build/validate/fill_markdown/extract/requirements/package/tokenizer |

Tes **tidak** menilai kualitas gambar (fakes mengembalikan noise) → kualitas dinilai visual dari output Colab.
