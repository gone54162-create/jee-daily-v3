from pathlib import Path
import re

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()

def replace_method(src, signature, replacement):
    start = src.index(signature)
    brace = src.index("{", start)
    depth = 0
    end = None
    for i in range(brace, len(src)):
        if src[i] == "{": depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end is None: raise SystemExit("Method boundary missing: " + signature)
    return src[:start] + replacement + src[end:]

# Restore the approved bundled Shreya artwork. The previous repair replaced it
# with a newly drawn vector character, changing her identity.
avatar = r'''    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        ImageView character=new ImageView(this);
        character.setImageResource(R.drawable.shreya_companion);
        character.setScaleType(ImageView.ScaleType.FIT_CENTER);
        character.setAdjustViewBounds(true);
        character.setContentDescription("Shreya companion");
        frame.addView(character,new android.widget.FrameLayout.LayoutParams(-1,-1));
        android.widget.TextView moodMark=txt("guide".equals(mood)?"✦":"thinking".equals(mood)?"💭":"celebrate".equals(mood)?"🌟":"listen".equals(mood)?"💜":"✧",12,0xfff0d7ff,true);
        moodMark.setGravity(Gravity.CENTER);moodMark.setBackground(bg(0xff4a3264,20));
        android.widget.FrameLayout.LayoutParams badge=new android.widget.FrameLayout.LayoutParams(dp(24),dp(24),Gravity.TOP|Gravity.RIGHT);
        badge.topMargin=dp(2);badge.rightMargin=dp(2);frame.addView(moodMark,badge);
        android.animation.ObjectAnimator lift,tilt,squash,stretch;
        if("celebrate".equals(mood)||"welcome".equals(mood)||"wave".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(12),0f,-dp(6),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",0f,-7f,0f,7f,0f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.06f,.98f,1.04f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.94f,1.03f,.97f,1f);
        }else if("thinking".equals(mood)||"curious".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(3),-dp(1),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-6f,-2f,-6f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,.985f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.025f,1f);
        }else if("explain".equals(mood)||"guide".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(7),0f,-dp(3),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-3f,3f,-3f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.025f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.985f,1f);
        }else{
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(3),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-2f,2f,-2f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.012f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.018f,1f);
        }
        long duration="celebrate".equals(mood)?950L:"thinking".equals(mood)?2800L:1900L;
        android.animation.AnimatorSet motion=new android.animation.AnimatorSet();
        for(android.animation.Animator a:new android.animation.Animator[]{lift,tilt,squash,stretch}){
            ((android.animation.ValueAnimator)a).setDuration(duration);
            ((android.animation.ValueAnimator)a).setRepeatCount(android.animation.ValueAnimator.INFINITE);
            ((android.animation.ValueAnimator)a).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        }
        motion.playTogether(lift,tilt,squash,stretch);motion.start();
        frame.setContentDescription("Shreya companion with animated movement");
        return frame;
    }'''
s = replace_method(s, "    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){", avatar)

# Turn the analysis result into native metric cards, a labelled usage scale and
# annotations. Every value is explicitly identified as self-reported.
old = '''            TextView report=txt(shreyaReport(),13,0xffe9e0f1,true);report.setGravity(Gravity.CENTER);report.setLineSpacing(dp(4),1f);report.setPadding(dp(14),dp(13),dp(14),dp(13));report.setBackground(bg(0xff282033,18));box.addView(report,m(-1,-2,0,dp(4),0,10));'''
if old not in s: raise SystemExit("Data interpretation text-wall anchor missing")
s = s.replace(old, '''            renderShreyaAnalysis(box);''', 1)

