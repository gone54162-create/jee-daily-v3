from pathlib import Path
import re

p=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# Generate a standalone Cadence intro backdrop: near-black charcoal with a restrained violet aura.
from PIL import Image, ImageFilter
import math, random
random.seed(41)
asset=Path("android-project/app/src/main/res/drawable-nodpi/cadence_intro_bg.png")
asset.parent.mkdir(parents=True,exist_ok=True)
W,H=1080,1920
im=Image.new("RGB",(W,H))
pix=im.load()
for y in range(H):
    for x in range(W):
        nx=(x-W*.51)/(W*.72); ny=(y-H*.48)/(H*.62)
        r=math.sqrt(nx*nx+ny*ny)
        glow=max(0.0,1.0-r)
        lower=max(0.0,1.0-abs((y-H*.72)/(H*.55)))
        grain=random.uniform(-1.6,1.6)
        pix[x,y]=(max(0,min(255,int(7+7*glow+2*lower+grain))),
                  max(0,min(255,int(6+3*glow+1.5*lower+grain))),
                  max(0,min(255,int(13+22*glow+13*lower+grain))))
# Broad, soft violet light bloom; no character, text, objects or scenery.
bloom=Image.new("RGBA",(W,H),(0,0,0,0)); bp=bloom.load()
for y in range(H):
    for x in range(W):
        nx=(x-W*.50)/(W*.50); ny=(y-H*.52)/(H*.42)
        d=math.sqrt(nx*nx+ny*ny)
        a=int(62*math.exp(-d*d*3.1))
        bp[x,y]=(91,43,151,a)
bloom=bloom.filter(ImageFilter.GaussianBlur(42))
im=Image.alpha_composite(im.convert("RGBA"),bloom).convert("RGB")
im.save(asset,"PNG",optimize=True)
if asset.stat().st_size<50000: raise SystemExit("Intro backdrop generation failed")

# Locate the actual four-chapter QA renderer by its fixed 16-question clamp.
marker='Math.min(15,p.getInt("step",0))'
pos=s.find(marker)
if pos<0:
    raise SystemExit("Could not locate the 16-question QA renderer.")
start=s.rfind("private void ",0,pos)
if start<0:
    raise SystemExit("Could not locate QA renderer declaration.")
brace=s.find("{",start)
if brace<0 or brace>pos:
    raise SystemExit("Could not locate QA renderer body.")
