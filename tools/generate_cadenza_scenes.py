#!/usr/bin/env python3
"""Compose consistent Cadenza onboarding scenes from the five authored environments."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import runpy

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"android-project/app/src/main/res/drawable-nodpi"
W,H=1080,2400
runpy.run_path(str(ROOT/"tools/generate_shreya_scenes.py"))

# Replace the generated chapter environments with the approved uploaded backgrounds.
# Chapter 1 keeps the existing bedroom scene; the uploaded files supply the remaining locations.
ART=ROOT/"art/onboarding/backgrounds"
BACKGROUND_MAP={
    1: ART/"chapter_2_classroom.png",
    2: ART/"chapter_3_library.png",
    3: ART/"chapter_4_sunrise.png",
    # Chapter 4 retains its own generated sunset environment.
}
for chapter, source in BACKGROUND_MAP.items():
    if not source.is_file():
        raise SystemExit(f"Missing uploaded onboarding background: {source}")
    with Image.open(source) as original:
        original=original.convert("RGB")
        # Preserve the complete authored composition. Fill the portrait canvas
        # with a softly blurred, darkened copy; fit the full artwork above it.
        scale=max(W/original.width,H/original.height)
        cover=original.resize((round(original.width*scale),round(original.height*scale)),Image.Resampling.LANCZOS)
        left=(cover.width-W)//2
        top=(cover.height-H)//2
        backdrop=cover.crop((left,top,left+W,top+H)).filter(ImageFilter.GaussianBlur(34))
        backdrop=ImageEnhance.Brightness(backdrop).enhance(0.48)
        fit_scale=min(W/original.width,H/original.height)
        fitted=original.resize((round(original.width*fit_scale),round(original.height*fit_scale)),Image.Resampling.LANCZOS)
        x=(W-fitted.width)//2
        y=(H-fitted.height)//2
        canvas=backdrop.copy()
        canvas.paste(fitted,(x,y))
        canvas.save(OUT/f"cadence_scene_{chapter}.jpg","JPEG",quality=97,subsampling=0,optimize=True)
    print(f"PASS uploaded chapter background {chapter}: {source.name}")


POSES=[0,3,1,2,4,7,5,6,2,1,7,5,4,8,3,6,8]
MOODS=["welcome","wave","curious","thoughtful","explaining","concerned","guiding","questioning","pointing","listening","reflective","planning","encouraging","celebrating","playful","determined","triumphant"]
CHAPTERS=[0 if i<=3 else 1 if i<=7 else 2 if i<=10 else 3 if i<=13 else 4 for i in range(17)]
CENTERS=[690,735,350,760,335,690,760,360,700,350,730,340,740,360,710,365,700]
GROUNDS=[1625,1638,1613,1631,1625,1650,1625,1638,1625,1650,1631,1638,1625,1644,1625,1638,1625]
HEIGHTS=[700,713,688,700,688,725,713,688,725,713,688,738,725,750,700,725,750]
# Small camera reframes only: the location, perspective and lighting stay coherent
# throughout each chapter rather than changing through random geometric overlays.
# Preserve the entire authored composition; no second-stage zoom or pan crop.
ZOOMS=[1.00]*17
X_OFFSETS=[0]*17

def frame_scene(image, zoom, x_offset):
    if zoom <= 1.001 and x_offset == 0:
        return image.copy()
    cw=max(1,round(W/zoom)); ch=max(1,round(H/zoom))
    cx=W//2+x_offset
    left=max(0,min(W-cw,cx-cw//2))
    top=max(0,min(H-ch,(H-ch)//2))
    return image.crop((left,top,left+cw,top+ch)).resize((W,H),Image.Resampling.LANCZOS)

def add_expression(sprite, full_size, crop_box, mood):
    fw,fh=full_size; l,t,_,_=crop_box
    sx=sprite.width/fw; sy=sprite.height/fh
    d=ImageDraw.Draw(sprite)
    specs={
      "welcome":(0,-5,0,-5),"wave":(-2,-2,2,-2),"curious":(-8,4,4,-2),
      "thoughtful":(3,8,-5,3),"explaining":(-3,0,-3,0),"concerned":(8,-2,-8,5),
      "guiding":(-2,0,4,-2),"questioning":(-9,7,7,-1),"pointing":(-4,0,1,-2),
      "listening":(5,5,5,5),"reflective":(7,4,-2,6),"planning":(1,2,1,2),
      "encouraging":(-5,-1,-5,-1),"celebrating":(-9,-6,-9,-6),"playful":(-7,6,8,-3),
      "determined":(8,-5,8,-5),"triumphant":(-8,-5,-8,-5)}
    a,b,c,e=specs[mood]
    def pt(x,y): return (int((x*fw/185-l)*sx),int((y*fh/192-t)*sy))
    d.line([pt(68,55+a),pt(78,49+a+b),pt(89,54+a)],fill=(65,36,91,225),width=max(2,int(sprite.width/185*2.2)))
    d.line([pt(103,54+c),pt(114,47+c+e),pt(124,53+c)],fill=(65,36,91,225),width=max(2,int(sprite.width/185*2.2)))
    if mood in ("celebrating","triumphant","welcome"):
        for x in (73,108):
            p1=pt(x,62);p2=pt(x+8,70)
            d.ellipse((p1[0],p1[1],p2[0],p2[1]),fill=(242,206,225,150))
    return sprite

for i in range(17):
    chapter=CHAPTERS[i]
    base=Image.open(OUT/f"cadence_scene_{chapter}.jpg").convert("RGB")
    # Normalize the five base environments to the 9:20 phone canvas without cropping
    # the authored image: blurred cover fills the screen; the full scene stays centered.
    if base.size != (W,H):
        original=base
        cover_scale=max(W/original.width,H/original.height)
        cover=original.resize((round(original.width*cover_scale),round(original.height*cover_scale)),Image.Resampling.LANCZOS)
        left=(cover.width-W)//2; top=(cover.height-H)//2
        backdrop=cover.crop((left,top,left+W,top+H)).filter(ImageFilter.GaussianBlur(34))
        backdrop=ImageEnhance.Brightness(backdrop).enhance(0.48)
        fit_scale=min(W/original.width,H/original.height)
        fitted=original.resize((round(original.width*fit_scale),round(original.height*fit_scale)),Image.Resampling.LANCZOS)
        canvas=backdrop.copy()
        canvas.paste(fitted,((W-fitted.width)//2,(H-fitted.height)//2))
        base=canvas
    base=frame_scene(base,ZOOMS[i],X_OFFSETS[i]).convert("RGBA")

    sprite_path=OUT/f"shreya_pose_{POSES[i]}.png"
    original=Image.open(sprite_path).convert("RGBA")
    full_size=original.size
    bbox=original.getchannel("A").getbbox()
    if not bbox:
        raise SystemExit(f"Empty Cadenza sprite for question {i+1}")
    sprite=original.crop(bbox)
    target_h=HEIGHTS[i]
    target_w=max(1,round(sprite.width*target_h/sprite.height))
    sprite=sprite.resize((target_w,target_h),Image.Resampling.NEAREST)
    sprite=add_expression(sprite,full_size,bbox,MOODS[i])

    cx=CENTERS[i]; gy=GROUNDS[i]
    left=max(0,min(W-target_w,cx-target_w//2))
    warm_scene=chapter in (0,4)
    light_rgb=(244,177,132) if warm_scene else (154,151,220)

    # Soft local bounce light behind the character, not over the whole scene.
    bounce=Image.new("RGBA",(W,H),(0,0,0,0))
    bd=ImageDraw.Draw(bounce)
    bd.ellipse((left-target_w*.30,gy-target_h*.92,left+target_w*1.28,gy+target_h*.10),
               fill=(*light_rgb,34))
    bounce=bounce.filter(ImageFilter.GaussianBlur(max(24,target_h//7)))
    base=Image.alpha_composite(base,bounce)

    # Grounded contact shadow, kept beneath the feet.
    shadow=Image.new("RGBA",(W,H),(0,0,0,0))
    sd=ImageDraw.Draw(shadow)
    sd.ellipse((left+target_w*.12,gy-13,left+target_w*.90,gy+15),fill=(5,3,12,175))
    shadow=shadow.filter(ImageFilter.GaussianBlur(8))
    base=Image.alpha_composite(base,shadow)

    # Crucial: tint opacity follows the sprite alpha, so transparent pixels
    # remain transparent and cannot create a rectangular patch behind Cadenza.
    alpha=sprite.getchannel("A")
    tint=Image.new("RGBA",sprite.size,(*light_rgb,0))
    tint.putalpha(alpha.point(lambda a:int(a*.075)))
    sprite=Image.alpha_composite(sprite,tint)

    # Restrained rim light from the silhouette edge only.
    alpha=sprite.getchannel("A")
    expanded=alpha.filter(ImageFilter.MaxFilter(9))
    edge=Image.eval(expanded,lambda v:max(0,v-110))
    rim=Image.new("RGBA",sprite.size,(*light_rgb,0))
    rim.putalpha(edge.point(lambda v:int(v*.24)))
    sprite=Image.alpha_composite(sprite,rim)

    base.alpha_composite(sprite,(left,gy-target_h))
    target=OUT/f"cadence_scene_step_{i}.jpg"
    base.convert("RGB").save(target,"JPEG",quality=97,subsampling=0,optimize=True)
    with Image.open(target) as check:
        if check.size!=(W,H) or check.mode!="RGB":
            raise SystemExit(f"Invalid Cadenza scene: {target} {check.size} {check.mode}")
        check.verify()
    print(f"PASS {target.name}: chapter={chapter}, mood={MOODS[i]}, pose={POSES[i]}, bytes={target.stat().st_size}")
print("PASS: 17 coherent Cadenza scenes generated without synthetic geometric overlays.")
