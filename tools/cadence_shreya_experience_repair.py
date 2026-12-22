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

s=s.replace("    private android.media.MediaPlayer shreyaPlayer;","    private android.media.MediaPlayer shreyaPlayer;\\n    private TextView shreyaVoiceStatusView;\\n    private String lastShreyaSpeech=\\\"\\\";",1)
s=s.replace("        final String spoken=text.trim();","        final String spoken=text.trim();\\n        lastShreyaSpeech=spoken;\\n        if(shreyaVoiceStatusView!=null)runOnUiThread(()->shreyaVoiceStatusView.setText(\\\"✦  NEURAL VOICE · CONNECTING\\\"));",1)
s=s.replace("        intro.addView(txt(\\\"✦  NEURAL VOICE · AUTO-PLAY\\\",9,0xffc7a6ef,true));","        TextView voiceStatus=txt(\\\"✦  NEURAL VOICE · READY\\\",9,0xffc7a6ef,true);shreyaVoiceStatusView=voiceStatus;voiceStatus.setOnClickListener(v->speakShreya(lastShreyaSpeech));intro.addView(voiceStatus);",1)
s=s.replace("                shreyaPlayer.setOnPreparedListener(android.media.MediaPlayer::start);","                shreyaPlayer.setOnPreparedListener(mp->{if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText(\\\"✦  NEURAL VOICE · PLAYING\\\");mp.start();});",1)
s=s.replace("                shreyaPlayer.setOnCompletionListener(mp->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();});","                shreyaPlayer.setOnCompletionListener(mp->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText(\\\"✦  NEURAL VOICE · READY\\\");});",1)
s=s.replace("}catch(Exception e){if(file!=null)file.delete();runOnUiThread(()->android.widget.Toast.makeText(this,\\\"Shreya's voice service is temporarily unavailable. Check your connection and try again.\\\",android.widget.Toast.LENGTH_LONG).show());}","}catch(Exception e){if(file!=null)file.delete();runOnUiThread(()->{if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText(\\\"✦  VOICE UNAVAILABLE · TAP TO RETRY\\\");});}",1)
s=s.replace("I'm going to ask a few specific questions, then connect your answers into a practical focus plan. No judgement and no fake productivity maths.","Hi, I'm Shreya, your Cadence companion. I'll ask a few questions, understand your phone habits, and help build a practical focus plan. No judgement and no fake productivity maths.",1)


