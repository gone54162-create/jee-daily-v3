#!/usr/bin/env python3
"""Create five original, high-resolution, layered pixel-art-inspired Cadence scenes."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import random, math

OUT=Path("android-project/app/src/main/res/drawable-nodpi")
OUT.mkdir(parents=True,exist_ok=True)
W,H=1080,1920
rng=random.Random(20261227)

def gradient(top,bottom):
    im=Image.new("RGB",(W,H)); px=im.load()
    for y in range(H):
        t=y/(H-1)
        c=tuple(round(top[i]*(1-t)+bottom[i]*t) for i in range(3))
        for x in range(W): px[x,y]=c
    return im.convert("RGBA")

def glow(im,xy,radius,color):
    layer=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(layer)
    x,y=xy
    for r in range(radius,0,-8):
        a=max(1,int(color[3]*(1-r/radius)**1.7))
        d.ellipse((x-r,y-r,x+r,y+r),fill=(*color[:3],a))
    return Image.alpha_composite(im,layer.filter(ImageFilter.GaussianBlur(18)))

def grain(im,seed):
    rnd=random.Random(seed); layer=Image.new("RGBA",(W,H),(0,0,0,0)); p=layer.load()
    for _ in range(44000):
        x=rnd.randrange(W); y=rnd.randrange(H); a=rnd.randrange(4,17)
        p[x,y]=(220,202,239,a)
    return Image.alpha_composite(im,layer)

def window(d,box,sky,frame=(43,35,58),sun=None):
    x0,y0,x1,y1=box
    d.rectangle(box,fill=frame)
    d.rectangle((x0+18,y0+18,x1-18,y1-18),fill=sky)
    if sun:
        sx,sy,rad,col=sun
        d.ellipse((sx-rad,sy-rad,sx+rad,sy+rad),fill=col)
    d.rectangle(((x0+x1)//2-7,y0+12,(x0+x1)//2+7,y1-12),fill=frame)
    d.rectangle((x0+12,(y0+y1)//2-7,x1-12,(y0+y1)//2+7),fill=frame)
    d.rectangle((x0-20,y0-10,x0+22,y1+22),fill=(57,43,69))
    d.rectangle((x1-22,y0-10,x1+20,y1+22),fill=(57,43,69))

def skyline(d,box,base_y,seed=1,colors=None):
    rnd=random.Random(seed); x0,y0,x1,y1=box
    colors=colors or [(23,28,53),(31,34,64),(42,39,70)]
    x=x0
    while x<x1:
        width=rnd.randrange(45,115); height=rnd.randrange(100,360)
        d.rectangle((x,base_y-height,x+width,base_y),fill=rnd.choice(colors))
        for wy in range(base_y-height+25,base_y-18,34):
            for wx in range(x+12,x+width-8,25):
                if rnd.random()<.34:
                    d.rectangle((wx,wy,wx+8,wy+13),fill=rnd.choice([(203,155,154),(131,151,190),(222,178,145)]))
        x+=width+8

def bookshelf(d,x,y,w,h,seed=2):
    rnd=random.Random(seed)
    d.rectangle((x,y,x+w,y+h),fill=(35,26,43),outline=(112,77,76),width=12)
    for shelf in range(y+int(h*.25),y+h, int(h*.25)):
        d.rectangle((x+8,shelf,x+w-8,shelf+13),fill=(125,78,65))
        bx=x+20
        while bx<x+w-22:
            bw=rnd.randrange(18,42); bh=rnd.randrange(75,155)
            c=rnd.choice([(91,62,92),(119,72,78),(62,83,112),(151,100,76),(79,93,111),(136,89,112)])
            d.rectangle((bx,shelf-bh,bx+bw,shelf-2),fill=c)
            d.line((bx+5,shelf-bh+15,bx+bw-5,shelf-bh+15),fill=(218,177,144),width=3)
            d.line((bx+5,shelf-bh+24,bx+5,shelf-10),fill=(35,29,45),width=3)
            bx+=bw+7

def desk(d,y,wood=(93,61,62)):
    d.polygon([(0,y),(W,y-35),(W,y+45),(0,y+85)],fill=wood)
    d.polygon([(65,y+50),(135,y+42),(135,H),(75,H)],fill=(42,31,43))
    d.polygon([(930,y+15),(1005,y+5),(1005,H),(930,H)],fill=(39,29,42))
    d.line((0,y,W,y-35),fill=(177,119,99),width=8)

def bedroom():
    im=gradient((19,22,45),(52,35,62))
    im=glow(im,(770,510),470,(244,171,129,90))
    d=ImageDraw.Draw(im)
    window(d,(95,170,985,900),(65,79,112),(54,42,65),(770,440,105,(255,207,151)))
    skyline(d,(115,420,965,850),840,10,[(31,42,67),(42,48,75),(55,53,81)])
    # Curtain folds, window rain streaks and warm morning beams.
    for x in range(105,280,28):
        d.polygon([(x,150),(x+25,150),(x+45,900),(x+5,900)],fill=(74,48,75))
    for x in range(825,1000,28):
        d.polygon([(x,150),(x+25,150),(x+5,900),(x-35,900)],fill=(68,46,75))
    for i in range(90):
        x=rng.randrange(130,950); y=rng.randrange(200,880)
        d.line((x,y,x-8,y+32),fill=(173,190,220,75),width=3)
    # Interior wall details and framed photographs.
    d.rectangle((0,930,W,1350),fill=(40,31,54))
    for i,(x,y,c) in enumerate([(90,1010,(116,82,110)),(820,1000,(87,91,128)),(690,1150,(119,83,94))]):
        d.rectangle((x,y,x+170,y+125),fill=(29,25,43),outline=(164,125,123),width=8)
        d.rectangle((x+15,y+15,x+155,y+110),fill=c)
        d.polygon([(x+15,y+90),(x+80,y+42),(x+155,y+95)],fill=(53,64,86))
    # Bed in foreground, blanket folds and pillows.
    d.polygon([(0,1420),(700,1350),(1080,1450),(1080,1920),(0,1920)],fill=(38,32,56))
    d.polygon([(0,1510),(680,1440),(1080,1530),(1080,1920),(0,1920)],fill=(76,54,84))
    d.polygon([(70,1420),(420,1380),(570,1510),(130,1570)],fill=(177,151,165))
    d.line((115,1630,520,1550,880,1660),fill=(129,94,129),width=12)
    # Study desk beside the bed, laptop, notebook, lamp and plant.
    desk(d,1190,(87,57,61))
    d.polygon([(360,1040),(700,1010),(760,1160),(400,1190)],fill=(24,25,42),outline=(151,120,143))
    d.polygon([(390,1060),(680,1037),(716,1135),(420,1160)],fill=(64,77,111))
    for yy in range(1080,1130,18): d.line((450,yy,650,yy-15),fill=(145,157,188),width=4)
    d.polygon([(760,1100),(920,1080),(975,1160),(800,1180)],fill=(220,201,176))
    for yy in range(1110,1150,12): d.line((810,yy,925,yy-12),fill=(131,112,103),width=3)
    d.line((160,1180,160,1030),fill=(186,137,117),width=15)
    d.polygon([(90,1040),(225,1040),(255,970),(125,970)],fill=(230,181,135))
    im=glow(im,(170,1040),190,(247,177,122,115))
    d=ImageDraw.Draw(im)
    # Potted plant silhouette and small lived-in details.
    d.rectangle((950,1050,1030,1160),fill=(90,55,60)); d.ellipse((940,1030,1040,1085),fill=(126,74,76))
    for x,y in [(965,1010),(1000,980),(930,995),(1010,1020)]:
        d.ellipse((x-28,y-55,x+28,y+15),fill=(58,100,79))
    return grain(im,11)

def friction():
    im=gradient((15,18,38),(44,30,54))
    im=glow(im,(860,420),350,(115,87,172,75))
    d=ImageDraw.Draw(im)
    # Rainy window and busy city outside.
    window(d,(480,130,1030,770),(36,48,79),(45,36,60))
    skyline(d,(495,390,1010,735),725,24)
    for i in range(80):
        x=rng.randrange(500,1010);y=rng.randrange(160,720)
        d.line((x,y,x-10,y+38),fill=(147,173,213,90),width=3)
    bookshelf(d,35,180,330,900,31)
    # Wall pinboard with notes, timetable and reminders.
    d.rectangle((395,180,920,650),fill=(61,44,62),outline=(132,91,98),width=12)
    for i in range(12):
        x=430+(i%4)*115;y=225+(i//4)*125
        color=[(220,191,151),(154,171,196),(190,143,157),(191,180,207)][i%4]
        d.rectangle((x,y,x+82,y+92),fill=color)
        for k in range(3):d.line((x+12,y+22+k*18,x+68,y+22+k*18),fill=(88,74,92),width=4)
        d.ellipse((x+35,y-8,x+48,y+5),fill=(206,116,123))
    # Overloaded desk foreground with books, headphones, phone and papers.
    desk(d,1280,(82,53,61))
    for i in range(7):
        x=65+i*125;y=1110+(i%3)*34
        d.polygon([(x,y),(x+100,y-20),(x+130,y+15),(x+25,y+45)],fill=[(104,67,83),(66,82,115),(137,87,79)][i%3])
        d.line((x+18,y+10,x+90,y-7),fill=(218,185,167),width=4)
    d.rounded_rectangle((690,990,880,1230),radius=25,fill=(23,24,39),outline=(124,104,147),width=9)
    d.rectangle((710,1020,860,1180),fill=(72,65,104))
    d.ellipse((765,1190,805,1220),fill=(147,127,163))
    # Headphones, tangled cable and coffee.
    d.arc((280,1030,520,1280),180,355,fill=(22,23,39),width=28)
    d.line((300,1160,275,1230,360,1250,410,1200),fill=(27,26,44),width=12)
    d.ellipse((920,1100,1030,1210),fill=(54,39,49),outline=(180,132,113),width=9)
    d.ellipse((938,1117,1012,1187),fill=(74,46,45))
    # A chair and half-open bag in lower foreground.
    d.polygon([(120,1430),(400,1400),(470,1920),(40,1920)],fill=(30,27,44))
    d.polygon([(680,1500),(1040,1440),(1080,1920),(760,1920)],fill=(25,24,39))
    d.line((760,1550,1000,1510,1050,1700),fill=(126,87,111),width=12)
    return grain(im,23)

def interpretation():
    im=gradient((16,18,43),(43,30,63))
    im=glow(im,(530,760),480,(169,123,206,90))
    d=ImageDraw.Draw(im)
    # Deep library perspective: repeated arches and receding shelves.
    d.rectangle((0,0,W,H),fill=(24,22,49))
    for inset in range(0,5):
        x0=40+inset*95;y0=90+inset*125;x1=W-40-inset*95;y1=1780-inset*150
        d.arc((x0,y0,x1,y1),180,360,fill=(117,91,140),width=max(5,18-inset*2))
    for side in (0,1):
        x=25 if side==0 else 800
        bookshelf(d,x,210,250,1180,51+side)
        # Perspective shelf edges.
        for y in (460,720,980,1240):
            d.polygon([(x,y),(x+250,y-35),(x+250,y-5),(x,y+30)],fill=(128,83,76))
    # Central reading table and open manuscript.
    d.polygon([(245,1230),(835,1230),(1040,1920),(40,1920)],fill=(73,48,60))
    d.polygon([(335,1350),(545,1290),(745,1350),(540,1420)],fill=(223,207,177),outline=(135,103,95))
    d.line((540,1320,540,1405),fill=(129,104,93),width=5)
    for i in range(8):
        y=1320+i*10
        d.line((365,y,510,y-35),fill=(144,122,112),width=3)
        d.line((570,y-35,710,y),fill=(144,122,112),width=3)
    # Hanging warm lamps and dust motes.
    for x,y in [(250,350),(825,390),(540,570)]:
        d.line((x,0,x,y-30),fill=(99,81,114),width=6)
        d.polygon([(x-65,y-30),(x+65,y-30),(x+35,y+55),(x-35,y+55)],fill=(190,133,113))
        im=glow(im,(x,y+35),180,(241,178,133,95))
    d=ImageDraw.Draw(im)
    for i in range(160):
        x=rng.randrange(100,980);y=rng.randrange(250,1450);r=rng.choice([2,3,4])
        d.ellipse((x-r,y-r,x+r,y+r),fill=(239,207,174,rng.randrange(70,180)))
    return grain(im,47)

def intervention():
    im=gradient((10,13,32),(34,25,55))
    im=glow(im,(540,650),500,(107,89,190,105))
    d=ImageDraw.Draw(im)
    # Panoramic control room windows with distant city lights.
    window(d,(65,150,1015,860),(27,37,69),(47,38,67))
    skyline(d,(85,410,995,825),810,61,[(25,35,61),(34,40,75),(46,43,82)])
    # Wall-mounted displays with calm, legible abstract graphs.
    for x,y,w,h in [(110,300,270,210),(700,300,270,210),(365,210,350,245)]:
        d.rounded_rectangle((x,y,x+w,y+h),radius=18,fill=(17,23,43),outline=(116,101,163),width=8)
        d.rectangle((x+18,y+18,x+w-18,y+h-18),fill=(30,39,67))
        for k in range(4):
            yy=y+55+k*30
            d.line((x+30,yy,x+w-30,yy),fill=(61,74,111),width=3)
        pts=[]
        for k in range(9):
            px=x+30+k*(w-60)//8;py=y+h//2+int(math.sin(k*.9+x*.01)*h*.22)
            pts.append((px,py))
        d.line(pts,fill=(183,147,235),width=7)
        for px,py in pts:d.ellipse((px-5,py-5,px+5,py+5),fill=(224,203,255))
    # Floor perspective and illuminated pathway.
    d.polygon([(0,1070),(1080,1070),(1080,1920),(0,1920)],fill=(22,22,43))
    for x in range(-300,1500,180):
        d.line((540,1060,x,1920),fill=(65,58,105),width=5)
    for y in range(1190,1920,120):
        d.line((0,y,1080,y-40),fill=(43,42,76),width=4)
    d.polygon([(430,1100),(650,1100),(890,1920),(190,1920)],fill=(61,46,94,125))
    # Foreground console with glowing controls.
    d.polygon([(90,1170),(990,1170),(1080,1460),(0,1460)],fill=(35,31,58),outline=(108,91,145))
    for i in range(8):
        x=110+i*120
        d.rounded_rectangle((x,1230,x+82,1370),radius=12,fill=(19,27,48),outline=(112,95,151),width=5)
        d.ellipse((x+24,1260,x+58,1294),fill=(119,91,179))
        d.line((x+18,1320,x+64,1320),fill=(89,135,161),width=5)
        d.line((x+18,1340,x+55,1340),fill=(161,112,178),width=4)
    return grain(im,67)

def beginning():
    im=gradient((54,43,82),(191,111,105))
    im=glow(im,(560,730),540,(255,190,137,135))
    d=ImageDraw.Draw(im)
    # Huge sunset window and layered distant skyline.
    window(d,(55,130,1025,1030),(191,119,118),(57,43,73),(550,580,145,(255,207,151)))
    skyline(d,(75,620,1005,995),980,77,[(61,53,85),(75,58,88),(89,63,89)])
    # Long amber rays, curtains and plants.
    for i in range(9):
        x=120+i*110
        d.polygon([(550,600),(x,1030),(x+45,1030)],fill=(255,211,154,20))
    for x in (35,965):
        d.rectangle((x,150,x+45,1100),fill=(68,46,75))
        for j in range(7):
            yy=210+j*125
            d.polygon([(x+20,yy),(x-35,yy-60),(x+35,yy+25)],fill=(74,103,82))
    # Warm room, wall art and shelves.
    d.rectangle((0,1060,W,1300),fill=(65,45,69))
    bookshelf(d,35,1110,250,590,81)
    # Desk facing the sunset, open journal, laptop, lamp and pencil cup.
    desk(d,1390,(111,69,67))
    d.polygon([(280,1200),(580,1160),(680,1270),(360,1320)],fill=(225,208,181),outline=(125,93,88))
    d.line((470,1190,510,1300),fill=(128,99,91),width=4)
    for i in range(6):
        y=1210+i*12;d.line((320,y,455,y-20),fill=(143,119,109),width=3)
    d.polygon([(700,1160),(930,1135),(970,1280),(730,1305)],fill=(24,27,46),outline=(160,126,138))
    d.polygon([(720,1180),(910,1160),(940,1260),(745,1280)],fill=(71,84,118))
    d.line((780,1200,890,1188),fill=(173,185,204),width=4)
    d.line((780,1220,900,1205),fill=(173,185,204),width=4)
    d.line((150,1370,150,1190),fill=(184,132,102),width=13)
    d.polygon([(85,1200),(220,1200),(240,1120),(115,1120)],fill=(239,186,129))
    im=glow(im,(160,1190),210,(255,191,133,120))
    d=ImageDraw.Draw(im)
    # Small plants, pinned goals and chair foreground.
    d.rectangle((965,1270,1045,1400),fill=(94,57,60))
    for x,y in [(975,1240),(1020,1200),(940,1210),(1040,1250)]:
        d.ellipse((x-30,y-65,x+30,y+20),fill=(69,105,78))
    d.polygon([(350,1500),(780,1450),(930,1920),(230,1920)],fill=(40,32,57))
    d.line((385,1530,805,1490),fill=(120,80,85),width=12)
    return grain(im,83)

scenes=[bedroom(),friction(),interpretation(),intervention(),beginning()]
for i,im in enumerate(scenes):
    im=im.convert("RGB")
    path=OUT/f"cadence_scene_{i}.jpg"
    im.save(path,format="JPEG",quality=96,subsampling=0,optimize=True,progressive=True)
    with Image.open(path) as check:
        if check.size!=(W,H) or check.mode!="RGB": raise SystemExit(f"Bad scene output: {path} {check.size} {check.mode}")
    print(f"{path}: {W}x{H}, {path.stat().st_size} bytes")
print("PASS: five distinct 1080x1920 scenes generated and validated.")


# Render a dedicated environment composite for every onboarding question.
from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
_moods = ['welcome','wave','curious','thinking','explain','thinking','guide','curious','point','listen','thinking','guide','explain','celebrate','curious','explain','celebrate']
_pose = {'welcome':0,'wave':3,'curious':1,'thinking':1,'explain':4,'guide':5,'point':6,'listen':2,'celebrate':8}
_chapters = [0 if i<=3 else 1 if i<=7 else 2 if i<=10 else 3 if i<=13 else 4 for i in range(17)]
_places = [(650,1530,340),(700,1530,340),(660,1530,340),(700,1530,340),(700,1530,330),(700,1530,330),(680,1530,330),(700,1530,330),(530,1530,330),(530,1530,330),(530,1530,330),(710,1530,325),(710,1530,325),(710,1530,325),(530,1530,330),(530,1530,330),(530,1530,330)]
for step in range(17):
    chapter = _chapters[step]
    base = _I.open(OUT / f'cadence_scene_{chapter}.jpg').convert('RGBA')
    sprite = _I.open(OUT / f"shreya_pose_{_pose[_moods[step]]}.png").convert('RGBA')
    bbox = sprite.getchannel('A').getbbox()
    if not bbox: raise SystemExit(f'Empty Shreya pose at step {step}')
    sprite = sprite.crop(bbox)
    center_x, ground_y, target_h = _places[step]
    target_w = max(1, round(sprite.width * target_h / sprite.height))
    sprite = sprite.resize((target_w,target_h), _I.Resampling.NEAREST)
    left = max(0,min(W-target_w,center_x-target_w//2))
    shadow = _I.new('RGBA',(W,H),(0,0,0,0))
    sd = _D.Draw(shadow)
    sd.ellipse((left+target_w*.16,ground_y-17,left+target_w*.86,ground_y+8),fill=(6,4,12,165))
    shadow = shadow.filter(_F.GaussianBlur(12))
    base = _I.alpha_composite(base,shadow)
    tint = _I.new('RGBA',sprite.size,(255,207,164,12) if chapter in (0,4) else (145,132,196,10))
    sprite = _I.alpha_composite(sprite,tint)
    base.alpha_composite(sprite,(left,ground_y-target_h))
    target = OUT / f'cadence_scene_step_{step}.jpg'
    base.convert('RGB').save(target,'JPEG',quality=97,subsampling=0,optimize=True)
    with _I.open(target) as check:
        if check.size != (W,H): raise SystemExit(f'Invalid composite: {target}')
    print(f'PASS integrated scene {step+1}/17: {target.name}')
