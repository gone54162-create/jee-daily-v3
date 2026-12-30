from pathlib import Path
import re, shutil, sys

repo = Path.cwd()
root = Path(sys.argv[1])
activity = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
res = root / "app/src/main/res/drawable-nodpi"
assets = repo / "art/onboarding/backgrounds"
res.mkdir(parents=True, exist_ok=True)
names = [
    "chapter_1_bedroom.png",
    "chapter_2_classroom.png",
    "chapter_3_library.png",
    "chapter_4_sunrise.png",
]
for i, name in enumerate(names, 1):
    src = assets / name
    if not src.is_file() or src.stat().st_size < 50000:
        raise SystemExit(f"Missing/invalid approved chapter background: {src}")
    shutil.copy2(src, res / f"cadence_chapter_{i}.png")
# Keep the existing cadence_scene_0 resource; do not add a second extension with the same Android resource name.

s = activity.read_text(encoding="utf-8")

def replace_method(source, signature, replacement):
    start = source.find(signature)
    if start < 0:
        raise SystemExit("Missing Java method: " + signature)
    brace = source.find("{", start)
    depth = 0
    quoted = False
    escaped = False
    for i in range(brace, len(source)):
        ch = source[i]
        if quoted:
            if escaped: escaped = False
            elif ch == "\\": escaped = True
            elif ch == '"': quoted = False
            continue
        if ch == '"': quoted = True
        elif ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return source[:start] + replacement + source[i+1:]
    raise SystemExit("Unbalanced Java method: " + signature)

