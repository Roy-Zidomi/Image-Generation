# [EKSPLORASI] simpan log + semua output lalu unduh sebagai satu zip.
with open(os.path.join(EXPLORE_DIR, "exploration_log.json"), "w") as f:
    json.dump(EXPLORE_LOG, f, indent=1, default=str)
shutil.copytree(OUTPUT_DIR, os.path.join(EXPLORE_DIR, "outputs"), dirs_exist_ok=True)
archive = shutil.make_archive("exploration_outputs", "zip", EXPLORE_DIR)
print("ZIP siap:", archive)
try:
    from google.colab import files
    files.download(archive)
except Exception as e:  # bukan di Colab / popup diblokir
    print("Unduh manual 'exploration_outputs.zip' dari panel Files (kiri).", type(e).__name__)
