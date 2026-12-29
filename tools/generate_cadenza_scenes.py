#!/usr/bin/env python3
"""Build four full-colour environment-only chapter backdrops; Shreya remains a separate PNG layer."""
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance
import shutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"android-project/app/src/main/res/drawable-nodpi"
ART=ROOT/"art/onboarding/backgrounds"
W,H=1080,2400

BACKGROUND_MAP={
    0: ART/"chapter_1_bedroom.png",
    1: ART/"chapter_2_classroom.png",
    2: ART/"chapter_3_library.png",
    3: ART/"chapter_4_sunrise.png",
}
OUT.mkdir(parents=True,exist_ok=True)
for chapter,source in BACKGROUND_MAP.items():
    if not source.is_file():
        raise SystemExit(f"Missing approved chapter background: {source}")
    with Image.open(source) as image:
        original=image.convert("RGB")
        # Preserve the complete original portrait illustration; use a subdued blurred
        # extension only to fill the 9:20 device canvas without cropping the artwork.
        cover_scale=max(W/original.width,H/original.height)
        cover=original.resize((round(original.width*cover_scale),round(original.height*cover_scale)),Image.Resampling.LANCZOS)
        left=(cover.width-W)//2; top=(cover.height-H)//2
        backdrop=cover.crop((left,top,left+W,top+H)).filter(ImageFilter.GaussianBlur(38))
        backdrop=ImageEnhance.Brightness(backdrop).enhance(0.42)
        fit_scale=min(W/original.width,H/original.height)
        fitted=original.resize((round(original.width*fit_scale),round(original.height*fit_scale)),Image.Resampling.LANCZOS)
        canvas=backdrop.copy()
        canvas.paste(fitted,((W-fitted.width)//2,(H-fitted.height)//2))
        target=OUT/f"cadence_scene_{chapter}.jpg"
        canvas.save(target,"JPEG",quality=97,subsampling=0,optimize=True)
        with Image.open(target) as check:
            assert check.size==(W,H)
            check.verify()
    print(f"PASS chapter {chapter+1}: {source.name}")

# Sixteen QA screens: four consecutive questions per chapter.
chapters=[0 if i<4 else 1 if i<8 else 2 if i<12 else 3 for i in range(16)]
for step,chapter in enumerate(chapters):
    source=OUT/f"cadence_scene_{chapter}.jpg"
    target=OUT/f"cadence_scene_step_{step}.jpg"
    shutil.copyfile(source,target)
    with Image.open(target) as check:
        assert check.size==(W,H)
        check.verify()
    print(f"PASS QA background {step+1}/16: chapter {chapter+1}")
print("PASS: four chapter backgrounds; Shreya is not baked into any environment image.")
