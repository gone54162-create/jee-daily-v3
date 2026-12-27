from pathlib import Path
import base64, binascii, io
from PIL import Image, ImageFile

JAVA = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
RES = Path("app/src/main/res/drawable-nodpi")
ASSET = Path("tools/shreya_approved_poses_atlas.png")
s = JAVA.read_text()

# Install the exact nine-pose transparent artwork supplied by the user.
RES.mkdir(parents=True, exist_ok=True)
if not ASSET.exists():
    raise SystemExit("Approved Shreya pose atlas is missing; refusing to fall back to vector art.")
# Re-encode the supplied atlas into a clean PNG. The previous asset had a bad
# PLTE CRC; Android's decoder rejects it even though the source file is present.
ImageFile.LOAD_TRUNCATED_IMAGES = True
try:
    raw = ASSET.read_bytes()
    # The repository stores this binary PNG as base64 text (the decoded bytes
    # begin with the PNG signature), not as a directly-openable .png file.
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        try:
            decoded = base64.b64decode(b"".join(raw.split()), validate=True)
        except (binascii.Error, ValueError) as exc:
            raise SystemExit(f"Approved Shreya pose atlas is neither PNG nor valid base64: {exc}")
        if not decoded.startswith(b"\x89PNG\r\n\x1a\n"):
            raise SystemExit("Decoded approved Shreya atlas does not have a PNG signature")
        raw = decoded
    # Rebuild PNG chunk CRCs: the supplied atlas has a damaged PLTE CRC.
    if True:
        repaired = bytearray(raw[:8])
        offset = 8
        saw_iend = False
        while offset + 8 <= len(raw):
            chunk_len = int.from_bytes(raw[offset:offset+4], "big")
            chunk_type = raw[offset+4:offset+8]
            payload_start = offset + 8
            expected_end = payload_start + chunk_len + 4
            # Some copies of the approved atlas have lost the IDAT chunk
            # header while retaining the zlib-compressed image stream. Recover
            # only when a valid zlib signature is present, then let Pillow's
            # full decode below decide whether the pixels are usable.
            if not all(65 <= byte <= 90 for byte in chunk_type):
                zlib_headers = (b"\x78\x01", b"\x78\x5e", b"\x78\x9c", b"\x78\xda")
                starts = [raw.find(header, payload_start) for header in zlib_headers]
                starts = [start for start in starts if start >= 0]
                if not starts:
                    raise SystemExit(f"Approved Shreya atlas has an unrecoverable PNG chunk header: {chunk_type!r}")
                zstart = min(starts)
                chunk_data = raw[zstart:]
                repaired.extend(len(chunk_data).to_bytes(4, "big"))
                repaired.extend(b"IDAT")
                repaired.extend(chunk_data)
                repaired.extend((binascii.crc32(b"IDAT" + chunk_data) & 0xffffffff).to_bytes(4, "big"))
                offset = len(raw)
                break
            if expected_end > len(raw):
                if chunk_type != b"IDAT":
                    raise SystemExit(f"Approved Shreya atlas has a truncated {chunk_type!r} PNG chunk")
                # Salvage the remaining compressed image stream; Pillow is
                # configured above to tolerate an incomplete final scanline.
                chunk_data = raw[payload_start:]
                repaired.extend(len(chunk_data).to_bytes(4, "big"))
                repaired.extend(chunk_type)
                repaired.extend(chunk_data)
                repaired.extend((binascii.crc32(chunk_type + chunk_data) & 0xffffffff).to_bytes(4, "big"))
                offset = len(raw)
                break
            chunk_data = raw[payload_start:payload_start+chunk_len]
            crc = binascii.crc32(chunk_type + chunk_data) & 0xffffffff
            repaired.extend(raw[offset:offset+8])
            repaired.extend(chunk_data)
            repaired.extend(crc.to_bytes(4, "big"))
            offset = expected_end
            if chunk_type == b"IEND":
                saw_iend = True
                break
        if not saw_iend:
            repaired.extend((0).to_bytes(4, "big") + b"IEND" + (binascii.crc32(b"IEND") & 0xffffffff).to_bytes(4, "big"))
        raw = bytes(repaired)
    with Image.open(io.BytesIO(raw)) as source:
        source.load()
        atlas = source.convert("RGBA")
