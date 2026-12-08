# src/ — sumber kode notebook

- `pipeline/cell_NN.py` → mengganti sel kode NN template Pipeline. `streamlit/cell_NN.py` → template Streamlit.
- `exploration/insert_(after|before)_NN_<urut>_<slug>.(py|md)` → sel tambahan khusus notebook eksplorasi.
- `observations/obs_*.md` → kerangka observasi; isi `[ISI…]` setelah run final, lalu suntik dengan `scripts/fill_markdown.py`.
- File berawalan `_` atau `README*` diabaikan builder.
- Baris `!pip …` dan `%%writefile …` adalah magic IPython — sah di notebook; validator/test mengubahnya otomatis saat compile.
- Konstanta yang ditandai `TODO(agent)` dipilih dari hasil eksplorasi dan dicatat di `docs/DECISIONS.md`.
- Draf ini lulus `python -m pytest -q tests` (dry-run dengan model palsu). Kualitas gambar tetap harus dinilai dari run GPU.
