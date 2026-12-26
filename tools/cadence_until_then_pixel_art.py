from pathlib import Path
from PIL import Image
import re

# Re-render the approved Shreya pose atlas as nuanced pixel art.
# This deliberately preserves a broad colour range; it is NOT monochrome or 1-bit.
root = Path("app/src/main/res/drawable-nodpi")
files = [root / f"shreya_pose_{i}.png" for i in range(9)]
missing = [str(p) for p in files if not p.exists()]
if missing:
    raise SystemExit("Shreya pose assets missing: " + ", ".join(missing))

for path in files:
    original = Image.open(path).convert("RGBA")
    if original.width < 128 or original.height < 128:
        raise SystemExit(f"Unexpectedly small Shreya source pose: {path}")

    alpha = original.getchannel("A")
    # A restrained 0.72x working resolution creates readable pixel clusters
    # while retaining the original silhouette, face and expressive details.
    reduced_size = (max(1, round(original.width * 0.72)),
                    max(1, round(original.height * 0.72)))
    rgb = original.convert("RGB").resize(reduced_size, Image.Resampling.LANCZOS)
    # Keep 160 colours so hair, skin, highlights and shadow ramps survive.
    rgb = rgb.quantize(colors=160, method=Image.Quantize.MEDIANCUT,
                       dither=Image.Dither.NONE).convert("RGB")
    rgb = rgb.resize(original.size, Image.Resampling.NEAREST)
    alpha = alpha.resize(original.size, Image.Resampling.NEAREST)
    rendered = rgb.convert("RGBA")
    rendered.putalpha(alpha)
    rendered.save(path, optimize=True)

    check = Image.open(path).convert("RGBA")
    visible = check.getchannel("A").getbbox()
    colours = len(check.convert("RGB").getcolors(maxcolors=1_000_000) or [])
    if visible is None or colours < 48:
        raise SystemExit(f"Pixel-art palette/alpha validation failed for {path}: {colours} colours")
    print(f"{path.name}: {check.size[0]}x{check.size[1]}, {colours} RGB colours, alpha retained")

# Keep this installable build distinct from the previous broken first-launch APK.
gradle = Path("app/build.gradle")
text = gradle.read_text()
text, code_count = re.subn(r"versionCode\\s+\\d+", "versionCode 60", text, count=1)
text, name_count = re.subn(r"versionName\\s+(['\"])[^'\"]+\\1", "versionName '1.60'", text, count=1)
if code_count != 1 or name_count != 1:
    raise SystemExit("Could not set Cadence 1.60 install version")
gradle.write_text(text)
print("Shreya pixel-art treatment verified: multi-colour palette, crisp pixel clusters, preserved transparency.")
