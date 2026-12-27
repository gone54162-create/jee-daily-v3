#!/usr/bin/env python3
"""Build 17 distinct Cadenza onboarding scene composites from the approved full-colour atlas."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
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
GROUNDS=[1300,1310,1290,1305,1300,1320,1300,1310,1300,1320,1305,1310,1300,1315,1300,1310,1300]
HEIGHTS=[560,570,550,560,550,580,570,550,580,570,550,590,580,600,560,580,600]

# Each step receives a different large-scale environment layout, not merely a
# prop or tint. These pixel-art architectural layers change the room geometry,
# sightlines and foreground silhouette while retaining the approved palette.
def environment(base, i):
    # Start every question from its own colour atmosphere. The chapter art is
    # retained only as subtle texture, never as the dominant repeated backdrop.
    palettes=[
        ((17,19,43),(94,53,75)),((12,27,48),(40,76,99)),((28,17,43),(104,56,82)),
        ((24,19,35),(111,67,56)),((20,25,43),(79,57,83)),((15,22,39),(57,43,65)),
        ((19,16,42),(82,56,104)),((31,20,39),(113,67,73)),((13,32,39),(48,86,82)),
        ((17,20,39),(77,44,65)),((14,27,48),(58,80,106)),((17,15,39),(74,51,105)),
        ((15,25,43),(47,67,91)),((14,19,42),(58,52,100)),((16,34,35),(56,87,69)),
        ((31,22,47),(128,77,85)),((49,30,55),(196,112,102))
    ]
    top,bottom=palettes[i]
    ramp=Image.linear_gradient("L").resize((W,H),Image.Resampling.BILINEAR)
    fresh=ImageOps.colorize(ramp,black=top,white=bottom).convert("RGBA")
    base=Image.blend(fresh,base.convert("RGBA"),0.18)
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    edge=(36,27,51,235); trim=(151,111,139,220); glass=(73,91,129,115)
    warm=(226,169,129,155); cool=(104,132,178,135)
    if i==0:  # sunrise bedroom: oversized divided window and curtains
        d.rectangle((35,95,1045,900),fill=edge,outline=trim,width=24)
        d.rectangle((62,122,1018,872),fill=(183,129,125,120))
        d.line((540,120,540,875),fill=edge,width=22);d.line((60,500,1020,500),fill=edge,width=20)
        for x in range(20,250,28): d.polygon([(x,80),(x+35,80),(x+110,930),(x+40,930)],fill=(66,43,76,150))
    elif i==1:  # rain-soaked city window
        d.rectangle((370,100,1070,1000),fill=edge,outline=trim,width=25)
        d.rectangle((400,130,1040,970),fill=(43,60,94,140))
        for x in range(420,1030,85): d.line((x,150,x-100,950),fill=(170,198,226,90),width=5)
        d.line((700,120,700,980),fill=edge,width=18)
    elif i==2:  # bedroom headboard and bedside lamp
        d.rounded_rectangle((35,850,1045,1540),radius=55,fill=(45,34,62,225),outline=trim,width=15)
        d.polygon([(0,1200),(1080,1080),(1080,1920),(0,1920)],fill=(75,52,83,185))
        d.line((175,830,175,550),fill=trim,width=18);d.polygon([(95,570),(260,570),(290,480),(65,480)],fill=warm)
    elif i==3:  # close study desk, strong foreground plane
        d.polygon([(0,1040),(1080,900),(1080,1510),(0,1660)],fill=(91,58,65,220),outline=trim)
        d.polygon([(70,1000),(420,930),(500,1120),(150,1190)],fill=(220,202,177,230),outline=trim)
        d.rounded_rectangle((700,760,1010,1120),radius=22,fill=(22,26,44,240),outline=trim,width=12)
    elif i==4:  # pinboard wall
        d.rectangle((110,180,980,980),fill=(72,49,67,235),outline=trim,width=22)
        for n in range(12):
            x=150+(n%4)*205;y=230+(n//4)*235
            d.rectangle((x,y,x+155,y+170),fill=[(219,187,153,230),(145,166,193,230),(186,139,158,230)][n%3],outline=edge,width=7)
    elif i==5:  # tall bookshelf framing
        for x in (15,785):
            d.rectangle((x,120,x+280,1460),fill=(35,26,45,245),outline=trim,width=15)
            for yy in (390,690,990,1290):
                d.rectangle((x+10,yy,x+270,yy+18),fill=(133,83,77,245))
                for xx in range(x+25,x+250,42):
                    d.rectangle((xx,yy-130,xx+26,yy-5),fill=[(100,65,91,245),(69,82,112,245),(143,91,76,245)][(xx//42)%3])
    elif i==6:  # grand library arches
        for n in range(5):
            inset=n*90
            d.arc((35+inset,90+inset,1045-inset,1600-inset),180,360,fill=(154,119,174,180),width=24-n*3)
    elif i==7:  # reading table perspective
        d.polygon([(190,900),(890,900),(1080,1920),(0,1920)],fill=(83,53,65,230),outline=trim)
        d.polygon([(300,1050),(540,940),(790,1050),(540,1170)],fill=(226,209,184,235),outline=trim)
        d.line((540,970,540,1140),fill=(116,91,101,220),width=8)
    elif i==8:  # classroom chalkboard
        d.rectangle((85,130,995,920),fill=(35,59,64,245),outline=(139,104,87,240),width=30)
        for y in (330,510,690): d.line((160,y,900,y-35),fill=(225,221,205,145),width=7)
        d.arc((240,230,540,520),200,340,fill=(220,214,198,165),width=7)
    elif i==9:  # lecture hall tiered rows
        for n in range(5):
            y=780+n*170
            d.polygon([(0,y),(1080,y-75),(1080,y+25),(0,y+100)],fill=(52+n*4,39+n*3,66+n*4,230),outline=trim)
            for x in range(70,1050,180): d.rectangle((x,y-65,x+110,y-20),fill=(125,82,93,210))
    elif i==10:  # train compartment / moving city
        d.rectangle((90,120,990,890),fill=edge,outline=trim,width=28)
        d.rectangle((120,150,960,860),fill=(55,77,111,160))
        d.line((540,145,540,865),fill=edge,width=20)
        d.rectangle((0,970,1080,1130),fill=(54,42,61,220))
    elif i==11:  # control room displays
        for x,y,w,h in [(60,210,290,260),(395,120,290,310),(730,210,290,260)]:
            d.rounded_rectangle((x,y,x+w,y+h),radius=22,fill=(17,24,45,245),outline=(130,111,178,230),width=12)
            for k in range(4): d.line((x+25,y+65+k*42,x+w-25,y+65+k*42),fill=(105,129,174,145),width=4)
    elif i==12:  # long corridor and vanishing point
        d.polygon([(0,500),(1080,500),(1080,1920),(0,1920)],fill=(30,27,53,170))
        for x in range(-400,1500,220): d.line((540,500,x,1920),fill=(130,104,167,160),width=10)
        for y in range(650,1900,210): d.line((0,y,1080,y),fill=(98,76,129,140),width=7)
    elif i==13:  # rooftop terrace and skyline
        d.rectangle((0,760,1080,1240),fill=(37,39,68,160))
        for x,w,h in [(20,150,350),(195,190,500),(410,135,300),(575,180,570),(790,130,390),(940,150,470)]:
            d.rectangle((x,1080-h,x+w,1080),fill=(27,32,59,240),outline=(104,98,137,180),width=5)
        d.polygon([(0,1220),(1080,1140),(1080,1920),(0,1920)],fill=(48,40,64,220))
    elif i==14:  # forest clearing, branching canopy
        for x in (40,930):
            d.polygon([(x,0),(x+120,0),(x+65,1280),(x-20,1280)],fill=(40,53,58,220))
            for k in range(5):
                yy=120+k*170
                d.ellipse((x-110,yy-100,x+210,yy+120),fill=(54,87,75,150))
        d.polygon([(0,1420),(1080,1260),(1080,1920),(0,1920)],fill=(38,52,55,170))
    elif i==15:  # stairwell rising into light
        for n in range(8):
            y=620+n*145; inset=n*55
            d.polygon([(inset,y),(1080-inset,y-70),(1080-inset,y+35),(inset,y+105)],fill=(56+n*3,43+n*3,77+n*4,235),outline=trim)
        d.polygon([(370,0),(710,0),(900,690),(180,690)],fill=(199,160,205,55))
    else:  # sunset balcony, open horizon
        d.rectangle((0,100,1080,1120),fill=(175,111,111,105))
        d.ellipse((390,260,690,560),fill=(255,202,145,175))
        d.rectangle((0,1060,1080,1140),fill=(43,35,57,240))
        d.line((0,1180,1080,1180),fill=(174,130,128,220),width=20)
        for x in (80,980): d.rectangle((x,1050,x+28,1580),fill=(51,40,62,240))
    return Image.alpha_composite(base,layer)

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
    # Vary camera crop and framing before drawing a unique architectural environment.
    if i%3==1: base=base.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    elif i%3==2:
        crop=base.crop((35,70,1045,1850))
        base=crop.resize((W,H),Image.Resampling.LANCZOS)
    base=base.resize((540,960),Image.Resampling.BILINEAR).quantize(colors=144).convert("RGB")
    base=base.resize((W,H),Image.Resampling.NEAREST).convert("RGBA")
    base=environment(base,i)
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
    # Integrate Cadenza with the room's light and floor plane rather than
    # placing a clean sprite on top of the background.
    cx=CENTERS[i];gy=GROUNDS[i];left=max(0,min(W-target_w,cx-target_w//2))
    warm_scene=chapter in (0,4)
    light_rgb=(244,177,132) if warm_scene else (154,151,220)
    # Local bounce light softly spills onto the wall/floor immediately around her.
    bounce=Image.new("RGBA",(W,H),(0,0,0,0));bd=ImageDraw.Draw(bounce)
    bd.ellipse((left-target_w*.30,gy-target_h*.92,left+target_w*1.28,gy+target_h*.10),
               fill=(*light_rgb,44))
    bounce=bounce.filter(ImageFilter.GaussianBlur(max(24,target_h//7)))
    base=Image.alpha_composite(base,bounce)
    # Directional cast shadow follows the dominant scene light; the contact
    # shadow remains darkest directly beneath the feet.
    shadow=Image.new("RGBA",(W,H),(0,0,0,0));sd=ImageDraw.Draw(shadow)
    direction=1 if i%2==0 else -1
    reach=target_w*.48
    sd.polygon([(cx-target_w*.18,gy-5),(cx+target_w*.20,gy-5),
                (cx+direction*reach+target_w*.25,gy+42),
                (cx+direction*reach-target_w*.25,gy+42)],fill=(5,3,12,92))
    sd.ellipse((left+target_w*.10,gy-12,left+target_w*.91,gy+18),fill=(5,3,12,205))
    shadow=shadow.filter(ImageFilter.GaussianBlur(7))
    base=Image.alpha_composite(base,shadow)
    # Environmental colour grade: subtle warm/cool bounce affects the full
    # sprite, not just a bright outline.
    tint=Image.new("RGBA",sprite.size,(*light_rgb,22))
    sprite=Image.alpha_composite(sprite,tint)
    # Soft directional rim light is derived from the sprite alpha silhouette.
    alpha=sprite.getchannel("A")
    expanded=alpha.filter(ImageFilter.MaxFilter(9))
    edge=Image.eval(expanded,lambda v:max(0,v-110))
    rim=Image.new("RGBA",sprite.size,(*light_rgb,0))
    rim.putalpha(edge.point(lambda v:int(v*.34)))
    sprite=Image.alpha_composite(sprite,rim)
    # A few pixels of ambient floor haze overlap the feet, creating contact
    # instead of a hard cutout edge.
    foot_haze=Image.new("RGBA",sprite.size,(0,0,0,0));fd=ImageDraw.Draw(foot_haze)
    fd.rectangle((0,max(0,target_h-20),target_w,min(target_h, target_h)),fill=(*light_rgb,16))
    sprite=Image.alpha_composite(sprite,foot_haze)
    base.alpha_composite(sprite,(left,gy-target_h))
    target=OUT/f"cadence_scene_step_{i}.jpg"
    base.convert("RGB").save(target,"JPEG",quality=98,subsampling=0,optimize=True)
    with Image.open(target) as check:
        if check.size!=(W,H): raise SystemExit(f"Bad Cadenza scene: {target}")
    print(f"PASS Cadenza scene {i+1}/17: {target.name}, mood={MOODS[i]}, pose={POSES[i]}, size={target.stat().st_size}")
print("PASS: 17 individually composed Cadenza onboarding scenes generated.")
