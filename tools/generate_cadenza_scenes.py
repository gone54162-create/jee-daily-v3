#!/usr/bin/env python3
"""Build 17 distinct Cadenza onboarding scene composites from the approved full-colour atlas."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import runpy, random, math

ROOT=Path(__file__).resolve().parents[1]
# Reuse the authored five environments and approved sprite crops, then replace
# the old repeated composites with per-question compositions.
runpy.run_path(str(ROOT/"tools/generate_shreya_scenes.py"))
OUT=ROOT/"android-project/app/src/main/res/drawable-nodpi"
W,H=1080,1920
rng=random.Random(20261228)

POSES=[0,3,1,2,4,7,5,6,2,1,7,5,4,8,3,6,8]
FLIPS=[False,False,True,False,True,False,True,False,True,False,True,False,True,False,True,False,False]
MOODS=["welcome","wave","curious","thoughtful","explaining","concerned","guiding","questioning","pointing","listening","reflective","planning","encouraging","celebrating","playful","determined","triumphant"]
CHAPTERS=[0 if i<=3 else 1 if i<=7 else 2 if i<=10 else 3 if i<=13 else 4 for i in range(17)]
CENTERS=[690,735,350,760,335,690,760,360,700,350,730,340,740,360,710,365,700]
GROUNDS=[1515,1530,1500,1520,1510,1540,1510,1530,1510,1540,1520,1530,1510,1535,1510,1530,1510]
HEIGHTS=[410,420,400,415,405,425,415,405,420,410,400,425,415,430,410,420,430]

# Tiny pixel-art props that alter the foreground composition at every question.
def prop(d, i):
    x=90+(i*137)%820
    y=960+(i*83)%330
    ink=(28,22,43,235); edge=(174,132,160,210); glow=(204,164,238,190)
    kind=i%17
    if kind==0: # clock
        d.rectangle((x,y+18,x+76,y+80),fill=ink,outline=edge,width=5);d.ellipse((x+18,y,x+58,y+40),fill=(220,190,163,230),outline=edge,width=4);d.line((x+38,y+20,x+38,y+7),fill=ink,width=3)
    elif kind==1: # notebook
        d.polygon([(x,y+10),(x+90,y),(x+104,y+82),(x+12,y+94)],fill=(219,202,177,230),outline=edge); 
        for k in range(4): d.line((x+20,y+28+k*14,x+78,y+20+k*14),fill=(104,88,104,210),width=3)
    elif kind==2: # rain-lit window accent
        for k in range(7): d.line((x+k*12,y,x+k*12-15,y+90),fill=(154,185,221,120),width=3)
    elif kind==3: # sticky notes
        for k in range(3): d.rectangle((x+k*34,y+(k%2)*18,x+28+k*34,y+48+(k%2)*18),fill=[(218,184,147,220),(155,171,202,220),(199,155,178,220)][k],outline=edge,width=2)
    elif kind==4: # book stack
        for k in range(3): d.polygon([(x+k*7,y+k*24),(x+96+k*7,y+k*24-8),(x+102+k*7,y+15+k*24),(x+6+k*7,y+24+k*24)],fill=[(92,65,91,245),(65,78,111,245),(133,82,83,245)][k],outline=edge)
    elif kind==5: # headphones
        d.arc((x,y,x+110,y+100),180,360,fill=ink,width=13);d.rounded_rectangle((x-2,y+45,x+22,y+90),radius=7,fill=edge);d.rounded_rectangle((x+88,y+45,x+112,y+90),radius=7,fill=edge)
    elif kind==6: # lamp
        d.line((x+45,y+82,x+45,y+18),fill=edge,width=8);d.polygon([(x+10,y+25),(x+80,y+25),(x+68,y-5),(x+23,y-5)],fill=(224,177,129,230),outline=edge)
    elif kind==7: # small plant
        d.rectangle((x+25,y+48,x+75,y+100),fill=(112,67,71,240),outline=edge,width=3)
        for dx,dy in [(0,25),(30,0),(58,18),(30,34)]: d.ellipse((x+20+dx,y+dy,x+50+dx,y+dy+40),fill=(72,112,88,230))
    elif kind==8: # pencil cup
        d.rectangle((x+20,y+35,x+80,y+95),fill=(105,65,75,235),outline=edge,width=3)
        for k in range(5): d.line((x+27+k*11,y+35,x+18+k*13,y-18),fill=(225,190,142,235),width=4)
    elif kind==9: # music player / headphones case
        d.rounded_rectangle((x,y,x+92,y+58),radius=12,fill=ink,outline=edge,width=4);d.ellipse((x+36,y+18,x+56,y+38),fill=glow)
    elif kind==10: # paper calendar
        d.rectangle((x,y,x+92,y+104),fill=(220,207,187,235),outline=edge,width=4);d.rectangle((x,y,x+92,y+20),fill=(126,79,105,240))
        for yy in range(35,90,18):
            for xx in range(14,85,22): d.rectangle((x+xx,y+yy,x+xx+7,y+yy+7),fill=(91,76,96,220))
    elif kind==11: # open book
        d.polygon([(x,y+18),(x+48,y+5),(x+98,y+20),(x+98,y+95),(x+48,y+80),(x,y+96)],fill=(226,211,185,235),outline=edge);d.line((x+48,y+10,x+48,y+82),fill=(115,91,102,220),width=3)
    elif kind==12: # mug
        d.rounded_rectangle((x+10,y+20,x+75,y+82),radius=9,fill=(128,83,87,240),outline=edge,width=4);d.arc((x+62,y+30,x+104,y+70),270,90,fill=edge,width=5)
    elif kind==13: # paper plane
        d.polygon([(x,y+40),(x+108,y),(x+65,y+88),(x+52,y+53)],fill=(212,190,220,210),outline=edge);d.line((x+52,y+53,x+108,y),fill=ink,width=3)
    elif kind==14: # small star lamp
        d.line((x+45,y+100,x+45,y+25),fill=edge,width=5);d.polygon([(x+45,y),(x+56,y+32),(x+90,y+35),(x+63,y+56),(x+72,y+90),(x+45,y+70),(x+18,y+90),(x+27,y+56),(x,y+35),(x+34,y+32)],fill=glow)
    elif kind==15: # plant leaves
        d.line((x+48,y+100,x+48,y+28),fill=(91,126,93,240),width=6)
        for dx,dy in [(-25,15),(25,5),(-22,45),(23,38)]: d.ellipse((x+48+dx-20,y+dy-12,x+48+dx+20,y+dy+12),fill=(79,119,91,230))
    else: # glowing window reflection
        for k in range(4): d.line((x+k*20,y,x+k*20+45,y+100),fill=(205,164,226,75),width=5)

def expression(sprite, full_size, crop_box, mood):
    # Add small pixel-art brow/eyelid acting to the approved sprite without
    # replacing its original face or changing the creature's identity.
    fw,fh=full_size; l,t,_,_=crop_box
    sx=sprite.width/fw; sy=sprite.height/fh
    d=ImageDraw.Draw(sprite)
    specs={
      "welcome":(0,-5,0,-5),"wave":(-2,-2,2,-2),"curious":(-8,4,4,-2),
      "thoughtful":(3,8,-5,3),"explaining":(-3,0,-3,0),"concerned":(8,-2,-8,5),
      "guiding":(-2,0,4,-2),"questioning":(-9,7,7,-1),"pointing":(-4,0,1,-2),
      "listening":(5,5,5,5),"reflective":(7,4,-2,6),"planning":(1,2,1,2),
      "encouraging":(-5,-1,-5,-1),"celebrating":(-9,-6,-9,-6),"playful":(-7,6,8,-3),
      "determined":(8,-5,8,-5),"triumphant":(-8,-5,-8,-5)
    }
    a,b,c,e=specs[mood]
    def pt(x,y): return (int((x*fw/185-l)*sx),int((y*fh/192-t)*sy))
    # Original overlay coordinates are calibrated to the approved 185x192 pose frame.
    pts1=[pt(68,55+a),pt(78,49+a+b),pt(89,54+a)]
    pts2=[pt(103,54+c),pt(114,47+c+e),pt(124,53+c)]
    width=max(2,int(sprite.width/185*2.2))
    color=(65,36,91,225)
    d.line(pts1,fill=color,width=width);d.line(pts2,fill=color,width=width)
    if mood in ("celebrating","triumphant","welcome"):
        d.ellipse((pt(73,62)[0],pt(62,62)[1],pt(81,70)[0],pt(70,70)[1]),fill=(242,206,225,150))
        d.ellipse((pt(108,62)[0],pt(62,62)[1],pt(116,70)[0],pt(70,70)[1]),fill=(242,206,225,150))
    return sprite

for i in range(17):
    chapter=CHAPTERS[i]
    base=Image.open(OUT/f"cadence_scene_{chapter}.jpg").convert("RGB")
    # Cohesive, chunky pixel-art finish; preserve the detailed lighting and palette.
    base=base.resize((540,960),Image.Resampling.BILINEAR).quantize(colors=144).convert("RGB")
    base=base.resize((W,H),Image.Resampling.NEAREST).convert("RGBA")
    # A distinct environmental prop and a restrained colour wash create a different composition per question.
    prop_layer=Image.new("RGBA",(W,H),(0,0,0,0)); pd=ImageDraw.Draw(prop_layer)
    prop(pd,i)
    base=Image.alpha_composite(base,prop_layer)
    washes=[(104,78,142,18),(90,112,165,18),(143,95,164,18),(111,87,177,20),(202,132,119,22)]
    wash=Image.new("RGBA",(W,H),washes[chapter]);base=Image.alpha_composite(base,wash)
    sprite_path=OUT/f"shreya_pose_{POSES[i]}.png"
    original=Image.open(sprite_path).convert("RGBA")
    full_size=original.size
    bbox=original.getchannel("A").getbbox()
    if not bbox: raise SystemExit(f"Empty approved sprite for question {i+1}")
    sprite=original.crop(bbox)
    if FLIPS[i]: sprite=sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    target_h=HEIGHTS[i]
    target_w=max(1,round(sprite.width*target_h/sprite.height))
    sprite=sprite.resize((target_w,target_h),Image.Resampling.NEAREST)
    sprite=expression(sprite,full_size,bbox,MOODS[i])
    # Pixelated ground shadow and warm/cool rim light ground the character in the scene.
    cx=CENTERS[i];gy=GROUNDS[i];left=max(0,min(W-target_w,cx-target_w//2))
    shadow=Image.new("RGBA",(W,H),(0,0,0,0));sd=ImageDraw.Draw(shadow)
    sd.ellipse((left+target_w*.12,gy-18,left+target_w*.9,gy+10),fill=(5,3,12,190))
    shadow=shadow.filter(ImageFilter.GaussianBlur(10))
    base=Image.alpha_composite(base,shadow)
    tint=Image.new("RGBA",sprite.size,(255,207,164,16) if chapter in (0,4) else (145,132,196,14))
    sprite=Image.alpha_composite(sprite,tint)
    # Pixel-art rim light, intentionally subtle.
    rim=Image.new("RGBA",sprite.size,(0,0,0,0));rd=ImageDraw.Draw(rim)
    rd.line((2,8,2,target_h-12),fill=(205,169,255,55),width=max(2,target_h//170))
    sprite=Image.alpha_composite(sprite,rim)
    base.alpha_composite(sprite,(left,gy-target_h))
    target=OUT/f"cadence_scene_step_{i}.jpg"
    base.convert("RGB").save(target,"JPEG",quality=98,subsampling=0,optimize=True)
    with Image.open(target) as check:
        if check.size!=(W,H): raise SystemExit(f"Bad Cadenza scene: {target}")
    print(f"PASS Cadenza scene {i+1}/17: {target.name}, mood={MOODS[i]}, pose={POSES[i]}, size={target.stat().st_size}")
print("PASS: 17 individually composed Cadenza onboarding scenes generated.")