intro=r"""
    private void renderCadenzaIntro(){
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        FrameLayout root=new FrameLayout(this);
        root.setBackgroundColor(0xff090711);
        ImageView backdrop=new ImageView(this);
        backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int bgId=getResources().getIdentifier("cadence_intro_bg","drawable",getPackageName());
        if(bgId==0)throw new IllegalStateException("Missing standalone Cadence intro backdrop");
        backdrop.setImageResource(bgId);
        root.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));
        View shade=new View(this);
        shade.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x26080612,0x35080612,0x98080612,0xe8080610}));
        root.addView(shade,new FrameLayout.LayoutParams(-1,-1));
        // A restrained violet radial aura sits behind Shreya as a separate layer.
        android.graphics.drawable.GradientDrawable auraPaint=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x9b7c45c4,0x554d287e,0x00201230});
        auraPaint.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        auraPaint.setGradientType(android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT);
        auraPaint.setGradientRadius(dp(190));
        View auraView=new View(this);auraView.setBackground(auraPaint);
        FrameLayout.LayoutParams auraLp=new FrameLayout.LayoutParams(dp(330),dp(390),Gravity.CENTER);
        auraLp.topMargin=dp(75);root.addView(auraView,auraLp);

        FrameLayout actor=shreyaAvatarFrame("welcome",260,300);
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.CENTER);
        actorLp.topMargin=dp(72);root.addView(actor,actorLp);
        float startX=-getResources().getDisplayMetrics().widthPixels-dp(280);
        actor.setAlpha(0f);actor.setTranslationX(startX);actor.setTranslationY(dp(8));actor.setRotation(-3f);
        android.animation.ObjectAnimator runX=android.animation.ObjectAnimator.ofFloat(actor,"translationX",startX,startX*.72f,startX*.34f,0f);
        runX.setDuration(1150);runX.setInterpolator(new android.view.animation.DecelerateInterpolator(1.15f));
        android.animation.ObjectAnimator runY=android.animation.ObjectAnimator.ofFloat(actor,"translationY",dp(8),dp(-18),dp(5),dp(-10),0f);
        runY.setDuration(1150);runY.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        actor.animate().alpha(1f).rotation(0f).setDuration(500).start();runX.start();runY.start();

        FrameLayout bubble=new FrameLayout(this);
        android.graphics.drawable.GradientDrawable skin=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xe9eee5f5,0xd9cbbbdc});
        skin.setCornerRadius(dp(28));skin.setStroke(dp(1),0xffd7b8f1);bubble.setBackground(skin);bubble.setElevation(dp(12));
        TextView introText=txt("Hey! I'm Shreya. I'll help you understand your habits, attention and the patterns behind your day. No judgement — just honest answers so Cadence can fit you better.",14,0xff241b30,false);
        introText.setGravity(Gravity.CENTER);introText.setLineSpacing(dp(2),1.02f);introText.setPadding(dp(17),dp(14),dp(17),dp(14));
        bubble.addView(introText,new FrameLayout.LayoutParams(-1,-2));
        FrameLayout.LayoutParams bubbleLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        bubbleLp.setMargins(dp(20),dp(44),dp(20),0);root.addView(bubble,bubbleLp);
        bubble.setAlpha(0f);bubble.setTranslationY(dp(10));
        bubble.animate().alpha(1f).translationY(0f).setStartDelay(550).setDuration(520).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        android.animation.ObjectAnimator wobble=android.animation.ObjectAnimator.ofFloat(bubble,"rotation",-0.65f,0.65f);
        wobble.setDuration(3200);wobble.setRepeatCount(-1);wobble.setRepeatMode(android.animation.ValueAnimator.REVERSE);
        wobble.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());wobble.start();

        LinearLayout dock=new LinearLayout(this);dock.setOrientation(LinearLayout.VERTICAL);dock.setPadding(dp(13),dp(11),dp(13),dp(10));
        android.graphics.drawable.GradientDrawable dockSkin=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xe51e1928,0xf20d0b13});
        dockSkin.setCornerRadius(dp(22));dockSkin.setStroke(dp(1),0xff59476d);dock.setBackground(dockSkin);
        TextView startButton=txt("LET'S BEGIN  →",13,0xfff5eaff,true);
        startButton.setGravity(Gravity.CENTER);startButton.setPadding(dp(12),dp(13),dp(12),dp(13));
        android.graphics.drawable.GradientDrawable buttonSkin=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,new int[]{0xff67468b,0xff39264f});
        buttonSkin.setCornerRadius(dp(15));buttonSkin.setStroke(dp(1),0xffb38bdd);startButton.setBackground(buttonSkin);
        startButton.setOnClickListener(v->{prefs.edit().putBoolean("intro_seen",true).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");});
        dock.addView(startButton,new LinearLayout.LayoutParams(-1,dp(48)));
        FrameLayout.LayoutParams dockLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);
        dockLp.setMargins(dp(12),0,dp(12),dp(12));root.addView(dock,dockLp);
        content.addView(root,new LinearLayout.LayoutParams(-1,getResources().getDisplayMetrics().heightPixels));
    }
"""
if "private void renderCadenzaIntro()" not in s:
    s=s[:start]+intro+"\n    "+s[start:]
# Re-find the renderer after inserting the intro helper.
pos=s.find(marker)
start=s.rfind("private void ",0,pos)
brace=s.find("{",start)
guard='''if(!getSharedPreferences("cadence_shreya",MODE_PRIVATE).getBoolean("intro_seen",false)){renderCadenzaIntro();return;}'''
if guard not in s[brace:brace+500]:
    s=s[:brace+1]+"\n        "+guard+"\n"+s[brace+1:]
if "I'm Shreya." not in s or 'putBoolean("intro_seen",true)' not in s:
    raise SystemExit("Shreya introduction acceptance check failed")
p.write_text(s)
print("PASS: first-launch Shreya introduction added before the four-chapter QA flow.")
