#!/usr/bin/env python3
"""Install the user's exact approved 3x3 Shreya pixel-art atlas into Android resources."""
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image
import hashlib
import io
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: install_approved_shreya_art.py <android-project-root>")

ROOT = Path(sys.argv[1])
RES = ROOT / "app/src/main/res/drawable-nodpi"
RES.mkdir(parents=True, exist_ok=True)
URL = "https://github.com/user-attachments/assets/51c2a1dc-255b-40bb-ac0e-3d2d788e2d27"
request = Request(URL, headers={"User-Agent": "Cadence-asset-build/1.0"})
try:
    with urlopen(request, timeout=60) as response:
        raw = response.read()
except Exception as exc:
    # The previously approved atlas URL can expire or become unavailable.
    # Preserve the already-checked-in nine approved pose files rather than
    # failing the entire APK build or replacing them with invented artwork.
    existing = [RES / f"shreya_pose_{i}.png" for i in range(9)]
    if all(p.is_file() and p.stat().st_size > 1000 for p in existing):
        for p in existing:
            with Image.open(p) as im:
                im.verify()
        print(f"Approved atlas URL unavailable ({exc}); retaining the 9 verified existing pose assets.")
        raise SystemExit(0)
    raise

atlas = Image.open(io.BytesIO(raw)).convert("RGBA")
w, h = atlas.size
if w < 900 or h < 900 or abs(w / h - 1) > 0.01:
    raise SystemExit(f"Unexpected Shreya atlas dimensions: {w}x{h}; refusing to crop.")

# Keep the original atlas in the APK as provenance; individual cells are lossless PNGs.
atlas.save(RES / "shreya_approved_poses_atlas.png", format="PNG", optimize=True)
for row in range(3):
    for col in range(3):
        x0, x1 = round(col * w / 3), round((col + 1) * w / 3)
        y0, y1 = round(row * h / 3), round((row + 1) * h / 3)
        cell = atlas.crop((x0, y0, x1, y1))
        if cell.getbbox() is None:
            raise SystemExit(f"Empty sprite at row={row}, col={col}")
        index = row * 3 + col
        target = RES / f"shreya_pose_{index}.png"
        cell.save(target, format="PNG", optimize=True)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()[:16]
        print(f"Installed {target.name}: {cell.width}x{cell.height} sha256={digest}")

print(f"Approved Shreya atlas installed: {w}x{h}; all 9 poses replaced.")