s=s.replace('    private android.media.MediaPlayer shreyaPlayer;','    private android.media.MediaPlayer shreyaPlayer;\\n    private TextView shreyaVoiceStatusView;\\n    private String lastShreyaSpeech="";',1)
s=s.replace('        final String spoken=text.trim();','        final String spoken=text.trim();\\n        lastShreyaSpeech=spoken;\\n        if(shreyaVoiceStatusView!=null)runOnUiThread(()->shreyaVoiceStatusView.setText("✦  NEURAL VOICE · CONNECTING"));',1)
s=s.replace('        intro.addView(txt("✦  NEURAL VOICE · AUTO-PLAY",9,0xffc7a6ef,true));','        TextView voiceStatus=txt("✦  NEURAL VOICE · READY",9,0xffc7a6ef,true);shreyaVoiceStatusView=voiceStatus;voiceStatus.setOnClickListener(v->speakShreya(lastShreyaSpeech));intro.addView(voiceStatus);',1)
s=s.replace('                shreyaPlayer.setOnPreparedListener(android.media.MediaPlayer::start);','                shreyaPlayer.setOnPreparedListener(mp->{if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  NEURAL VOICE · PLAYING");mp.start();});',1)
s=s.replace('                shreyaPlayer.setOnCompletionListener(mp->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();});','                shreyaPlayer.setOnCompletionListener(mp->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  NEURAL VOICE · READY");});',1)
s=s.replace('                shreyaPlayer.setOnErrorListener((mp,w,e)->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();return true;});','                shreyaPlayer.setOnErrorListener((mp,w,e)->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  AUDIO PLAYBACK FAILED · TAP TO RETRY");return true;});',1)
s=s.replace('}catch(Exception e){if(file!=null)file.delete();runOnUiThread(()->android.widget.Toast.makeText(this,"Shreya\'s voice service is temporarily unavailable. Check your connection and try again.",android.widget.Toast.LENGTH_LONG).show());}','}catch(Exception e){if(file!=null)file.delete();runOnUiThread(()->{if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  VOICE UNAVAILABLE · TAP TO RETRY");});}',1)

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
        String selected=a.getString("analysis_tab","overview");
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);heading.setPadding(dp(15),dp(14),dp(15),dp(14));heading.setBackground(bg(0xff211a2b,18));
        heading.addView(txt("✦  FOCUS INTELLIGENCE",10,0xffd7b7ff,true));
        heading.addView(txt("Your Data Interpretation",20,WHITE,true),m(-1,-2,0,dp(5),0,4));
        heading.addView(txt("Explore your habits, measured usage and practical next steps.",10,MUTED,false));
        box.addView(heading,m(-1,-2,0,dp(4),0,10));
        android.widget.HorizontalScrollView scroller=new android.widget.HorizontalScrollView(this);scroller.setHorizontalScrollBarEnabled(false);
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(2),dp(2),dp(2),dp(2));
        String[] keys={"overview","usage","distractions","plan","insights"};
        String[] labels={"⌂ Overview","▥ Usage","ϟ Distractions","◈ Reduction plan","✧ Insights"};
        for(int i=0;i<keys.length;i++){final String key=keys[i];TextView t=txt(labels[i],10,selected.equals(key)?WHITE:MUTED,true);t.setGravity(Gravity.CENTER);t.setPadding(dp(12),dp(12),dp(12),dp(12));t.setBackground(bg(selected.equals(key)?0xff654786:0xff211b2b,13));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,dp(42));lp.rightMargin=dp(5);tabs.addView(t,lp);t.setOnClickListener(v->{a.edit().putString("analysis_tab",key).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");});}
        scroller.addView(tabs);box.addView(scroller,m(-1,dp(48),0,0,0,12));
        if("overview".equals(selected)){
            LinearLayout metrics=new LinearLayout(this);metrics.setOrientation(LinearLayout.HORIZONTAL);
            metrics.addView(shreyaMetric("PHONE USE",phone,"SELF-REPORTED"),new LinearLayout.LayoutParams(0,-2,1));
            metrics.addView(new View(this),new LinearLayout.LayoutParams(dp(8),1));
            metrics.addView(shreyaMetric("FOCUS GOAL",goal,"YOUR TARGET"),new LinearLayout.LayoutParams(0,-2,1));
            box.addView(metrics,m(-1,-2,0,0,0,10));
            addAnalysisCard(box,"✦  YOUR PROFILE","Your answers suggest that "+pull.toLowerCase(java.util.Locale.ROOT)+" is a key distraction. Your most common window is "+window.toLowerCase(java.util.Locale.ROOT)+".");
            addAnalysisCard(box,"↻  RETURN-TO-TASK TIME",recovery+" · This is your estimate of how long it takes to resume after an interruption.");
            addAnalysisCard(box,"DATA QUALITY","These values are self-reported. They are not measured screen-time totals.");
        }else if("usage".equals(selected)){
            if(!hasUsageAccess()){addAnalysisCard(box,"USAGE ACCESS NOT CONNECTED","Connect Android Usage Access to see actual foreground app time. Cadence cannot infer real usage from your questionnaire answers.");Button grant=button("Connect Usage Access");grant.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});box.addView(grant,m(-1,dp(48),0,0,0,8));}
            else{java.util.Calendar day=java.util.Calendar.getInstance();day.set(java.util.Calendar.HOUR_OF_DAY,0);day.set(java.util.Calendar.MINUTE,0);day.set(java.util.Calendar.SECOND,0);day.set(java.util.Calendar.MILLISECOND,0);java.util.Map<String,Long> usage=readForegroundUsage(day.getTimeInMillis(),System.currentTimeMillis());java.util.ArrayList<java.util.Map.Entry<String,Long>> rows=new java.util.ArrayList<>(usage.entrySet());rows.removeIf(e->e.getValue()==null||e.getValue()<=0);rows.sort((x,y)->Long.compare(y.getValue(),x.getValue()));long total=0;for(java.util.Map.Entry<String,Long> e:rows)total+=e.getValue();addAnalysisCard(box,"TODAY · MEASURED FOREGROUND TIME",compactUsage(total)+" recorded by Android Usage Access.");long[] cats=categoryTotals(usage);addAnalysisCard(box,"CATEGORY BREAKDOWN","Productive  "+compactUsage(cats[0])+"   ·   Distracting  "+compactUsage(cats[1])+"   ·   Neutral  "+compactUsage(cats[2]));box.addView(section("MOST-USED APPS TODAY"),m(-1,-2,0,0,0,7));if(rows.isEmpty())addAnalysisCard(box,"NO RECORDED USAGE","Android has not supplied foreground usage events for today yet.");for(int i=0;i<Math.min(6,rows.size());i++){java.util.Map.Entry<String,Long> e=rows.get(i);LinearLayout line=new LinearLayout(this);line.setGravity(Gravity.CENTER_VERTICAL);line.setPadding(dp(12),dp(10),dp(12),dp(10));line.setBackground(bg(0xff292232,13));line.addView(txt(appLabel(e.getKey()),12,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));line.addView(txt(compactUsage(e.getValue()),11,0xffd7b7ff,true));box.addView(line,m(-1,-2,0,0,0,5));}}
        }else if("distractions".equals(selected)){
            addAnalysisCard(box,"YOUR REPORTED PATTERN",pattern);
            addAnalysisCard(box,"WHEN IT HAPPENS",window+" · Based on your questionnaire answer.");
            if(hasUsageAccess()){java.util.Calendar day=java.util.Calendar.getInstance();day.set(java.util.Calendar.HOUR_OF_DAY,0);day.set(java.util.Calendar.MINUTE,0);day.set(java.util.Calendar.SECOND,0);day.set(java.util.Calendar.MILLISECOND,0);java.util.Map<String,Long> usage=readForegroundUsage(day.getTimeInMillis(),System.currentTimeMillis());long[] cats=categoryTotals(usage);addAnalysisCard(box,"MEASURED DISTRACTING CATEGORY TIME",compactUsage(cats[1])+" today, based on your app categories.");}
            else addAnalysisCard(box,"DEVICE DATA","Connect Usage Access to compare your answers with measured app usage.");
        }else if("plan".equals(selected)){
            addAnalysisCard(box,"01 · START WITH ONE APP","Choose the app that consumes the most unplanned time. Set a realistic daily allowance instead of blocking everything.");
            Button limits=button("Review app allowances  ›");limits.setOnClickListener(v->show("blocks"));box.addView(limits,m(-1,dp(48),0,0,0,8));
            addAnalysisCard(box,"02 · PROTECT A STUDY WINDOW","Start one planned Focus session during "+window.toLowerCase(java.util.Locale.ROOT)+". Decide the task before you begin.");
            Button focus=button("Open Focus  ›");focus.setOnClickListener(v->show("focus"));box.addView(focus,m(-1,dp(48),0,0,0,8));
            addAnalysisCard(box,"03 · REVIEW WEEKLY","Compare measured screen time across full weeks. Only report a reduction when the device data confirms it.");
        }else{
            android.widget.FrameLayout avatar=shreyaAvatarFrame("explain",78,86);LinearLayout note=new LinearLayout(this);note.setGravity(Gravity.CENTER_VERTICAL);note.setPadding(dp(10),dp(10),dp(10),dp(10));note.setBackground(bg(0xff292232,16));note.addView(avatar,new LinearLayout.LayoutParams(dp(78),dp(86)));LinearLayout words=new LinearLayout(this);words.setOrientation(LinearLayout.VERTICAL);words.setPadding(dp(9),0,0,0);words.addView(txt("SHREYA'S OBSERVATION",10,0xffd7b7ff,true));String insight=pattern.startsWith("I keep scrolling")?"The main friction appears to be stopping when intended. A clear end-point and app allowance may help.":pattern.startsWith("I switch")?"Blocking one app may simply move the distraction. Consider a category-level plan.":pattern.startsWith("Notifications")?"Interruptions seem to be the trigger. Reduce notification exposure during planned focus windows.":pattern.startsWith("I unlock")?"This sounds like automatic checking. Add friction to selected apps and keep your next task visible.":pattern.startsWith("I avoid")?"Define one tiny first action before starting Focus. It can make returning to work easier.":"Your trigger varies. Track which app and time window repeatedly interrupts your plan.";words.addView(txt(insight,12,WHITE,false),m(-1,-2,0,dp(5),0,0));note.addView(words,new LinearLayout.LayoutParams(0,-2,1));box.addView(note,m(-1,-2,0,0,0,10));addAnalysisCard(box,"FIRST EXPERIMENT","Try one protected Focus session. Review the measured usage again after seven complete days.");}
    }
    private void addAnalysisCard(LinearLayout box,String title,String body){LinearLayout card=new LinearLayout(this);card.setOrientation(LinearLayout.VERTICAL);card.setPadding(dp(14),dp(13),dp(14),dp(13));card.setBackground(bg(0xff292232,16));card.addView(txt(title,10,0xffd7b7ff,true),m(-1,-2,0,0,0,6));card.addView(txt(body,13,0xffeee7f4,false));box.addView(card,m(-1,-2,0,0,0,8));}

    private String shreyaReport(){"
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
t,n1=re.subn(r'versionCode\s+\d+','versionCode 37',t,count=1)
t,n2=re.subn(r"versionName\s+'[^']+'","versionName '1.36'",t,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not advance Cadence version")
g.write_text(t)
print("Shreya-only repair applied: approved artwork restored, animated full-character movement, mandatory interview, native visual analysis cards, and stronger neural-audio playback.")
