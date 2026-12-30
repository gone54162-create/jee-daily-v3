from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import math, random

OUT=Path("app/src/main/res/drawable-nodpi")
OUT.mkdir(parents=True,exist_ok=True)
W,H=270,450
random.seed(2401)

def lerp(a,b,t): return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def base(top,bottom):
    im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        c=lerp(top,bottom,y/(H-1))
        for x in range(W): p[x,y]=c
    return im
def glow(im,xy,r,color):
    layer=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(layer)
    x,y=xy
    for rr in range(r,0,-3):
        a=max(1,int(color[3]*(1-rr/r)**1.7))
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(*color[:3],a))
    return Image.alpha_composite(im.convert("RGBA"),layer)
def stars(d,count,seed=1,area=(0,0,W,H*.62),col=(224,210,255)):
    rng=random.Random(seed); x0,y0,x1,y1=area
    for _ in range(count):
        x=rng.randrange(int(x0),int(x1)); y=rng.randrange(int(y0),int(y1)); r=rng.choice([0,0,1,1,2])
        d.rectangle((x,y,x+r,y+r),fill=(*col,rng.randrange(70,190)))
def window(d,box,sky,frame=(39,31,55)):
    x0,y0,x1,y1=box
    d.rounded_rectangle(box,radius=5,fill=frame)
    d.rectangle((x0+5,y0+5,x1-5,y1-5),fill=sky)
    d.line(( (x0+x1)//2,y0+5,(x0+x1)//2,y1-5),fill=(111,94,133),width=3)
    d.line((x0+5,(y0+y1)//2,x1-5,(y0+y1)//2),fill=(111,94,133),width=3)

def bedroom():
    im=base((12,13,31),(39,29,57)).convert("RGBA"); d=ImageDraw.Draw(im)
    # moonlit window and distant skyline
    window(d,(22,45,155,190),(17,24,51))
    for i in range(13):
        x=28+i*9; bh=random.randrange(18,62)
        d.rectangle((x,158-bh,x+6,158),fill=random.choice([(25,31,58),(31,34,66),(43,37,72)]))
        for yy in range(163-bh,156,9):
            if random.random()<.55:d.rectangle((x+2,yy,x+3,yy+2),fill=(190,143,199))
    d.ellipse((113,61,135,83),fill=(225,215,244))
    # curtains and rain
    d.polygon([(15,35),(44,35),(38,193),(17,204)],fill=(38,29,57))
    d.polygon([(137,35),(164,35),(169,201),(145,190)],fill=(38,29,57))
    for i in range(42):
        x=random.randrange(29,150); y=random.randrange(50,183)
        d.line((x,y,x-3,y+9),fill=(105,145,190,120),width=1)
    # desk, books, lamp, laptop
    d.rectangle((0,286,270,450),fill=(23,19,35))
    d.polygon([(20,273),(247,273),(270,303),(0,303)],fill=(87,58,67))
    d.rectangle((35,302,44,450),fill=(43,31,46)); d.rectangle((223,302,232,450),fill=(43,31,46))
    d.rounded_rectangle((91,233,190,282),radius=5,fill=(18,18,32),outline=(119,92,143),width=2)
    d.rectangle((99,241,182,272),fill=(38,46,79))
    d.line((108,252,171,252),fill=(119,153,204),width=2)
    d.line((108,260,159,260),fill=(119,153,204),width=2)
    d.polygon([(130,282),(151,282),(159,291),(122,291)],fill=(85,70,89))
    # lamp
    d.line((216,270,216,219),fill=(194,147,118),width=4)
    d.polygon([(199,220),(232,220),(224,204),(207,204)],fill=(221,177,130))
    im=glow(im,(216,222),64,(246,177,130,95)); d=ImageDraw.Draw(im)
    d.rectangle((194,276,239,282),fill=(116,78,73))
    # books
    for x,c in [(54,(102,72,113)),(66,(147,91,103)),(78,(79,94,129))]:
        d.rectangle((x,250,x+9,273),fill=c); d.line((x+2,254,x+7,254),fill=(220,185,170),width=1)
    d.rectangle((0,390,270,450),fill=(15,14,27))
    return im

def city():
    im=base((13,14,36),(42,29,63)).convert("RGBA"); im=glow(im,(136,165),105,(150,67,179,95)); d=ImageDraw.Draw(im)
    # distant high-rises and neon signs
    for x,wid,bh in [(0,40,170),(34,37,210),(67,42,150),(190,38,185),(223,50,235)]:
        d.rectangle((x,235-bh//3,x+wid,335),fill=(19,22,46))
        for yy in range(245-bh//3,325,15):
            for xx in range(x+6,x+wid-4,11):
                if random.random()<.55:d.rectangle((xx,yy,xx+3,yy+5),fill=random.choice([(115,70,156),(64,111,157),(171,81,139)]))
    d.polygon([(95,0),(176,0),(165,250),(108,250)],fill=(22,19,44))
    d.rectangle((116,80,157,165),fill=(86,40,112),outline=(196,104,210),width=2)
    d.text((122,106),"OPEN",fill=(255,191,221))
    # road perspective
    d.polygon([(82,245),(190,245),(270,450),(0,450)],fill=(17,18,34))
    d.line((133,258,137,450),fill=(103,77,137),width=2)
    # wet reflections
    for i in range(26):
        x=random.randrange(0,270); y=random.randrange(290,445); ln=random.randrange(5,35)
        c=random.choice([(94,67,148,100),(54,117,161,100),(151,67,143,100)])
        d.line((x,y,min(269,x+ln),y+random.randrange(1,5)),fill=c,width=random.choice([1,2,3]))
    # rain
    for i in range(130):
        x=random.randrange(270); y=random.randrange(450)
        d.line((x,y,x-3,y+8),fill=(133,160,205,90),width=1)
    # street lights
    for x in (28,239):
        d.line((x,180,x,285),fill=(83,73,113),width=3); d.ellipse((x-5,174,x+5,184),fill=(236,155,213))
    im=glow(im,(28,180),40,(205,105,201,80)); im=glow(im,(239,180),40,(100,157,217,70))
    return im

def dream():
    im=base((12,9,37),(49,29,83)).convert("RGBA"); im=glow(im,(132,170),110,(123,77,190,120)); d=ImageDraw.Draw(im)
    stars(d,105,31,(0,0,270,310),(220,202,255))
    # distant floating islands
    for x,y,scale in [(25,220,.8),(188,170,1.0),(110,280,.65)]:
        d.ellipse((x-32*scale,y-10*scale,x+35*scale,y+12*scale),fill=(79,60,117))
        d.polygon([(x-25*scale,y+4*scale),(x+26*scale,y+4*scale),(x+8*scale,y+43*scale),(x-10*scale,y+32*scale)],fill=(39,35,77))
        d.line((x-18*scale,y,x+20*scale,y),fill=(174,135,210),width=2)
        d.ellipse((x-3*scale,y-4*scale,x+3*scale,y+2*scale),fill=(231,203,255))
    # constellation geometry
    pts=[(34,96),(83,62),(125,111),(177,57),(230,104),(198,206),(93,230)]
    for a,b in zip(pts,pts[1:]): d.line((*a,*b),fill=(129,105,193,170),width=2)
    for x,y in pts:
        d.ellipse((x-4,y-4,x+4,y+4),fill=(231,211,255)); im=glow(im,(x,y),18,(181,130,239,100))
    d=ImageDraw.Draw(im)
    # magical arch/ruin silhouettes
    d.arc((68,245,208,405),180,360,fill=(145,109,185),width=7)
    d.rectangle((66,320,78,403),fill=(53,42,82)); d.rectangle((198,320,210,403),fill=(53,42,82))
    d.polygon([(0,392),(58,345),(104,395),(161,350),(220,400),(270,370),(270,450),(0,450)],fill=(23,21,53))
    return im

def study():
    im=base((32,25,48),(104,67,70)).convert("RGBA"); im=glow(im,(212,133),110,(244,173,111,105)); d=ImageDraw.Draw(im)
    # window with golden sky
    window(d,(151,44,253,205),(190,117,91),(58,39,56))
    d.ellipse((205,80,232,107),fill=(255,215,155))
    d.polygon([(157,175),(190,120),(212,157),(236,115),(248,176)],fill=(75,65,84))
    # bookshelf
    d.rectangle((12,44,130,245),fill=(43,31,46),outline=(116,75,65),width=4)
    for y in (104,172,235):
        d.rectangle((14,y,128,y+5),fill=(127,83,66))
        x=20
        while x<120:
            bw=random.randrange(8,15); bh=random.randrange(27,55)
            d.rectangle((x,y-bh,x+bw,y),fill=random.choice([(106,67,81),(67,77,104),(142,90,72),(87,78,110)]))
            d.line((x+2,y-bh+5,x+bw-2,y-bh+5),fill=(211,166,125),width=1);x+=bw+2
    # desk and open book
    d.polygon([(0,285),(270,270),(270,312),(0,326)],fill=(108,68,57))
    d.rectangle((15,314,28,450),fill=(54,38,44));d.rectangle((239,307,252,450),fill=(54,38,44))
    d.polygon([(74,267),(132,251),(191,266),(137,283)],fill=(225,205,170),outline=(104,73,62))
    d.line((137,258,137,279),fill=(126,99,81),width=2)
    for i in range(5):d.line((83,266+i*2,127,256+i*2),fill=(165,139,115),width=1)
    # desk lamp and cup
    d.line((224,272,214,222),fill=(220,170,115),width=4);d.polygon([(197,220),(231,220),(220,198),(207,198)],fill=(242,193,129))
    d.rectangle((43,275,58,292),fill=(89,119,119));d.ellipse((41,271,60,279),fill=(156,186,174))
    return im

def sunrise():
    im=base((36,33,72),(218,139,112)).convert("RGBA"); im=glow(im,(135,250),145,(255,205,137,150)); d=ImageDraw.Draw(im)
    # stars fade above horizon
    stars(d,48,73,(0,0,270,155),(255,221,203))
    d.ellipse((111,208,159,256),fill=(255,218,157))
    # far mountain ranges
    d.polygon([(0,260),(40,188),(78,239),(128,155),(178,245),(218,180),(270,253),(270,450),(0,450)],fill=(91,73,107))
    d.polygon([(0,300),(61,222),(107,287),(173,207),(227,289),(270,235),(270,450),(0,450)],fill=(55,58,88))
    d.polygon([(0,355),(63,287),(111,347),(170,265),(220,342),(270,290),(270,450),(0,450)],fill=(35,43,73))
    # illuminated ridge edges
    d.line((40,188,78,239,128,155,178,245),fill=(218,161,147),width=3)
    d.line((173,207,227,289,270,235),fill=(231,172,145),width=3)
    # winding path
    d.polygon([(119,450),(153,450),(143,387),(171,342),(145,311),(127,342),(150,378),(128,415)],fill=(192,139,118))
    d.line((137,448,142,410,159,378,138,344),fill=(245,197,157),width=2)
    # foreground grasses and ruins
    d.rectangle((0,400,270,450),fill=(24,34,58))
    for x in range(0,270,13):
        d.line((x,432,x+random.randrange(-8,9),random.randrange(393,425)),fill=(99,104,117),width=2)
    d.rectangle((14,282,25,408),fill=(43,42,69));d.rectangle((7,276,33,287),fill=(73,64,91))
    return im

scenes={0:bedroom,1:city,2:dream,3:dream,4:study,5:sunrise}
for idx,fn in scenes.items():
    art=fn().convert("RGB").resize((540,900),Image.Resampling.NEAREST)
    art.save(OUT/f"cadence_scene_{idx}.jpg",quality=94,optimize=True,subsampling=0)
print("Generated six handcrafted pixel-art environment plates at 540x900.")
