#!/usr/bin/env python3
"""Install the five authored portrait scene backgrounds into Android drawable resources."""
from pathlib import Path
from PIL import Image
import shutil
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: install_shreya_scenes.py <android-project-root>")

repo = Path(__file__).resolve().parent / "assets" / "shreya_cinematic"
res = Path(sys.argv[1]) / "app/src/main/res/drawable-nodpi"
res.mkdir(parents=True, exist_ok=True)

for index in range(5):
    source = repo / f"scene_{index}.jpg"
    if not source.is_file() or source.stat().st_size < 50000:
        raise SystemExit(f"Missing or suspiciously small chapter background: {source}")
    with Image.open(source) as image:
        image.verify()
    with Image.open(source) as image:
        width, height = image.size
        if width < 700 or height < 1200 or height / width < 1.5:
            raise SystemExit(f"Unexpected scene dimensions for {source.name}: {width}x{height}")
    target = res / f"cadence_scene_{index}.jpg"
    shutil.copyfile(source, target)
    print(f"Installed {target.name} ({width}x{height}, {target.stat().st_size} bytes)")
print("All five chapter backgrounds installed and validated.")