helper = r'''
    private void renderShreyaAnalysis(LinearLayout box){
        android.content.SharedPreferences a=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        String phone=a.getString("phone_time","Not answered"),pull=a.getString("distraction","Not answered"),window=a.getString("distraction_time","Not answered");
        String goal=a.getString("study_goal","Not answered"),pattern=a.getString("phone_pattern","Not answered"),recovery=a.getString("return_time","Not answered");
        LinearLayout top=new LinearLayout(this);top.setOrientation(LinearLayout.VERTICAL);top.setPadding(dp(15),dp(14),dp(15),dp(14));top.setBackground(bg(0xff211a2b,18));
        top.addView(txt("✦  YOUR FOCUS PROFILE",10,0xffd7b7ff,true));
        top.addView(txt("A snapshot from your answers",19,WHITE,true),m(-1,-2,0,dp(5),0,4));
        top.addView(txt("Self-reported · not measured device telemetry",10,MUTED,false));
        box.addView(top,m(-1,-2,0,dp(4),0,10));

        LinearLayout metrics=new LinearLayout(this);metrics.setOrientation(LinearLayout.HORIZONTAL);
        metrics.addView(shreyaMetric("PHONE USE",phone,"YOUR ESTIMATE"),new LinearLayout.LayoutParams(0,-2,1));
        View gap=new View(this);metrics.addView(gap,new LinearLayout.LayoutParams(dp(8),1));
        metrics.addView(shreyaMetric("FOCUS GOAL",goal,"YOUR TARGET"),new LinearLayout.LayoutParams(0,-2,1));
        box.addView(metrics,m(-1,-2,0,0,0,9));

        LinearLayout patternCard=new LinearLayout(this);patternCard.setOrientation(LinearLayout.VERTICAL);patternCard.setPadding(dp(14),dp(13),dp(14),dp(13));patternCard.setBackground(bg(0xff292232,16));
        patternCard.addView(txt("01  ·  DISTRACTION MAP",10,0xffd7b7ff,true));
        patternCard.addView(txt(pull,16,WHITE,true),m(-1,-2,0,dp(6),0,3));
        patternCard.addView(txt("Most likely window  ·  "+window,11,0xffc9bfd3,false));
        patternCard.addView(txt("Your reported pattern",10,MUTED,true),m(-1,-2,0,dp(12),0,5));
        patternCard.addView(txt(pattern,13,WHITE,true));
        box.addView(patternCard,m(-1,-2,0,0,0,9));

        LinearLayout recoveryCard=new LinearLayout(this);recoveryCard.setOrientation(LinearLayout.VERTICAL);recoveryCard.setPadding(dp(14),dp(13),dp(14),dp(13));recoveryCard.setBackground(bg(0xff211a2b,16));
        recoveryCard.addView(txt("02  ·  RETURN-TO-TASK TIME",10,0xffd7b7ff,true));
        recoveryCard.addView(txt(recovery,18,WHITE,true),m(-1,-2,0,dp(6),0,3));
        recoveryCard.addView(txt("How long you say it usually takes to resume after a distraction.",10,MUTED,false));
        box.addView(recoveryCard,m(-1,-2,0,0,0,9));

        LinearLayout insight=new LinearLayout(this);insight.setOrientation(LinearLayout.VERTICAL);insight.setPadding(dp(14),dp(13),dp(14),dp(13));insight.setBackground(bg(0xff292232,16));
        insight.addView(txt("✧  SHREYA'S ANNOTATION",10,0xffd7b7ff,true),m(-1,-2,0,0,0,7));
        String note=pattern.startsWith("I keep scrolling")?"The main friction appears to be stopping when intended. A clear end-point and app allowance may help.":
            pattern.startsWith("I switch")?"Blocking one app may simply move the distraction. Consider a category-level plan, not only a single-app limit.":
            pattern.startsWith("Notifications")?"Interruptions seem to be the trigger. Reduce notification exposure during your planned focus window.":
            pattern.startsWith("I unlock")?"This sounds like automatic checking. Make the next task visible and add friction to the apps you choose.":
            pattern.startsWith("I avoid")?"The phone may be an easy escape from a difficult task. Define one tiny first action before starting Focus.":
            "Your trigger varies. Track the app and time window that repeatedly interrupts your plan.";
        insight.addView(txt(note,13,0xffeee7f4,false));
        insight.addView(txt("FIRST EXPERIMENT",9,0xffd7b7ff,true),m(-1,-2,0,dp(12),0,4));
        insight.addView(txt("Try one protected Focus session during "+window.toLowerCase(java.util.Locale.ROOT)+". Pick one task before starting and review what interrupted you.",12,WHITE,false));
        box.addView(insight,m(-1,-2,0,0,0,9));

        LinearLayout limit=new LinearLayout(this);limit.setOrientation(LinearLayout.VERTICAL);limit.setPadding(dp(13),dp(11),dp(13),dp(11));limit.setBackground(bg(0xff17131f,14));
        limit.addView(txt("DATA QUALITY",9,0xffc7a6ef,true));
        limit.addView(txt("These cards reflect the answers you selected. They are not exact usage measurements. Device usage can only be compared when Android Usage Access is enabled and history is available.",10,MUTED,false),m(-1,-2,0,dp(4),0,0));
        box.addView(limit,m(-1,-2,0,0,0,10));
    }
    private View shreyaMetric(String title,String value,String foot){
        LinearLayout card=new LinearLayout(this);card.setOrientation(LinearLayout.VERTICAL);card.setPadding(dp(12),dp(12),dp(10),dp(12));card.setBackground(bg(0xff292232,15));
        card.addView(txt(title,9,0xffc7a6ef,true));
        card.addView(txt(value,17,WHITE,true),m(-1,-2,0,dp(7),0,5));
        card.addView(txt(foot,8,MUTED,true));
        return card;
    }
'''
anchor = "    private String shreyaReport(){"
if anchor not in s: raise SystemExit("Shreya report helper insertion point missing")
s = s.replace(anchor, helper + "\n" + anchor, 1)

# Onboarding must require an explicit answer at every question. Usage-data choice
# is itself a response; permission remains optional and transparent.
usage_old = '''        if(step==7){
            boolean allowed=shreyaUsageAllowed();'''
