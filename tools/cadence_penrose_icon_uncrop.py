from pathlib import Path
import base64
from io import BytesIO
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"tools"/"cadence_penrose_icon.jpg.b64"
RES=Path("app/src/main/res")
if not SOURCE.exists(): raise SystemExit("approved Penrose source missing")
original=Image.open(BytesIO(base64.b64decode(SOURCE.read_text().strip(),validate=True))).convert("RGB")
if original.width<128 or original.height<128: raise SystemExit("Penrose source unexpectedly small")

# Preserve the entire source composition: contain, never crop.
art=ImageOps.contain(original,(620,620),method=Image.Resampling.LANCZOS)
art=ImageEnhance.Contrast(art).enhance(1.06)
art=ImageEnhance.Color(art).enhance(1.05)
art=ImageEnhance.Sharpness(art).enhance(1.25)
art=art.filter(ImageFilter.UnsharpMask(radius=1.6,percent=100,threshold=3))
canvas=Image.new("RGB",(768,768),(8,6,14))
aura=Image.new("RGBA",(768,768),(0,0,0,0))
d=ImageDraw.Draw(aura);d.ellipse((120,120,648,648),fill=(115,55,170,52))
aura=aura.filter(ImageFilter.GaussianBlur(72))
canvas=Image.alpha_composite(canvas.convert("RGBA"),aura)
canvas.alpha_composite(art.convert("RGBA"),((768-art.width)//2,(768-art.height)//2))
finished=canvas.convert("RGB")
sizes={"mipmap-mdpi":48,"mipmap-hdpi":72,"mipmap-xhdpi":96,"mipmap-xxhdpi":144,"mipmap-xxxhdpi":192}
count=0
for folder,size in sizes.items():
    target=RES/folder/"cadence_launcher.jpg"
    target.parent.mkdir(parents=True,exist_ok=True)
    finished.resize((size,size),Image.Resampling.LANCZOS).save(target,"JPEG",quality=96,optimize=True)
    count+=1
print(f"PASS: installed full uncropped Penrose artwork with safe inset in {count} launcher densities.")