method = r'''
    private void renderCadenzaOnboarding(){
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);
        android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        final int step=Math.max(0,Math.min(15,p.getInt("step",0)));
        final int chapter=step/4;
        final String[] chapterNames={"BEDROOM  ·  THE EVERYDAY PATTERN","CLASSROOM  ·  ATTENTION & HABITS","LIBRARY  ·  HOW YOU RESPOND","SUNRISE  ·  YOUR NEXT CHAPTER"};
        final String[] questions={
            "What's the main thing you're working towards?",
            "How does phone use usually fit into your day?",
            "What most often pulls you away from what you planned?",
            "What tends to get pushed aside when the day slips?",
            "When you need to start something important, what usually happens?",
            "Once you begin, what most often breaks your concentration?",
            "When something interrupts you, what do you usually do next?",
            "When a task feels difficult, what's your first reaction?",
            "When you study, which pattern sounds most like you?",
            "If you get stuck on a problem, what do you usually do?",
            "What most often makes you postpone a task?",
            "After an unproductive day, how do you usually respond?",
            "Which change would make the biggest practical difference?",
            "What uninterrupted focus block feels realistic to build towards?",
            "When does focused work come most naturally?",
            "Which commitment are you most likely to keep?"
        };
        // Expression choices are keyed to the emotional intent of each exact question.
        final String[] moods={"curious","thinking","listen","listen","curious","thinking","listen","listen","explain","thinking","thinking","listen","guide","explain","curious","celebrate"};
        // 0 = calm ambient, 1 = playful plucks, 2 = focused/intense pulse.
        final int[] scoreStyles={1,0,2,0,0,2,0,2,0,2,2,0,0,0,1,1};
        final String[] keys={"goal","phone_time","distractions","interrupted","start_pattern","focus_drift","interruption_response","difficult_task","prep_style","stuck_response","procrastination_trigger","bad_day_response","first_change","focus_target","schedule_pref","commitment"};
        CadenceQuestionScore.play(this,scoreStyles[step]);
        final boolean[] multi={false,false,true,true,false,true,false,false,false,false,true,false,false,false,false,false};
        final String[][] options={
            {"JEE","NEET","School / board exams","College / university","Personal goals"},
            {"Under 2 hours","2–4 hours","4–6 hours","6–8 hours","Over 8 hours","Not sure"},
            {"Short videos / Reels","Social feeds","YouTube / streaming","Games","Messages / notifications","Random browsing"},
            {"Study or coursework","Sleep / winding down","Exercise / movement","Family / offline time","Personal projects"},
            {"I start straight away","I plan, then delay","I wait to feel motivated","I get distracted before starting","The first step feels unclear"},
            {"Phone / notifications","My own thoughts","Switching between tasks","Noise / people around me","I get tired or restless"},
            {"Return to the task quickly","Check my phone first","Switch to something else","Need a while to restart","Depends on the interruption"},
            {"Break it into smaller steps","Try a different approach","Look for an explanation","Avoid it for a while","Ask someone for help"},
            {"Lectures, then practice","Read, then solve questions","Revise repeatedly","Learn by doing / projects","A mix depending on the subject"},
            {"Try another approach","Review the concept","Look at a hint, then retry","Skip it and return later","Get frustrated and stop"},
            {"Task feels too big","Fear of getting it wrong","Boring or repetitive work","Phone / easy entertainment","No clear deadline or plan"},
            {"Restart with a smaller task","Feel guilty, then avoid more","Make a new plan","Take a break and reset","Move on without reviewing"},
            {"Protect one study window","Reduce phone interruptions","Make starting easier","Plan realistic daily targets","Review my routine weekly"},
            {"25–30 minutes","45–60 minutes","90 minutes","2 hours","Not sure yet"},
            {"Early morning","Late morning / afternoon","Evening","Night","It changes day to day"},
            {"Show up consistently","Start with a small task","Review progress weekly","Adjust after setbacks","Protect focused study time"}
        };

        FrameLayout root=new FrameLayout(this);
        root.setBackgroundColor(0xff08070d);
        root.setClipChildren(true);
        ImageView bg=new ImageView(this);
        bg.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int bgId=getResources().getIdentifier("cadence_chapter_"+(chapter+1),"drawable",getPackageName());
        if(bgId==0)throw new IllegalStateException("Missing chapter background "+(chapter+1));
        bg.setImageResource(bgId);
        root.addView(bg,new FrameLayout.LayoutParams(-1,-1));
        View shade=new View(this);
        shade.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x18080710,0x10080710,0x39080710,0x8c08070d}));
        root.addView(shade,new FrameLayout.LayoutParams(-1,-1));

        LinearLayout heading=new LinearLayout(this);
        heading.setOrientation(LinearLayout.VERTICAL);
        heading.setPadding(dp(18),dp(17),dp(18),0);
        heading.addView(txt("CADENCE  /  PERSONAL SETUP",9,0xfff0e5f8,true));
        TextView chapterText=txt("CHAPTER "+(chapter+1)+"  ·  "+chapterNames[chapter],9,0xffe0c6fa,true);
        chapterText.setPadding(0,dp(7),0,0);
        heading.addView(chapterText);
        root.addView(heading,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));

        // Separate approved Shreya PNG layer; the character is never baked into the background.
        FrameLayout actor=shreyaAvatarFrame(moods[step],224,252);
        final int actorBottomMargin=(int)(getResources().getDisplayMetrics().heightPixels*.285f);
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(224),dp(252),Gravity.BOTTOM|Gravity.LEFT);
        actorLp.leftMargin=dp(2);
        actorLp.bottomMargin=actorBottomMargin;
        root.addView(actor,actorLp);
        boolean entrance=(step%4)==0;
        if(entrance){
            float from=-getResources().getDisplayMetrics().widthPixels-dp(240);
            actor.setTranslationX(from);actor.setTranslationY(dp(9));actor.setAlpha(0f);
            android.animation.ObjectAnimator run=android.animation.ObjectAnimator.ofFloat(actor,"translationX",from,from*.62f,from*.25f,0f);
            run.setDuration(1050);run.setInterpolator(new android.view.animation.DecelerateInterpolator(1.2f));run.start();
            android.animation.ObjectAnimator bounce=android.animation.ObjectAnimator.ofFloat(actor,"translationY",dp(9),dp(-12),dp(4),dp(-5),0f);
            bounce.setDuration(1050);bounce.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());bounce.start();
            actor.animate().alpha(1f).setDuration(420).start();
        }else{
            actor.setAlpha(0f);actor.setTranslationX(dp(-8));
            actor.animate().alpha(1f).translationX(0f).setDuration(300).start();
        }

        // Cloud-like speech card sits directly above Shreya; the question is typed word by word.
        LinearLayout speech=new LinearLayout(this);
        speech.setOrientation(LinearLayout.VERTICAL);
        speech.setPadding(dp(11),dp(8),dp(11),dp(9));
        speech.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xf4f4eaf8,0xe6d9cbe9}));
        android.graphics.drawable.GradientDrawable speechBg=(android.graphics.drawable.GradientDrawable)speech.getBackground();
        speechBg.setCornerRadius(dp(23));speechBg.setStroke(dp(1),0xffd8b6ef);
        speech.setElevation(dp(9));
        // No speaker label: Shreya's character and the floating cloud already identify the voice.
        TextView q=txt("",13,0xff261d31,true);
        q.setGravity(Gravity.CENTER_VERTICAL);q.setLineSpacing(dp(2),1f);
        q.setPadding(dp(3),dp(5),dp(3),dp(2));
        speech.addView(q,new LinearLayout.LayoutParams(-1,-2));
        TextView tail=txt("✧",14,0xffd8b6ef,true);
        tail.setGravity(Gravity.CENTER);
        speech.addView(tail,new LinearLayout.LayoutParams(dp(25),dp(13)));
        FrameLayout.LayoutParams speechLp=new FrameLayout.LayoutParams(dp(262),-2,Gravity.BOTTOM|Gravity.LEFT);
        speechLp.leftMargin=dp(18);
        speechLp.bottomMargin=actorBottomMargin+dp(252)+dp(7);
        root.addView(speech,speechLp);
        speech.setAlpha(0f);speech.setTranslationY(dp(9));speech.setScaleX(.96f);speech.setScaleY(.96f);
        speech.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(90).setDuration(350)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.8f)).start();
        final String questionText=questions[step];
        final android.os.Handler typingHandler=new android.os.Handler(android.os.Looper.getMainLooper());
        final String[] questionWords=questionText.split("\\s+");
        final StringBuilder typedQuestion=new StringBuilder();
        q.setText("");
        for(int wi=0;wi<questionWords.length;wi++){
            final int wordIndex=wi;
            typingHandler.postDelayed(()->{
                if(wordIndex>0)typedQuestion.append(" ");
                typedQuestion.append(questionWords[wordIndex]);
                q.setText(typedQuestion.toString());
            },180L*wi+180L);
        }
        android.animation.ObjectAnimator cloudWobble=android.animation.ObjectAnimator.ofFloat(speech,"rotation",-0.45f,0.45f);
        cloudWobble.setDuration(3600);cloudWobble.setRepeatCount(-1);cloudWobble.setRepeatMode(android.animation.ValueAnimator.REVERSE);
        cloudWobble.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());cloudWobble.start();

        LinearLayout dock=new LinearLayout(this);
        dock.setOrientation(LinearLayout.VERTICAL);
        dock.setPadding(dp(10),dp(9),dp(10),dp(8));
        dock.setClipChildren(false);dock.setClipToPadding(false);
        android.graphics.drawable.GradientDrawable dockBg=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xe8171220,0xf00b0911});
        dockBg.setCornerRadius(dp(22));dockBg.setStroke(dp(1),0x865a3d78);
        dock.setBackground(dockBg);dock.setElevation(dp(12));
        TextView chooseHint=txt(multi[step]?"✧  PICK ALL THAT FIT":"✦  CHOOSE ONE",8,0xffc6acd9,true);
        chooseHint.setPadding(dp(4),0,0,dp(7));
        dock.addView(chooseHint,new LinearLayout.LayoutParams(-1,dp(19)));
        android.widget.GridLayout choiceGrid=new android.widget.GridLayout(this);
        choiceGrid.setColumnCount(2);
        choiceGrid.setUseDefaultMargins(false);
        choiceGrid.setAlignmentMode(android.widget.GridLayout.ALIGN_BOUNDS);
        final java.util.LinkedHashSet<String> selectedChoices=new java.util.LinkedHashSet<>();
        if(multi[step]){
            try{
                org.json.JSONArray saved=new org.json.JSONArray(p.getString(keys[step],"[]"));
                for(int i=0;i<saved.length();i++)selectedChoices.add(saved.optString(i));
            }catch(Exception ignored){}
        }else if(p.contains(keys[step])) selectedChoices.add(p.getString(keys[step],""));
        final TextView[] choiceViews=new TextView[options[step].length];
        final String[] choiceMarks={"✦","◇","✧","◈","☾","⌁"};
        for(int oi=0;oi<options[step].length;oi++){
            final String option=options[step][oi];
            TextView chip=txt(choiceMarks[oi%choiceMarks.length]+"  "+option,9,0xffe9dff2,true);
            chip.setGravity(Gravity.CENTER_VERTICAL);
            chip.setMinHeight(dp(31));
            chip.setPadding(dp(7),dp(4),dp(6),dp(4));
            android.graphics.drawable.GradientDrawable chipBg=new android.graphics.drawable.GradientDrawable();
            chipBg.setColor(selectedChoices.contains(option)?0xff3e2b55:0x901b1724);
            chipBg.setCornerRadius(dp(12));
            chipBg.setStroke(dp(1),selectedChoices.contains(option)?0xff9a75c0:0x765d4778);
            chip.setBackground(chipBg);
            chip.setElevation(dp(2));
            choiceViews[oi]=chip;
            chip.setOnClickListener(v->{
                if(multi[step]){
                    if(selectedChoices.contains(option))selectedChoices.remove(option);else selectedChoices.add(option);
                    org.json.JSONArray arr=new org.json.JSONArray();
                    for(String value:selectedChoices)arr.put(value);
                    p.edit().putString(keys[step],arr.toString()).apply();
                }else{
                    selectedChoices.clear();selectedChoices.add(option);
                    p.edit().putString(keys[step],option).apply();
                }
                for(int ci=0;ci<choiceViews.length;ci++){
                    String value=options[step][ci];
                    boolean chosen=selectedChoices.contains(value);
                    android.graphics.drawable.GradientDrawable d=new android.graphics.drawable.GradientDrawable();
                    d.setColor(chosen?0xff3e2b55:0x901b1724);d.setCornerRadius(dp(12));
                    d.setStroke(dp(1),chosen?0xff9a75c0:0x765d4778);
                    choiceViews[ci].setBackground(d);
                    choiceViews[ci].setTextColor(chosen?0xffffffff:0xffe9dff2);
                    choiceViews[ci].setScaleX(chosen?1.015f:1f);choiceViews[ci].setScaleY(chosen?1.015f:1f);
                }
                CadenceUiSounds.play(this,"select");
            });
            android.widget.GridLayout.LayoutParams cp=new android.widget.GridLayout.LayoutParams(
                android.widget.GridLayout.spec(oi/2),android.widget.GridLayout.spec(oi%2,1f));
            cp.width=0;cp.height=-2;cp.setMargins(dp(3),dp(3),dp(3),dp(3));
            choiceGrid.addView(chip,cp);
        }
        dock.addView(choiceGrid,new LinearLayout.LayoutParams(-1,-2));

        LinearLayout actions=new LinearLayout(this);
        actions.setGravity(Gravity.CENTER_VERTICAL);
        actions.setOrientation(LinearLayout.HORIZONTAL);
        if(step>0){
            TextView back=txt("‹ Back",10,0xffd1c2df,true);back.setGravity(Gravity.CENTER);
            back.setPadding(dp(10),dp(8),dp(10),dp(8));
            back.setOnClickListener(v->{p.edit().putInt("step",step-1).apply();show("shreya_onboarding");});
            actions.addView(back,new LinearLayout.LayoutParams(0,dp(38),1f));
        }else actions.addView(new View(this),new LinearLayout.LayoutParams(0,dp(38),1f));
        Button next=button(step==15?"Finish setup  ✦":"Continue  →");
        next.setOnClickListener(v->{
            String key=keys[step];
            if(multi[step]){
                try{if(new org.json.JSONArray(p.getString(key,"[]")).length()==0){toastOnboarding("Choose at least one answer.");return;}}
                catch(Exception e){toastOnboarding("Choose at least one answer.");return;}
            }else if(!p.contains(key)){toastOnboarding("Choose an answer before continuing.");return;}
            CadenceUiSounds.play(this,"select");
            if(step==15){
                CadenceQuestionScore.stop();
                p.edit().putBoolean("completed",true).putInt("step",16).remove("story_step").remove("resume_step").apply();
                show("focus");
            }else{
                p.edit().putInt("step",step+1).apply();
                show("shreya_onboarding");
            }
        });
        actions.addView(next,new LinearLayout.LayoutParams(0,dp(38),1f));
        dock.addView(actions,m(-1,-2,0,dp(5),0,0));

        android.widget.ScrollView scroll=new android.widget.ScrollView(this);
        scroll.setFillViewport(false);scroll.setVerticalScrollBarEnabled(false);scroll.setClipToPadding(false);
        scroll.addView(dock,new android.widget.ScrollView.LayoutParams(-1,-2));
        FrameLayout.LayoutParams dockLp=new FrameLayout.LayoutParams(-1,(int)(getResources().getDisplayMetrics().heightPixels*.34f),Gravity.BOTTOM);
        dockLp.setMargins(dp(9),0,dp(9),dp(8));
        root.addView(scroll,dockLp);
        content.addView(root,new LinearLayout.LayoutParams(-1,getResources().getDisplayMetrics().heightPixels));
    }
'''
s = replace_method(s, "    private void renderCadenzaOnboarding()", method)

