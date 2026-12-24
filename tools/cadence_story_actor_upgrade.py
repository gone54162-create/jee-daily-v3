from pathlib import Path
import re

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()

old = '''        View shade=new View(this);shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x18000000,0x48080610,0xe908070d,0xff08070d}));stage.addView(shade,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout top=new LinearLayout(this);'''
new = '''        View shade=new View(this);shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x18000000,0x28080610,0xa908070d,0xe808070d}));stage.addView(shade,new FrameLayout.LayoutParams(-1,-1));
        // Put Shreya inside the scene as a performing character, not only inside the dialogue card.
        FrameLayout actor=shreyaAvatarFrame(moods[scene[0]],196,218);
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(196),dp(218),Gravity.CENTER_HORIZONTAL|Gravity.CENTER_VERTICAL);
        actorLp.topMargin=dp(-28);actorLp.bottomMargin=dp(54);stage.addView(actor,actorLp);
        actor.setAlpha(0f);actor.setScaleX(.72f);actor.setScaleY(.72f);actor.setTranslationY(dp(42));
        actor.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(dp(4)).setStartDelay(180).setDuration(950).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        float[] actorX={-dp(36),dp(38),-dp(12),dp(34),0};
        float[] actorTilt={-2.5f,2.2f,-1.4f,2.8f,0f};
        ObjectAnimator actorDrift=ObjectAnimator.ofFloat(actor,"translationX",actorX[scene[0]],-actorX[scene[0]]*.42f,actorX[scene[0]]*.18f);
        actorDrift.setDuration(7600);actorDrift.setRepeatCount(-1);actorDrift.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorDrift.setInterpolator(new AccelerateDecelerateInterpolator());actorDrift.start();
        ObjectAnimator actorTurn=ObjectAnimator.ofFloat(actor,"rotation",actorTilt[scene[0]],-actorTilt[scene[0]],actorTilt[scene[0]]*.35f);
        actorTurn.setDuration(5400);actorTurn.setRepeatCount(-1);actorTurn.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorTurn.setInterpolator(new AccelerateDecelerateInterpolator());actorTurn.start();
        LinearLayout top=new LinearLayout(this);'''
if old in s:
    s = s.replace(old,new,1)
elif 'Put Shreya inside the scene as a performing character' not in s:
    raise SystemExit("Story actor insertion anchor missing")

old = '''        LinearLayout dialogueCard=new LinearLayout(this);dialogueCard.setOrientation(LinearLayout.HORIZONTAL);dialogueCard.setGravity(Gravity.CENTER_VERTICAL);dialogueCard.setPadding(dp(14),dp(12),dp(16),dp(14));'''
new = '''        LinearLayout dialogueCard=new LinearLayout(this);dialogueCard.setOrientation(LinearLayout.VERTICAL);dialogueCard.setGravity(Gravity.CENTER_VERTICAL);dialogueCard.setPadding(dp(17),dp(13),dp(17),dp(15));'''
if old in s: s=s.replace(old,new,1)
elif 'dialogueCard.setOrientation(LinearLayout.VERTICAL)' not in s: raise SystemExit("Dialogue layout anchor missing")

old = '''        FrameLayout avatar=shreyaAvatarFrame(moods[scene[0]],112,124);LinearLayout.LayoutParams avatarLp=new LinearLayout.LayoutParams(dp(112),dp(124));avatarLp.rightMargin=dp(10);dialogueCard.addView(avatar,avatarLp);
        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);copy.setGravity(Gravity.CENTER_VERTICAL);'''
new = '''        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);copy.setGravity(Gravity.CENTER_VERTICAL);'''
if old in s: s=s.replace(old,new,1)
elif 'FrameLayout avatar=shreyaAvatarFrame(moods[scene[0]],112,124)' in s: raise SystemExit("Could not remove duplicate card avatar")
old = '''dialogueCard.addView(copy,new LinearLayout.LayoutParams(0,-2,1f));'''
new = '''dialogueCard.addView(copy,new LinearLayout.LayoutParams(-1,-2));'''
if old in s: s=s.replace(old,new,1)
elif 'dialogueCard.addView(copy,new LinearLayout.LayoutParams(-1,-2));' not in s: raise SystemExit("Dialogue copy width anchor missing")

# Start the score at the musical act belonging to the displayed chapter.
old = '''        playCinematicScore();nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,dp(16));'''
new = '''        playCinematicScore();if(cinematicScore!=null){try{cinematicScore.seekTo(Math.min(40000,Math.max(0,getSharedPreferences("cadence_shreya",MODE_PRIVATE).getInt("story_step",0)*8000)));}catch(Exception ignored){}}nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,dp(16));'''
if old in s: s=s.replace(old,new,1)
elif 'cinematicScore.seekTo(Math.min(40000' not in s: raise SystemExit("Score chapter cue anchor missing")

p.write_text(s)
g=Path("app/build.gradle")
t=g.read_text()
t,n1=re.subn(r'versionCode\\s+\\d+','versionCode 42',t,count=1)
t,n2=re.subn(r"versionName\\s+(['\\"])[^'\\"]+\\1","versionName '1.42'",t,count=1)
if n1!=1 or n2!=1: raise SystemExit("Cadence build version bump failed")
g.write_text(t)
print("Shreya scene actor choreography applied")
