# 🔬 NOTEBOOK EKSPLORASI — BUKAN UNTUK SUBMISSION

Notebook ini = notebook Pipeline final **+ sel eksplorasi** (prompt, mask, seed, strength). Tujuannya:
1. Menguji seluruh kode di GPU Colab (integration test) sebelum run final.
2. Menghasilkan *contact sheet* agar agent bisa memilih parameter terbaik secara visual.

**Cara pakai:** Runtime → Change runtime type → **T4 GPU** → Runtime → **Run all**.
Di akhir, file `exploration_outputs.zip` otomatis terunduh (atau ambil dari panel *Files*).
Taruh zip itu di folder kit: `runs/exploration/` lalu beri tahu agent.