# Remove any stale story/cutscene routing from the Q&A renderer itself.
a=s.index("    private void renderCadenzaOnboarding()")
b=s.index("\n    }",a)+6
segment=s[a:b]
for token in ('show("shreya_story")','show("cadenza_story")','show("shreya_cutscene")','cadence_scene_step_'):
    if token in segment: raise SystemExit("Legacy QA routing/resource remains: "+token)
if 'Math.min(15,p.getInt("step",0))' not in segment:
    raise SystemExit("Expected 16-question QA index clamp not present")

# Generate original, seamless instrumental loops for the three question moods.
import math, struct, wave
raw_dir=root/"app/src/main/res/raw"
raw_dir.mkdir(parents=True,exist_ok=True)
sample_rate=22050
duration=18
total=sample_rate*duration
def env(t,attack=0.7,release=1.2):
    return min(1.0,t/max(0.001,attack), (duration-t)/max(0.001,release))
def synth(kind,t):
    # Every layer is phase-continuous over the 18-second loop.
    if kind=="calm":
        fade=env(t,1.8,2.0)
        slow=0.78+0.22*math.sin(2*math.pi*t/9.0)
        return fade*slow*(0.12*math.sin(2*math.pi*130.81*t)+0.085*math.sin(2*math.pi*164.81*t)+0.07*math.sin(2*math.pi*196.00*t)+0.025*math.sin(2*math.pi*261.63*t))
    if kind=="playful":
        beat=0.75
        pos=t%beat
        step=int(t/beat)%8
        notes=[523.25,659.25,783.99,659.25,587.33,698.46,880.00,698.46]
        pluck=math.exp(-pos*4.8)*math.sin(2*math.pi*notes[step]*pos)
        shimmer=0.18*math.sin(2*math.pi*notes[step]*2*t)
        return env(t,0.25,1.1)*(0.20*pluck+0.025*shimmer)
    # Deep, controlled pulse: focused rather than frightening or aggressive.
    beat=0.75
    pos=t%beat
    pulse=math.exp(-pos*5.5)
    bass=math.sin(2*math.pi*73.42*t)+0.45*math.sin(2*math.pi*110*t)
    mid=0.25*math.sin(2*math.pi*146.83*t)
    tick=math.exp(-pos*18)*math.sin(2*math.pi*880*pos)
    return env(t,1.0,1.6)*(0.13*pulse*bass+0.045*mid+0.025*tick)
