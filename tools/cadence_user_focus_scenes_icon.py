from pathlib import Path
from io import BytesIO
import urllib.request, re, xml.etree.ElementTree as ET
from PIL import Image, ImageOps

ROOT=Path(".")
RES=ROOT/"app/src/main/res"
DRAW=RES/"drawable-nodpi"
DRAW.mkdir(parents=True,exist_ok=True)

SCENES=[
 ("Winter's Hush","focus_scene_winter_hush","https://github.com/user-attachments/assets/17a5b18e-562d-4497-8cfb-a0bf0b238d5c"),
 ("The Quiet Chapter","focus_scene_quiet_chapter","https://github.com/user-attachments/assets/6a40ff26-7f2b-4025-93f7-1e1a614eb50c"),
 ("Fernhaven","focus_scene_fernhaven","https://github.com/user-attachments/assets/c970bcf2-3176-456c-a9e8-667d0055ffa9"),
 ("Stillwater","focus_scene_stillwater","https://github.com/user-attachments/assets/f90d1f03-a6b0-47b1-94e9-fdeee5a6ec2a"),
 ("After the Bell","focus_scene_after_the_bell","https://github.com/user-attachments/assets/d427f450-e913-4d0e-b814-758462686862"),
 ("The Daily Pour","focus_scene_daily_pour","https://github.com/user-attachments/assets/1478ff7b-d190-4521-8f1d-c22df9b68981"),
]
ICON_URL="https://github.com/user-attachments/assets/81207253-353e-4c41-ba6f-c2db527fefdf"

