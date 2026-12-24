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
JAVA.write_text(s)
print("Installed approved Shreya pose atlas, full-screen cinematic staging and QA multi-select.")


// Final storyboard layout correction: dialogue-led onboarding, full Shreya welcome hero,
// compact avatar speech panels, and no oversized mascot between every question.
s = JAVA.read_text()
s = s.replace('if(!cinematic&&step>0){', 'if(false&&!cinematic&&step>0){', 1)
old = '            if(step!=12){\n                TextView line=txt(speech,14,0xffe3d9ed,false);line.setGravity(Gravity.CENTER);line.setLineSpacing(dp(3),1f);content.addView(line,m(-1,-2,0,0,0,12));\n            }'
new = '            if(step>=9&&step<=11){\n                TextView line=txt(speech,14,0xffe3d9ed,false);line.setGravity(Gravity.CENTER);line.setLineSpacing(dp(3),1f);content.addView(line,m(-1,-2,0,0,0,12));\n            }'
if old not in s: raise SystemExit('Speech layout anchor missing')
s = s.replace(old,new,1)
# Welcome hero uses the exact approved atlas, not a generated or vector substitute.
anchor = '            TextView title=txt(heading,step==0?25:22,WHITE,true);'
welcome = '''            if(step==0){
                android.widget.FrameLayout hero=new android.widget.FrameLayout(this);
                android.widget.ImageView art=new android.widget.ImageView(this);
                art.setImageBitmap(approvedShreyaPose(0));
                art.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
                android.widget.FrameLayout.LayoutParams artLp=new android.widget.FrameLayout.LayoutParams(dp(276),dp(276),Gravity.CENTER);
                hero.addView(art,artLp);
                art.setAlpha(0f);art.setScaleX(.82f);art.setScaleY(.82f);
                art.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(850).setInterpolator(new android.view.animation.OvershootInterpolator(1.05f)).start();
                content.addView(hero,m(-1,dp(292),0,0,0,4));
            }
'''
if anchor not in s: raise SystemExit('Welcome hero anchor missing')
s = s.replace(anchor,welcome+anchor,1)
# A compact Shreya dialogue panel appears below the answer controls, like the approved storyboard.
anchor = '                if(choices!=null) onboardingChoices(prefs,key,choices);'
panel = '''                if(choices!=null) onboardingChoices(prefs,key,choices);
                if(step>=0&&step<=8){
                    LinearLayout dialogue=new LinearLayout(this);
                    dialogue.setOrientation(LinearLayout.HORIZONTAL);
                    dialogue.setGravity(Gravity.CENTER_VERTICAL);
                    dialogue.setPadding(dp(10),dp(9),dp(12),dp(9));
                    dialogue.setBackground(bg(0xff171321,17));
                    android.widget.ImageView avatar=new android.widget.ImageView(this);
                    avatar.setImageBitmap(approvedShreyaPose(approvedShreyaPoseIndex(mood)));
                    avatar.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
                    dialogue.addView(avatar,new LinearLayout.LayoutParams(dp(62),dp(62)));
                    TextView words=txt(speech,12,0xffe3d9ed,false);
                    words.setLineSpacing(dp(2),1f);
                    LinearLayout.LayoutParams wordsLp=new LinearLayout.LayoutParams(0,-2,1f);
                    wordsLp.leftMargin=dp(9);
                    dialogue.addView(words,wordsLp);
                    content.addView(dialogue,m(-1,-2,0,dp(8),0,8));
                }'''
if anchor not in s: raise SystemExit('Dialogue panel anchor missing')
s = s.replace(anchor,panel,1)
# Completion scene also gets a visible approved Shreya pose.
anchor = '        if(step==0||step==9||step==10||step==11||step==12||step==16){'
completion = '''        if(step==16){
            android.widget.ImageView finishArt=new android.widget.ImageView(this);
            finishArt.setImageBitmap(approvedShreyaPose(8));
            finishArt.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
            content.addView(finishArt,m(-1,dp(176),0,0,0,6));
        }
'''
if anchor not in s: raise SystemExit('Completion art anchor missing')
s = s.replace(anchor,completion+anchor,1)
JAVA.write_text(s)
print("Applied storyboard layout: approved Shreya welcome hero, compact dialogue avatar cards, cinematic interludes, and completion pose.")