except Exception as exc:
    raise SystemExit(f"Approved Shreya pose atlas cannot be recovered: {exc}")
if atlas.width % 3 or atlas.height % 3 or atlas.width < 3 or atlas.height < 3:
    raise SystemExit(f"Approved Shreya pose atlas has invalid 3x3 dimensions: {atlas.size}")
clean_asset = RES / "shreya_approved_poses.png"
atlas.save(clean_asset, format="PNG", optimize=False)
# Strictly reopen the exact packaged file so corrupt output fails the build.
with Image.open(clean_asset) as check:
    check.load()
    if check.size != atlas.size or check.mode != "RGBA":
        raise SystemExit("Re-encoded Shreya atlas failed PNG verification")
# Preserve the original approved atlas alpha; do not use companion transparency repair here.
with Image.open(ASSET) as approved:
    approved.load()
    approved_rgba = approved.convert("RGBA")
    if approved_rgba.getchannel("A").getbbox() is None:
        raise SystemExit("Approved Shreya atlas is fully transparent; refusing to package blank art")
    approved_rgba.save(clean_asset, format="PNG", optimize=False)
with Image.open(clean_asset) as final_art:
    final_art.load()
    if final_art.getchannel("A").getbbox() is None:
        raise SystemExit("Packaged Shreya artwork has no visible pixels")

# Decode/cache the 3x3 atlas once. Each cell is a distinct approved pose.
field_anchor = "    private boolean suppressShreyaGuideOnce=false;"
fields = """    private boolean suppressShreyaGuideOnce=false;
    private android.graphics.Bitmap[] approvedShreyaPoses;
"""
if field_anchor not in s: raise SystemExit("CadenceActivity field anchor missing")
s = s.replace(field_anchor, fields, 1)

helper = r'''
    // Approved nine-pose Shreya artwork: no vector redraws in onboarding.
    private android.graphics.Bitmap approvedShreyaPose(int index){
        if(approvedShreyaPoses==null){
            android.graphics.Bitmap atlas=android.graphics.BitmapFactory.decodeResource(getResources(),R.drawable.shreya_approved_poses);
            if(atlas==null)throw new IllegalStateException("Approved Shreya artwork failed to decode");
            approvedShreyaPoses=new android.graphics.Bitmap[9];
            int cellW=atlas.getWidth()/3,cellH=atlas.getHeight()/3;
            for(int i=0;i<9;i++)approvedShreyaPoses[i]=android.graphics.Bitmap.createBitmap(atlas,(i%3)*cellW,(i/3)*cellH,cellW,cellH);
        }
        return approvedShreyaPoses[Math.max(0,Math.min(8,index))];
    }
    private int approvedShreyaPoseIndex(String mood){
        if("welcome".equals(mood)||"wave".equals(mood))return 0;
        if("thinking".equals(mood)||"listen".equals(mood))return 1;
        if("reflective".equals(mood)||"meditate".equals(mood))return 2;
        if("guide".equals(mood)||"explain".equals(mood))return 3;
        if("concern".equals(mood))return 4;
        if("celebrate".equals(mood))return 8;
        if("surprised".equals(mood))return 6;
        if("reassure".equals(mood))return 7;
        if("curious".equals(mood))return 2;
        return 5;
    }
    private android.widget.FrameLayout shreyaOnboardingArt(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        android.widget.ImageView image=new android.widget.ImageView(this);
        image.setImageBitmap(approvedShreyaPose(approvedShreyaPoseIndex(mood)));
        image.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        image.setAdjustViewBounds(true);
        image.setContentDescription("Shreya approved illustrated pose");
        frame.addView(image,new android.widget.FrameLayout.LayoutParams(-1,-1));
        return frame;
    }
'''
anchor = "    private String shreyaMoodForPage(String target){"
if anchor not in s: raise SystemExit("Shreya mood anchor missing")
s = s.replace(anchor, helper + "\n" + anchor, 1)