for kind in ("calm","playful","intense"):
    path=raw_dir/f"cadence_score_{kind}.wav"
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(sample_rate)
        frames=bytearray()
        for n in range(total):
            t=n/sample_rate
            value=max(-0.92,min(0.92,synth(kind,t)))
            frames.extend(struct.pack("<h",int(value*32767)))
        wav.writeframes(frames)

# A small singleton player crossfades between original loops without restarting on every same-mood question.
java_dir=root/"app/src/main/java/com/jeedaily/v3"
java_dir.mkdir(parents=True,exist_ok=True)
helper=r'''package com.jeedaily.v3;
import android.content.Context;
import android.media.MediaPlayer;
import android.animation.ValueAnimator;
import android.view.animation.DecelerateInterpolator;
public final class CadenceQuestionScore {
    private static MediaPlayer current;
    private static int currentMood=-1;
    private static ValueAnimator transition;
    private CadenceQuestionScore(){}
    public static synchronized void play(Context context,int mood){
        mood=Math.max(0,Math.min(2,mood));
        if(current!=null&&current.isPlaying()&&currentMood==mood)return;
        int[] ids={R.raw.cadence_score_calm,R.raw.cadence_score_playful,R.raw.cadence_score_intense};
        MediaPlayer next=MediaPlayer.create(context.getApplicationContext(),ids[mood]);
        if(next==null)return;
        next.setLooping(true);next.setVolume(0f,0f);next.start();
        MediaPlayer previous=current;
        if(transition!=null){transition.cancel();transition=null;}
        current=next;currentMood=mood;
        transition=ValueAnimator.ofFloat(0f,1f);
        transition.setDuration(1050);transition.setInterpolator(new DecelerateInterpolator());
        transition.addUpdateListener(a->{
            float v=(Float)a.getAnimatedValue();
            try{next.setVolume(0.20f*v,0.20f*v);}catch(Exception ignored){}
            if(previous!=null)try{previous.setVolume(0.20f*(1f-v),0.20f*(1f-v));}catch(Exception ignored){}
        });
        transition.addListener(new android.animation.AnimatorListenerAdapter(){
            @Override public void onAnimationEnd(android.animation.Animator a){
                if(previous!=null&&previous!=current)try{previous.stop();previous.release();}catch(Exception ignored){}
                if(transition==a)transition=null;
            }
        });
        transition.start();
    }
    public static synchronized void stop(){
        if(transition!=null){transition.cancel();transition=null;}
        if(current!=null){try{current.stop();current.release();}catch(Exception ignored){}}
        current=null;currentMood=-1;
    }
}'''
(java_dir/"CadenceQuestionScore.java").write_text(helper,encoding="utf-8")
for mood in ("calm","playful","intense"):
    f=raw_dir/f"cadence_score_{mood}.wav"
    if not f.is_file() or f.stat().st_size<100000: raise SystemExit("Missing generated question score "+str(f))
(java_dir/"CadenceQuestionScore.java").read_text()

activity.write_text(s,encoding="utf-8")

# Keep the first-run intro route and make its bedroom background the uploaded art.
gradle=root/"app/build.gradle"
g=gradle.read_text()
g=re.sub(r"versionCode\s+\d+","versionCode 102",g,count=1)
g=re.sub(r"""versionName\s+['"][^'"]+['"]""","versionName '2.02'",g,count=1)
gradle.write_text(g)
for i in range(1,5):
    f=res/f"cadence_chapter_{i}.png"
    if not f.is_file() or f.stat().st_size<50000:
        raise SystemExit(f"Chapter resource failed validation: {f}")
print("PASS: four uploaded chapter backgrounds installed; 16-question QA renderer replaced; Shreya runs in at each chapter; no story/cutscene routes; Cadence 2.00.")