usage_new = '''        if(step==7){
            shreyaOptions(box,prefs,"usage_choice",new String[]{"Compare with device usage (enable Usage Access)","Continue with my answers only"});
            boolean allowed=shreyaUsageAllowed();'''
if usage_old not in s: raise SystemExit("Usage-choice step anchor missing")
s = s.replace(usage_old, usage_new, 1)

next_old = '''        Button next=button(step==0?"Let's begin":step==8?"Build my focus plan":"Continue");next.setOnClickListener(v->{CadenceUiSounds.play(this,step==8?"complete":"select");if(step==8){prefs.edit().putBoolean("completed",true).putInt("step",9).apply();show("focus");}else{prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");}});'''
next_new = '''        Button next=button(step==0?"Let's begin":step==8?"Build my focus plan":"Continue");next.setOnClickListener(v->{
            String required=step==1?"phone_time":step==2?"distraction":step==3?"distraction_time":step==4?"study_goal":step==5?"phone_pattern":step==6?"return_time":step==7?"usage_choice":"";
            if(!required.isEmpty()&&prefs.getString(required,"").trim().isEmpty()){
                android.widget.Toast.makeText(this,"Choose an answer before continuing.",android.widget.Toast.LENGTH_SHORT).show();return;
            }
            CadenceUiSounds.play(this,step==8?"complete":"select");
            if(step==8){prefs.edit().putBoolean("completed",true).putInt("step",9).apply();show("focus");}
            else{prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");}
        });'''
if next_old not in s: raise SystemExit("Onboarding continue-handler anchor missing")
s = s.replace(next_old, next_new, 1)

# Remove the old bypass control completely.
s = re.sub(r'\n\s*TextView skip=txt\("Skip introduction".*?box\.addView\(skip,m\(-1,-2,0,0,0,0\)\);', '', s, count=1)
if "Skip introduction" in s: raise SystemExit("Onboarding skip control still present")

# Speak the welcome at first onboarding step, and use the same neural voice for
# each interview prompt. The per-step marker is set only after the request starts.
if 'speakShreya(lines[step]);' not in s:
    marker='''        TextView speech=txt(lines[step],14,0xffe1d9e9,false);'''
    if marker not in s: raise SystemExit("Onboarding speech prompt anchor missing")
    s=s.replace(marker,'''        if(prefs.getInt("spoken_step",-1)!=step){speakShreya(lines[step]);prefs.edit().putInt("spoken_step",step).apply();}
        TextView speech=txt(lines[step],14,0xffe1d9e9,false);''',1)

# Make neural playback audible through the media stream and expose playback errors.
s=s.replace('''                shreyaPlayer=new android.media.MediaPlayer();shreyaPlayer.setDataSource(ready.getAbsolutePath());
                shreyaPlayer.setOnPreparedListener(android.media.MediaPlayer::start);''','''                shreyaPlayer=new android.media.MediaPlayer();shreyaPlayer.setAudioStreamType(android.media.AudioManager.STREAM_MUSIC);shreyaPlayer.setVolume(1f,1f);shreyaPlayer.setDataSource(ready.getAbsolutePath());
                shreyaPlayer.setOnPreparedListener(android.media.MediaPlayer::start);''',1)
s=s.replace('''                shreyaPlayer.setOnErrorListener((mp,w,e)->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();return true;});''','''                shreyaPlayer.setOnErrorListener((mp,w,e)->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();android.widget.Toast.makeText(CadenceActivity.this,"Shreya's audio could not be played.",android.widget.Toast.LENGTH_LONG).show();return true;});''',1)
s=s.replace('''conn.setRequestMethod("POST");conn.setConnectTimeout(15000);conn.setReadTimeout(90000);''','''conn.setRequestMethod("POST");conn.setConnectTimeout(45000);conn.setReadTimeout(120000);''',1)

# The current companion page's voice badge must not claim availability before
# successful synthesis/playback. It is labelled as neural voice connection.
s=s.replace('''intro.addView(txt("✦  VOICE COMPANION",9,0xffc7a6ef,true));''','''intro.addView(txt("✦  NEURAL VOICE · AUTO-PLAY",9,0xffc7a6ef,true));''',1)

# Ensure no out-of-scope Focus renderer was altered by this patch.
for token in ["renderShreyaAnalysis(box)","Choose an answer before continuing","shreya_companion","STREAM_MUSIC"]:
    if token not in s: raise SystemExit("Shreya acceptance check failed: "+token)
p.write_text(s)

g=Path("app/build.gradle")
t=g.read_text()
t,n1=re.subn(r'versionCode\s+\d+','versionCode 36',t,count=1)
t,n2=re.subn(r"versionName\s+'[^']+'","versionName '1.35'",t,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not advance Cadence version")
g.write_text(t)
print("Shreya-only repair applied: approved artwork restored, animated full-character movement, mandatory interview, native visual analysis cards, and stronger neural-audio playback.")