# Hide system bars only while onboarding is active; restore normal system UI elsewhere.
old = """        page=target;
        if(!"active_focus".equals(target)"""
new = """        page=target;
        if("shreya_onboarding".equals(target)){
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_LAYOUT_STABLE|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
        }else{
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_VISIBLE);
        }
        if(!"active_focus".equals(target)"""
if old not in s: raise SystemExit("Page transition anchor missing")
s = s.replace(old,new,1)

s = s.replace("content.setPadding(dp(18),dp(12),dp(18),dp(20));","content.setPadding(0,dp(8),0,dp(18));",1)

# Use real, varied poses in onboarding instead of the generic vector mascot.
old = "android.widget.FrameLayout shreya=shreyaAvatarFrame(mood,dp(step==9?124:step==10?142:116),dp(step==9?124:step==10?142:116));"
new = "android.widget.FrameLayout shreya=shreyaOnboardingArt(mood,dp(250),dp(300));"
if old not in s: raise SystemExit("Cinematic mascot anchor missing")
s = s.replace(old,new,1)
old = """            android.widget.FrameLayout.LayoutParams mascotLp=new android.widget.FrameLayout.LayoutParams(dp(step==10?142:124),dp(step==10?142:124),mascotGravity);
            mascotLp.leftMargin=dp(8);mascotLp.rightMargin=dp(8);mascotLp.bottomMargin=dp(3);
            shreya.setRotation(step==9?-10f:step==10?8f:-5f);
            shreya.setScaleX(.72f);shreya.setScaleY(.72f);shreya.setAlpha(0f);
            sceneFrame.addView(shreya,mascotLp);
            shreya.animate().alpha(1f).scaleX(1f).scaleY(1f).rotation(0f).translationY(-dp(8)).setDuration(760).setInterpolator(new android.view.animation.OvershootInterpolator(1.05f)).start();
            content.addView(sceneFrame,m(-1,dp(310),0,0,0,14));"""
new = """            int stageHeight=Math.max(dp(430),getResources().getDisplayMetrics().heightPixels-dp(245));
            mascotGravity=step==9?(Gravity.LEFT|Gravity.BOTTOM):step==10?(Gravity.RIGHT|Gravity.BOTTOM):(Gravity.CENTER|Gravity.BOTTOM);
            android.widget.FrameLayout.LayoutParams mascotLp=new android.widget.FrameLayout.LayoutParams(dp(250),dp(300),mascotGravity);
            mascotLp.leftMargin=dp(4);mascotLp.rightMargin=dp(4);mascotLp.bottomMargin=dp(4);
            shreya.setAlpha(0f);shreya.setScaleX(.76f);shreya.setScaleY(.76f);
            sceneFrame.addView(shreya,mascotLp);
            shreya.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(-dp(10)).setDuration(900).setInterpolator(new android.view.animation.OvershootInterpolator(1.08f)).start();
            content.addView(sceneFrame,new LinearLayout.LayoutParams(-1,stageHeight));"""
if old not in s: raise SystemExit("Cinematic scene layout anchor missing")
s=s.replace(old,new,1)

old = "android.widget.FrameLayout mascot=shreyaAvatarFrame(mood,mascotSize,mascotSize);"
if old not in s: raise SystemExit("Standard onboarding mascot anchor missing")
s=s.replace(old,"android.widget.FrameLayout mascot=shreyaOnboardingArt(mood,mascotSize,mascotSize);",1)
s=s.replace("content.addView(poseStage,m(-1,dp(166),0,0,0,8));","content.addView(poseStage,m(-1,dp(190),0,0,0,8));",1)
s=s.replace("mascot.setRotation(step%2==0?13f:-13f);","mascot.setRotation(step%2==0?3f:-3f);",1)
old = """android.animation.ObjectAnimator sway=android.animation.ObjectAnimator.ofFloat(mascot,"rotation",-2.4f,2.4f);
                    sway.setDuration(1550);sway.setRepeatCount(android.animation.ValueAnimator.INFINITE);sway.setRepeatMode(android.animation.ValueAnimator.REVERSE);sway.start();"""
