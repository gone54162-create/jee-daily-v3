#!/usr/bin/env python3
"""Polish the supplied Penrose reference and install it as Cadence's launcher icon.

The source is the already-approved 300px Penrose reference stored in
 tools/cadence_penrose_icon.jpg.b64. This does not generate a replacement logo:
it sharpens the supplied artwork, adds restrained purple atmosphere and a
soft offset shadow, then installs the result into Android launcher resources.
"""
from pathlib import Path
import base64
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path("android-project")
SOURCE = ROOT / "tools" / "cadence_penrose_icon.jpg.b64"
if not SOURCE.exists():
    raise SystemExit(f"Missing approved Penrose reference: {SOURCE}")
raw = base64.b64decode(SOURCE.read_text().strip(), validate=True)
from io import BytesIO
original = Image.open(BytesIO(raw)).convert("RGB")
if original.width < 128 or original.height < 128:
    raise SystemExit("Penrose reference is unexpectedly small")

# Preserve the actual approved composition; improve local contrast and edge
# definition before adding a restrained purple aura behind the existing art.
art = ImageOps.fit(original, (768, 768), method=Image.Resampling.LANCZOS)
art = ImageEnhance.Contrast(art).enhance(1.075)
art = ImageEnhance.Color(art).enhance(1.06)
art = ImageEnhance.Sharpness(art).enhance(1.35)
art = art.filter(ImageFilter.UnsharpMask(radius=2.0, percent=125, threshold=3))

# A subtle dark-violet atmosphere and a soft offset silhouette-like shadow
# are layered behind the source image, never replacing its Penrose geometry.
base = Image.new("RGBA", (768, 768), (9, 6, 16, 255))
aura = Image.new("RGBA", (768, 768), (0, 0, 0, 0))
from PIL import ImageDraw
draw = ImageDraw.Draw(aura)
draw.ellipse((105, 105, 663, 663), fill=(112, 42, 174, 68))
aura = aura.filter(ImageFilter.GaussianBlur(78))
base = Image.alpha_composite(base, aura)

# Derive a restrained shadow from the source's luminance so the original
# artwork remains intact while gaining separation from the dark backdrop.
gray = ImageOps.grayscale(art)
mask = gray.point(lambda v: 0 if v < 24 else min(150, max(0, int((v-24)*0.72))))
shadow = Image.new("RGBA", art.size, (3, 0, 8, 0))
shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(17)))
base.alpha_composite(shadow, (10, 17))

# The supplied image itself remains the hero artwork; the aura is deliberately
# restrained so the icon still reads clearly at Android launcher size.
base.alpha_composite(art.convert("RGBA"), (0, 0))
finished = base.convert("RGB")
finished = ImageEnhance.Brightness(finished).enhance(1.015)

res = PROJECT / "app" / "src" / "main" / "res"
if not res.exists():
    raise SystemExit(f"Android res directory not found: {res}")
# Create standard density launcher assets even when this project defines
# its launcher exclusively through adaptive XML resources.
targets = []
density_sizes = {
    "mipmap-mdpi": 48, "mipmap-hdpi": 72, "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144, "mipmap-xxxhdpi": 192,
}
for folder_name, size in density_sizes.items():
    folder = res / folder_name
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("ic_launcher.png", "ic_launcher_round.png"):
        target = folder / name
        finished.resize((size, size), Image.Resampling.LANCZOS).save(target, "PNG", optimize=True)
        print(f"Created {target}")
        targets.append(target)

# Update adaptive foreground if this project supplies one as a raster image.
for folder in res.glob("drawable*"):
    target = folder / "ic_launcher_foreground.png"
    if target.exists():
        canvas = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
        art_fit = ImageOps.contain(finished, (330, 330), method=Image.Resampling.LANCZOS).convert("RGBA")
        canvas.alpha_composite(art_fit, ((432-art_fit.width)//2, (432-art_fit.height)//2))
        canvas.save(target, "PNG", optimize=True)
        print(f"Updated {target}")
        targets.append(target)
if not targets:
    raise SystemExit("Failed to create launcher PNG assets.")
print(f"Installed polished approved Penrose icon into {len(targets)} launcher resources.")
