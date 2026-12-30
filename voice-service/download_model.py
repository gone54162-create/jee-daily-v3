from pathlib import Path
from urllib.request import urlretrieve

MODEL_DIR = Path(__file__).parent / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/medium"
FILES = ("en_US-amy-medium.onnx", "en_US-amy-medium.onnx.json")

for filename in FILES:
    destination = MODEL_DIR / filename
    if not destination.exists() or destination.stat().st_size == 0:
        url = f"{BASE}/{filename}?download=true"
        print(f"Downloading {filename}...")
        urlretrieve(url, destination)
        if destination.stat().st_size == 0:
            raise RuntimeError(f"Downloaded model file is empty: {filename}")
print("Piper voice model is ready.")