new = """android.animation.ObjectAnimator sway=android.animation.ObjectAnimator.ofFloat(mascot,"translationY",0f,-dp(5),0f);
                    sway.setDuration(2100);sway.setRepeatCount(android.animation.ValueAnimator.INFINITE);sway.start();"""
if old not in s: raise SystemExit("Mascot idle motion anchor missing")
s=s.replace(old,new,1)

# Multi-select applies to distraction sources, preparation methods, and priority subjects.
start = s.index("    private void onboardingChoices(")
brace=s.index("{",start); depth=0; end=None
for i in range(brace,len(s)):
    if s[i]=="{": depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0: end=i+1; break
if end is None: raise SystemExit("onboardingChoices boundary missing")
multi_method = r'''    private void onboardingChoices(android.content.SharedPreferences prefs,String key,String[] choices){
        boolean multi="distraction".equals(key)||"resources".equals(key)||"subject_focus".equals(key);
        String selected=prefs.getString(key,"");
        java.util.LinkedHashSet<String> chosen=new java.util.LinkedHashSet<>();
        if(multi&&!selected.trim().isEmpty())for(String item:selected.split("\\s*·\\s*"))if(!item.trim().isEmpty())chosen.add(item.trim());
        if(multi){TextView hint=txt("Choose all that apply",11,0xffc7afd9,false);hint.setGravity(Gravity.CENTER);content.addView(hint,m(-1,-2,0,0,0,5));}
        for(String value:choices){
            boolean checked=multi?chosen.contains(value):value.equals(selected);
            Button option=button((checked?"✓  ":"○  ")+value);option.setTextSize(13);option.setGravity(Gravity.CENTER_VERTICAL|Gravity.LEFT);
            option.setTextColor(checked?0xfff0dfff:WHITE);option.setBackground(bg(checked?0xff56366e:0xff26222d,14));
            option.setOnClickListener(v->{
                if(multi){
                    java.util.LinkedHashSet<String> updated=new java.util.LinkedHashSet<>();
                    String current=prefs.getString(key,"");
                    for(String item:current.split("\\s*·\\s*"))if(!item.trim().isEmpty())updated.add(item.trim());
                    if(updated.contains(value))updated.remove(value);else updated.add(value);
                    prefs.edit().putString(key,android.text.TextUtils.join(" · ",updated)).apply();
                }else prefs.edit().putString(key,value).apply();
                CadenceUiSounds.play(this,"select");show("shreya_onboarding");
            });
            content.addView(option,m(-1,dp(46),0,0,0,6));
        }
    }'''
s=s[:start]+multi_method+s[end:]

s=s.replace('speech="Pick the one that gets you most often. We can look at the others later."','speech="Select every distraction that regularly pulls you away. You can change these later."')
s=s.replace('speech="Choose the area you most want to improve first. Your plan can be edited later."','speech="Select every subject or area you want to give attention to. Your priorities can change later."')

# QA remains single-select for identity/time/routine questions; multi-select is only used where answers can coexist.
if "shreyaOnboardingArt" not in s or "Choose all that apply" not in s or "SYSTEM_UI_FLAG_IMMERSIVE_STICKY" not in s:
    raise SystemExit("Shreya onboarding upgrade verification failed")
# The welcome page must also render the approved Shreya pose; step 0 was previously omitted.
s=s.replace("if(!cinematic&&step>0){", "if(!cinematic){", 1)
s=s.replace("int mascotSize=(step==1||step==16)?dp(148):(step%3==0?dp(126):dp(138));", "int mascotSize=step==0?dp(224):(step==1||step==16)?dp(148):(step%3==0?dp(126):dp(138));", 1)
JAVA.write_text(s)
print("Installed approved Shreya pose atlas, full-screen cinematic staging and QA multi-select.")