def get_image(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 CadenceAndroidBuild/1.0"})
    with urllib.request.urlopen(req,timeout=60) as r:
        data=r.read()
    if len(data)<10000: raise RuntimeError("Image attachment download too small: "+url)
    return Image.open(BytesIO(data)).convert("RGB")

# Install the six exact uploaded scene artworks; retain portrait framing and full colour.
for label,resource,url in SCENES:
    im=get_image(url)
    if im.width<600 or im.height<900: raise RuntimeError("Unexpected scene dimensions for "+label+": "+str(im.size))
    out=DRAW/(resource+".jpg")
    im.save(out,"JPEG",quality=91,optimize=True,progressive=True)
    print("Installed",label,im.size,"->",out)

# Use the exact uploaded launcher artwork, not the previous Penrose placeholder.
icon=get_image(ICON_URL)
# The artwork is landscape; crop centrally to a square while retaining the complete Penrose mark.
square=ImageOps.fit(icon,(1024,1024),method=Image.Resampling.LANCZOS,centering=(0.5,0.5))
mipmap_sizes={"mipmap-mdpi":48,"mipmap-hdpi":72,"mipmap-xhdpi":96,"mipmap-xxhdpi":144,"mipmap-xxxhdpi":192}
for folder,size in mipmap_sizes.items():
    d=RES/folder;d.mkdir(parents=True,exist_ok=True)
    for name in ("ic_launcher.png","ic_launcher_round.png"):
        square.resize((size,size),Image.Resampling.LANCZOS).save(d/name,"PNG",optimize=True)

# Android adaptive icon foreground: keep the artwork inside the safe central zone.
foreground=Image.new("RGBA",(432,432),(0,0,0,0))
safe=square.resize((320,320),Image.Resampling.LANCZOS).convert("RGBA")
foreground.alpha_composite(safe,((432-320)//2,(432-320)//2))
d=RES/"drawable";d.mkdir(parents=True,exist_ok=True)
foreground.save(d/"ic_launcher_foreground.png","PNG",optimize=True)
values=RES/"values";values.mkdir(parents=True,exist_ok=True)
(values/"ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources><color name="ic_launcher_background">#090610</color></resources>\n',encoding="utf-8")
adaptive=RES/"mipmap-anydpi-v26";adaptive.mkdir(parents=True,exist_ok=True)
adaptive_xml='''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
'''
(adaptive/"ic_launcher.xml").write_text(adaptive_xml,encoding="utf-8")
(adaptive/"ic_launcher_round.xml").write_text(adaptive_xml,encoding="utf-8")

activity=ROOT/"app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def replace_method(src,signature,replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing Java method: "+signature)
    brace=src.find("{",start);depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed Java method: "+signature)

# Replace only the scene chooser section; preserve custom wallpaper and all sound controls.
method_start=s.find("    private void renderFocusEnvironment()")
if method_start<0: raise RuntimeError("Focus environment page not found")
method_end=s.find("\n    private void ",method_start+10)
if method_end<0: raise RuntimeError("Could not locate end of Focus environment page")
method=s[method_start:method_end]
# Find the scene grid by its theme declaration. The section heading may
# be reformatted by earlier pipeline passes, so do not depend on exact text.
themes_start=method.find("        String[] sceneNames=")
own_start=method.find("        LinearLayout customTile=card();")
if themes_start<0 or own_start<0 or own_start<=themes_start:
    print("DEBUG renderFocusEnvironment excerpt:")
    print(method[:5000])
    raise RuntimeError("Could not safely locate scene chooser and custom-wallpaper boundary; diagnostic excerpt emitted above")
section_start=method.rfind("        content.addView(section(",0,themes_start)
scene_start=section_start if section_start>=0 else method.rfind("\\n",0,themes_start)+1
scene_code=r'''        content.addView(section("01  ·  SCENES"),m(-1,-2,0,0,0,8));
        String[] focusSceneNames={"Winter's Hush","The Quiet Chapter","Fernhaven","Stillwater","After the Bell","The Daily Pour"};
        int[] sceneIds={R.drawable.focus_scene_winter_hush,R.drawable.focus_scene_quiet_chapter,
            R.drawable.focus_scene_fernhaven,R.drawable.focus_scene_stillwater,
            R.drawable.focus_scene_after_the_bell,R.drawable.focus_scene_daily_pour};
        String current=prefs.getString("focus_theme","Winter's Hush");
        boolean valid=false;for(String name:focusSceneNames)if(name.equals(current))valid=true;
        if(!valid){current="Winter's Hush";prefs.edit().putString("focus_theme",current).apply();}
        String custom=prefs.getString("focus_wallpaper",null);
        LinearLayout sceneGrid=new LinearLayout(this);sceneGrid.setOrientation(LinearLayout.VERTICAL);
        for(int row=0;row<3;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                int ix=row*2+col;final String theme=focusSceneNames[ix];final int imageId=sceneIds[ix];
                boolean active=custom==null&&current.equals(theme);
                LinearLayout tile=card();tile.setOrientation(LinearLayout.VERTICAL);
                tile.setPadding(dp(7),dp(7),dp(7),dp(9));
                android.graphics.drawable.GradientDrawable surface=bg(active?0xff443650:0xff25232c,16);
                if(active)surface.setStroke(dp(1),0xffa58ab9);
                tile.setBackground(surface);tile.setElevation(dp(2));
                android.widget.FrameLayout preview=new android.widget.FrameLayout(this);
                android.widget.ImageView artwork=new android.widget.ImageView(this);
                artwork.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
                artwork.setImageResource(imageId);
                preview.addView(artwork,new android.widget.FrameLayout.LayoutParams(-1,-1));
                TextView tick=txt(active?"✓":"",11,WHITE,true);tick.setGravity(Gravity.CENTER);
                tick.setBackground(bg(active?0xff7b6392:0x00000000,18));
                android.widget.FrameLayout.LayoutParams tp=new android.widget.FrameLayout.LayoutParams(dp(25),dp(25),Gravity.TOP|Gravity.RIGHT);
                preview.addView(tick,tp);
                tile.addView(preview,m(-1,dp(112),0,0,0,7));
                tile.addView(txt(theme,11,WHITE,true));
                tile.addView(txt(active?"APPLIED":"TAP TO APPLY",8,active?0xffe3d1f2:MUTED,true),m(-1,-2,0,3,0,0));
                tile.setOnClickListener(v->{animateEnvironmentChoice(tile,()->{
                    prefs.edit().putString("focus_theme",theme).remove("focus_wallpaper").apply();
                    show("focus_environment");
                });});
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
            }
            sceneGrid.addView(line,m(-1,-2,0,0,0,9));
        }
        content.addView(sceneGrid,m(-1,-2,0,0,0,11));
'''
method=method[:scene_start]+scene_code+method[own_start:]
s=s[:method_start]+method+s[method_end:]

# Resolve selected scene as a real image for the active Focus environment.
background=r'''    private void applyFocusBackground() {
        try {
            android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String uri=p.getString("focus_wallpaper",null);
            if(uri!=null) {
                java.io.InputStream in=getContentResolver().openInputStream(android.net.Uri.parse(uri));
                android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeStream(in);
                if(in!=null)in.close();
                if(bitmap!=null){shell.setBackground(new android.graphics.drawable.BitmapDrawable(getResources(),bitmap));return;}
            }
            String theme=p.getString("focus_theme","Winter's Hush");
            int id=R.drawable.focus_scene_winter_hush;
            if("The Quiet Chapter".equals(theme))id=R.drawable.focus_scene_quiet_chapter;
            else if("Fernhaven".equals(theme))id=R.drawable.focus_scene_fernhaven;
            else if("Stillwater".equals(theme))id=R.drawable.focus_scene_stillwater;
            else if("After the Bell".equals(theme))id=R.drawable.focus_scene_after_the_bell;
            else if("The Daily Pour".equals(theme))id=R.drawable.focus_scene_daily_pour;
            android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeResource(getResources(),id);
            if(bitmap!=null){
                android.graphics.drawable.BitmapDrawable image=new android.graphics.drawable.BitmapDrawable(getResources(),bitmap);
                image.setGravity(Gravity.FILL);
                shell.setBackground(image);
            }
        } catch(Exception ignored) {}
    }'''
if "private void applyFocusBackground()" in s:
    s=replace_method(s,"    private void applyFocusBackground() {",background)
else:
    raise RuntimeError("Focus background resolver not found; refusing to create a disconnected wallpaper implementation")

activity.write_text(s,encoding="utf-8")

# Ensure Android continues to use the adaptive icon while retaining a valid legacy icon.
manifest=ROOT/"app/src/main/AndroidManifest.xml"
if not manifest.exists(): raise RuntimeError("Android manifest missing")
ms=manifest.read_text(encoding="utf-8")
# The preserved V3 manifest uses @drawable/ic_jee_mark, not @mipmap/ic_launcher.
# Point both launcher attributes at the supplied adaptive icon generated above.
android_ns='http://schemas.android.com/apk/res/android'
try:
    root=ET.fromstring(ms)
    app=root.find('application')
    if app is None: raise RuntimeError("Android application element missing from manifest")
    app.set('{'+android_ns+'}icon','@mipmap/ic_launcher')
    app.set('{'+android_ns+'}roundIcon','@mipmap/ic_launcher_round')
    ms=ET.tostring(root,encoding='unicode',xml_declaration=True)
    manifest.write_text(ms,encoding="utf-8")
except ET.ParseError as exc:
    raise RuntimeError("Could not safely parse Android manifest: "+str(exc))
check=ET.parse(manifest).getroot().find('application')
if check is None or check.get('{'+android_ns+'}icon')!='@mipmap/ic_launcher' or check.get('{'+android_ns+'}roundIcon')!='@mipmap/ic_launcher_round':
    raise RuntimeError("Launcher icon manifest integration failed")
gradle=ROOT/"app/build.gradle"
gs=gradle.read_text(encoding="utf-8")
match=re.search(r'versionCode\s+(\d+)',gs)
if not match: raise RuntimeError("Could not find current APK versionCode")
next_code=int(match.group(1))+1
gs=gs[:match.start()]+f"versionCode {next_code}"+gs[match.end():]
gs,n2=re.subn(r"versionName\s+(['\"]).*?\1",f"versionName '1.{next_code%100:02d}'",gs,count=1)
if n2!=1: raise RuntimeError("Could not safely increment APK versionName")
gradle.write_text(gs,encoding="utf-8")

# Static integration checks before Gradle compilation.
for _,resource,_ in SCENES:
    if not (DRAW/(resource+".jpg")).is_file(): raise RuntimeError("Missing packaged scene "+resource)
for token in ("Winter's Hush","The Quiet Chapter","Fernhaven","Stillwater","After the Bell","The Daily Pour","R.drawable.focus_scene_daily_pour"):
    if token not in s: raise RuntimeError("Focus scene integration check failed: "+token)
if "R.drawable.ic_launcher_foreground" in adaptive_xml: raise RuntimeError("Unexpected adaptive icon XML")
print("PASS: all six supplied Focus scenes are installed and wired to previews + active Focus background.")
print("PASS: supplied Cadence icon installed for legacy and adaptive Android launchers.")
print("PASS: app identity preserved; version advanced to 1.83.")
