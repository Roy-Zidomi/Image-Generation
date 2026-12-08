from pyngrok import ngrok
import subprocess

import importlib.metadata as md
print("=== LIBRARY VERSIONS ===")
for _pkg in ["torch", "torchvision", "diffusers", "transformers", "accelerate", "safetensors", "huggingface_hub",
             "Pillow", "numpy", "streamlit", "streamlit-drawable-canvas", "pyngrok"]:
    try:
        print(f"{_pkg}=={md.version(_pkg)}")
    except md.PackageNotFoundError:
        print(f"# {_pkg} not installed")
print("=== END ===")