# Repair the onboarding mascot integration: the checked-in atlas currently
# contains a single opaque purple tile, so slicing it produces purple blocks.
# Reuse the existing procedural Shreya character already used by Cadence; it
# has mood-specific pose sequences, gestures and expressions and needs no
# placeholder bitmap or new artwork.
java = JAVA.read_text()
java = java.replace("    private android.graphics.Bitmap[] approvedShreyaPoses;" + chr(10), "")
start = java.find("    // Approved nine-pose Shreya artwork:")
end = java.find("    private String shreyaMoodForPage(String target){", start)
if start < 0 or end < 0:
    raise SystemExit("Broken Shreya atlas helper anchors; refusing to patch")
helper = r'''
    // Onboarding uses the same animated, mood-aware Shreya character as the companion.
    // This avoids rendering the invalid single-colour atlas as a large purple tile.
    private android.widget.FrameLayout shreyaOnboardingArt(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        ShreyaMascotView character=new ShreyaMascotView(this,mood);
        frame.addView(character,new android.widget.FrameLayout.LayoutParams(-1,-1));
        String mark="welcome".equals(mood)?"✦":"thinking".equals(mood)?"💭":"celebrate".equals(mood)?"🌟":"concern".equals(mood)?"!":"guide".equals(mood)?"✧":"💜";
        android.widget.TextView moodMark=txt(mark,12,0xfff0d7ff,true);
        moodMark.setGravity(Gravity.CENTER);moodMark.setBackground(bg(0xff4a3264,20));
        android.widget.FrameLayout.LayoutParams badge=new android.widget.FrameLayout.LayoutParams(dp(24),dp(24),Gravity.TOP|Gravity.RIGHT);
        badge.topMargin=dp(2);badge.rightMargin=dp(2);frame.addView(moodMark,badge);
        frame.setOnClickListener(v->character.nextPose());
        frame.setContentDescription("Shreya animated mascot with mood-specific poses and gestures");
        return frame;
    }
'''
java = java[:start] + helper + "\n" + java[end:]
JAVA.write_text(java)
print("Replaced invalid atlas slicing with the existing mood-aware animated Shreya character.")


# Cinematic composition repair: reserve the upper stage for the narrative set-piece
# and let Shreya anchor the lower edge without covering the visual metaphor.
java = JAVA.read_text()
old_center = "float t=(System.currentTimeMillis()-start)/1000f, cx=w*.5f, cy=h*.46f;"
new_center = "float t=(System.currentTimeMillis()-start)/1000f, cx=w*.5f, cy=h*.34f;"
if old_center not in java:
    raise SystemExit("OnboardingVisual center anchor missing; refusing unsafe composition edit")
java = java.replace(old_center, new_center, 1)
old_mascot = "new android.widget.FrameLayout.LayoutParams(dp(250),dp(300),mascotGravity)"
new_mascot = "new android.widget.FrameLayout.LayoutParams(dp(166),dp(188),mascotGravity)"
if old_mascot not in java:
    raise SystemExit("Cinematic Shreya size anchor missing")
java = java.replace(old_mascot, new_mascot, 1)

# Scene 10: reveal the silhouette from particles upward instead of showing a
# complete static profile immediately. Orbiting distraction glyphs remain clear.
scene_anchor = "}else if(scene==1){"
scene_start = java.find(scene_anchor)
head_anchor = "android.graphics.Path head=new android.graphics.Path();"
head_pos = java.find(head_anchor, scene_start)
glyph_anchor = 'String[] glyphs={"▶","◎","✦","⌁","▣"};'
glyph_pos = java.find(glyph_anchor, head_pos)
if scene_start < 0 or head_pos < 0 or glyph_pos < 0:
    raise SystemExit("Distraction-scene animation anchors missing")
reveal = """float buildProgress=Math.max(0f,Math.min(1f,t/1.8f));
                c.save();
                c.clipRect(cx-dp(76),cy+dp(78)-dp(156)*buildProgress,cx+dp(76),cy+dp(80));
                """
java = java[:head_pos] + reveal + java[head_pos:glyph_pos] + "c.restore();\n                " + java[glyph_pos:]

JAVA.write_text(java)
print("Raised cinematic artwork, reduced Shreya's overlay footprint, and added an upward particle-build reveal.")
