#!/usr/bin/env python3
"""Build environment-only onboarding backdrops; Shreya is a separate Android PNG layer."""
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance
import runpy, shutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"android-project/app/src/main/res/drawable-nodpi"
ART=ROOT/"art/onboarding/backgrounds"
W,H=1080,2400

# Generates five clean environment paintings only. The source generator no longer composites sprites.
runpy.run_path(str(ROOT/"tools/generate_shreya_scenes.py"))

# User-supplied chapter environments replace the corresponding generated environments.
BACKGROUND_MAP={
    1: ART/"chapter_2_classroom.png",
    2: ART/"chapter_3_library.png",
    3: ART/"chapter_4_sunrise.png",
}
for chapter in range(5):
    source=BACKGROUND_MAP.get(chapter,OUT/f"cadence_scene_{chapter}.jpg")
    if not source.is_file():
        raise SystemExit(f"Missing approved chapter background: {source}")
    with Image.open(source) as image:
        original=image.convert("RGB")
        # Screen canvas is 9:20. Preserve the complete original artwork in its own ratio;
        # only a subdued blurred duplicate fills the extra vertical screen area.
        cover_scale=max(W/original.width,H/original.height)
        cover=original.resize((round(original.width*cover_scale),round(original.height*cover_scale)),Image.Resampling.LANCZOS)
        left=(cover.width-W)//2; top=(cover.height-H)//2
        backdrop=cover.crop((left,top,left+W,top+H)).filter(ImageFilter.GaussianBlur(38))
        backdrop=ImageEnhance.Brightness(backdrop).enhance(0.42)
        fit_scale=min(W/original.width,H/original.height)
        fitted=original.resize((round(original.width*fit_scale),round(original.height*fit_scale)),Image.Resampling.LANCZOS)
        canvas=backdrop.copy()
        canvas.paste(fitted,((W-fitted.width)//2,(H-fitted.height)//2))
        canvas.save(OUT/f"cadence_scene_{chapter}.jpg","JPEG",quality=97,subsampling=0,optimize=True)
    print(f"PASS clean chapter background {chapter+1}: {source.name}")

# Map the 17 question screens to five stable environment backgrounds.
chapters=[0 if i<=3 else 1 if i<=7 else 2 if i<=10 else 3 if i<=13 else 4 for i in range(17)]
for step,chapter in enumerate(chapters):
    source=OUT/f"cadence_scene_{chapter}.jpg"
    target=OUT/f"cadence_scene_step_{step}.jpg"
    if not source.is_file() or source.stat().st_size<5000:
        raise SystemExit(f"Missing clean chapter environment: {source}")
    with Image.open(source) as image:
        image.verify()
    shutil.copyfile(source,target)
    with Image.open(target) as image:
        if image.size!=(W,H): raise SystemExit(f"Wrong scene dimensions: {target} {image.size}")
        image.verify()
    print(f"PASS question backdrop {step+1}/17: chapter {chapter+1}, {target.stat().st_size} bytes")
print("PASS: 17 environment-only backgrounds; Shreya is not baked into any JPG.")
