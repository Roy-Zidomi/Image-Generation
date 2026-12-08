# runs/ — tempat menaruh hasil dari Colab

| Folder | Isi yang diharapkan | Dari handoff |
|---|---|---|
| `exploration/` | `Exploration_BFGAI.ipynb` (dibuat agent), `exploration_outputs.zip` (dari Colab); run ulang → `exploration/run_B/` | A / B |
| `final/` | `Pipeline_executed.ipynb`, `Streamlit_executed.ipynb` (hasil **Download .ipynb** setelah dijalankan) + folder ekstrak output | C / D |
| `video/` | rekaman layar mentah (.mp4/.mov/.mkv) + `frames/` hasil ekstraksi agent | D |

Jangan mengedit notebook executed secara manual — agent mengisi observasi lewat `scripts/fill_markdown.py`.
