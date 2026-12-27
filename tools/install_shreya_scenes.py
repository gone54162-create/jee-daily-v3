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
    if not source.is_file() or source.stat().st_size < 2000:
        raise SystemExit(f"Missing or suspiciously small chapter background: {source}")
    with Image.open(source) as image:
        image.verify()
    with Image.open(source) as image:
        width, height = image.size
        if width < 250 or height < 450 or height / width < 1.5:
            raise SystemExit(f"Unexpected scene dimensions for {source.name}: {width}x{height}")
    # Upscale the stored portrait artwork without cropping; preserve the full composition.
    from PIL import ImageEnhance, ImageFilter
    with Image.open(source) as image:
        image = image.convert("RGB")
        out_width = 1080
        out_height = round(out_width * image.height / image.width)
        image = image.resize((out_width, out_height), Image.Resampling.LANCZOS)
        image = ImageEnhance.Sharpness(image).enhance(1.18)
        image = ImageEnhance.Contrast(image).enhance(1.025)
        target = res / f"cadence_scene_{index}.jpg"
        image.save(target, format="JPEG", quality=93, optimize=True, progressive=True)
    print(f"Installed {target.name} ({width}x{height} -> {out_width}x{out_height}, {target.stat().st_size} bytes)")
print("All five chapter backgrounds installed and validated.")
