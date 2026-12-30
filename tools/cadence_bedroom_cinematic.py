from pathlib import Path
import math, re, struct, sys, wave

root = Path(sys.argv[1])
java = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
source = java.read_text()

def replace_method(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise SystemExit("Missing Java method: " + signature)
    brace = src.find("{", start)
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[:start] + replacement + src[i+1:]
    raise SystemExit("Unbalanced Java method: " + signature)

# The first four QA answers form the Bedroom chapter. Route only its ending
# into the first cinematic; later chapters remain unchanged for staged rollout.
old = '''            if(step==15){
                CadenceQuestionScore.stop();
                p.edit().putBoolean("completed",true).putInt("step",16).remove("story_step").remove("resume_step").apply();
                show("focus");
            }else{
                p.edit().putInt("step",step+1).apply();
                show("shreya_onboarding");
            }'''
new = '''            if(step==3){
                CadenceQuestionScore.stop();
                launchBedroomCutscene(p);
            }else if(step==15){
                CadenceQuestionScore.stop();
                p.edit().putBoolean("completed",true).putInt("step",16).remove("story_step").remove("resume_step").apply();
                show("focus");
            }else{
                p.edit().putInt("step",step+1).apply();
                show("shreya_onboarding");
            }'''
if source.count(old) != 1:
    raise SystemExit("Could not find the exact 16-question completion handler")
source = source.replace(old, new, 1)

story_method = r'''
    private void launchBedroomCutscene(android.content.SharedPreferences p){
        p.edit().putInt("story_step",0).putInt("bedroom_beat",0).putInt("resume_step",4).apply();
        show("shreya_story");
    }

    private void renderShreyaStory(){
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);
        final android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        final int beat=Math.max(0,Math.min(2,p.getInt("bedroom_beat",0)));
        final String goal=p.getString("goal","your goal");
        final String phone=p.getString("phone_time","Not sure");
        final String distractions=shreyaStoryMulti(p,"distractions","the usual digital interruptions");
        final String displaced=shreyaStoryMulti(p,"interrupted","the things you want to make time for");
        playBedroomCinematicScore();

        FrameLayout stage=new FrameLayout(this);
        stage.setClipChildren(true);
        stage.setBackgroundColor(0xff08070d);
        ImageView backdrop=new ImageView(this);
        backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int bgId=getResources().getIdentifier("cadence_chapter_1","drawable",getPackageName());
        if(bgId==0)throw new IllegalStateException("Missing approved Bedroom environment");
        backdrop.setImageResource(bgId);
        stage.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));

        View atmosphere=new View(this);
        atmosphere.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x24080512,0x18080512,0x9c08070d}));
        stage.addView(atmosphere,new FrameLayout.LayoutParams(-1,-1));

        // Slow camera movement is applied to the environment, while Shreya stays
        // on her own sprite layer and can be animated independently.
        float zoom=beat==0?1.035f:beat==1?1.15f:1.24f;
        float pan=beat==0?dp(0):beat==1?-dp(18):dp(22);
        backdrop.setScaleX(zoom);backdrop.setScaleY(zoom);backdrop.setTranslationX(pan);
        backdrop.setCameraDistance(dp(1800));
        backdrop.setAlpha(0f);
        backdrop.animate().alpha(1f).setDuration(850).setInterpolator(
            new android.view.animation.DecelerateInterpolator()).start();
        android.animation.ObjectAnimator cameraDrift=android.animation.ObjectAnimator.ofFloat(
            backdrop,"translationX",pan,pan+(beat%2==0?dp(12):-dp(12)));
        cameraDrift.setDuration(10500);cameraDrift.setRepeatCount(-1);
        cameraDrift.setRepeatMode(android.animation.ValueAnimator.REVERSE);
        cameraDrift.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        cameraDrift.start();

        LinearLayout heading=new LinearLayout(this);
        heading.setOrientation(LinearLayout.VERTICAL);
        heading.setPadding(dp(19),dp(19),dp(19),0);
        heading.addView(txt("CADENCE  /  SHREYA'S FIELD NOTES",9,0xffe4d5f2,true));
        TextView chapter=txt("CHAPTER 01  ·  BEDROOM",9,0xffc9a5ef,true);
        chapter.setPadding(0,dp(7),0,0);
        heading.addView(chapter);
        stage.addView(heading,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));

        FrameLayout actor;
        if(beat==0){
            actor=shreyaAvatarFrame("wave",210,236);
            FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(210),dp(236),Gravity.BOTTOM|Gravity.LEFT);
            actorLp.leftMargin=dp(4);actorLp.bottomMargin=dp(154);
            stage.addView(actor,actorLp);
            actor.setAlpha(0f);actor.setTranslationX(-getResources().getDisplayMetrics().widthPixels*.72f);
            actor.animate().alpha(1f).translationX(0f).setStartDelay(180).setDuration(1250)
                .setInterpolator(new android.view.animation.DecelerateInterpolator(1.15f)).start();
            android.animation.ObjectAnimator bounce=android.animation.ObjectAnimator.ofFloat(actor,"translationY",dp(7),dp(-5),0f);
            bounce.setDuration(1250);bounce.start();
        }else if(beat==1){
            actor=shreyaAvatarFrame("thinking",126,142);
            FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(126),dp(142),Gravity.TOP|Gravity.RIGHT);
            actorLp.setMargins(0,dp(62),dp(5),0);
            stage.addView(actor,actorLp);
            actor.setAlpha(0f);actor.setTranslationX(dp(25));
            actor.animate().alpha(1f).translationX(0f).setDuration(650).start();
        }else{
            actor=shreyaAvatarFrame("guide",218,244);
            FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(218),dp(244),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
            actorLp.bottomMargin=dp(176);
            stage.addView(actor,actorLp);
            actor.setAlpha(0f);actor.setScaleX(.88f);actor.setScaleY(.88f);
            actor.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(780).start();
        }

        if(beat==1){
            BedroomAnalysisView analysis=new BedroomAnalysisView(this,phone,distractions,displaced);
            FrameLayout.LayoutParams graphLp=new FrameLayout.LayoutParams(-1,dp(258),Gravity.CENTER);
            graphLp.setMargins(dp(12),dp(42),dp(12),dp(18));
            stage.addView(analysis,graphLp);
            analysis.setAlpha(0f);analysis.setTranslationY(dp(18));
            analysis.animate().alpha(1f).translationY(0f).setStartDelay(220).setDuration(700).start();
        }

        LinearLayout narration=new LinearLayout(this);
        narration.setOrientation(LinearLayout.VERTICAL);
        narration.setPadding(dp(17),dp(13),dp(17),dp(14));
        android.graphics.drawable.GradientDrawable panel=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xf01b1725,0xf20c0a12});
        panel.setCornerRadius(dp(20));
        panel.setStroke(dp(1),0x887d5aa3);
        narration.setBackground(panel);
        narration.setElevation(dp(13));

        String titleText=beat==0?"A quiet room. A real starting point.":beat==1?"Let's look at what competes for your attention.":"The pattern is not a character flaw.";
        String bodyText;
        if(beat==0){
            bodyText="You said you're working towards "+goal+". Before we talk about discipline, let's look at what your day is competing with.";
        }else if(beat==1){
            bodyText="Your estimate is "+phone.toLowerCase(java.util.Locale.ROOT)+". You named "+distractions+" as things that pull you away, while "+displaced+" can get pushed aside. This is your report—not a measurement or a verdict.";
        }else{
            bodyText="Here's the useful signal: "+distractions+" can take attention away from "+displaced+". The risk is that the things you care about get whatever time is left. For the next week, protect one small study window and make your biggest distraction less available during that window. Then review what actually happened before changing the plan.";
        }
        narration.addView(txt(titleText,18,0xfffaf6ff,true),m(-1,-2,0,0,0,7));
        TextView body=txt(bodyText,12,0xffe4dceb,false);
        body.setLineSpacing(dp(3),1.04f);
        narration.addView(body,m(-1,-2,0,0,0,0));
        FrameLayout.LayoutParams narrationLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);
        narrationLp.setMargins(dp(11),0,dp(11),dp(66));
        stage.addView(narration,narrationLp);
        narration.setAlpha(0f);narration.setTranslationY(dp(15));
        narration.animate().alpha(1f).translationY(0f).setStartDelay(260).setDuration(620)
            .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();

        LinearLayout controls=new LinearLayout(this);
        controls.setPadding(dp(16),dp(8),dp(16),dp(10));
        controls.setGravity(Gravity.CENTER_VERTICAL);
        controls.setBackgroundColor(0xff09070e);
        Button next=button(beat==2?"Continue to Classroom  ›":"Continue  ›");
        next.setOnClickListener(v->{
            CadenceUiSounds.play(this,"page");
            if(beat<2){
                p.edit().putInt("bedroom_beat",beat+1).apply();
                renderShreyaStory();
            }else{
                stopCinematicScore();
                p.edit().putInt("step",4).remove("bedroom_beat").remove("story_step").remove("resume_step").apply();
                show("shreya_onboarding");
            }
        });
        controls.addView(next,new LinearLayout.LayoutParams(0,dp(46),1f));
        TextView skip=txt("SKIP SCENE",9,0xffa99ab8,true);
        skip.setGravity(Gravity.CENTER);skip.setPadding(dp(12),0,dp(8),0);
        skip.setOnClickListener(v->{
            stopCinematicScore();
            p.edit().putInt("step",4).remove("bedroom_beat").remove("story_step").remove("resume_step").apply();
            show("shreya_onboarding");
        });
        controls.addView(skip,new LinearLayout.LayoutParams(-2,dp(42)));
        content.addView(stage,new LinearLayout.LayoutParams(-1,getResources().getDisplayMetrics().heightPixels));
        content.addView(controls,new LinearLayout.LayoutParams(-1,-2));
        stage.setAlpha(0f);stage.animate().alpha(1f).setDuration(520).start();
    }

    private void playBedroomCinematicScore(){
        try{
            if(cinematicScore!=null&&cinematicScore.isPlaying())return;
            stopCinematicScore();
            cinematicScore=android.media.MediaPlayer.create(this,R.raw.shreya_bedroom_score);
            if(cinematicScore!=null){cinematicScore.setLooping(true);cinematicScore.setVolume(.34f,.34f);cinematicScore.start();}
        }catch(Exception ignored){}
    }

    private class BedroomAnalysisView extends View{
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final String phone,distractions,displaced;
        private final long started=android.os.SystemClock.uptimeMillis();
        private float reveal=0f;
        BedroomAnalysisView(android.content.Context c,String p,String d,String x){super(c);phone=p;distractions=d;displaced=x;setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
        @Override protected void onDraw(android.graphics.Canvas canvas){
            super.onDraw(canvas);
            float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            float t=Math.min(1f,(android.os.SystemClock.uptimeMillis()-started)/1150f);
            reveal=t;
            android.graphics.RectF card=new android.graphics.RectF(0,0,w,h);
            paint.setColor(0xe914111d);paint.setStyle(android.graphics.Paint.Style.FILL);
            canvas.drawRoundRect(card,dp(19),dp(19),paint);
            paint.setColor(0x887f5da7);paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1));
            canvas.drawRoundRect(card,dp(19),dp(19),paint);paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",android.graphics.Typeface.BOLD));
            paint.setTextSize(dp(9));paint.setColor(0xffc9a5ef);
            canvas.drawText("SELF-REPORTED PHONE USE",dp(15),dp(24),paint);
            paint.setTypeface(android.graphics.Typeface.create("sans-serif",android.graphics.Typeface.NORMAL));
            paint.setTextSize(dp(16));paint.setColor(0xfffaf6ff);
            canvas.drawText(phone,dp(15),dp(49),paint);
            float barLeft=dp(15),barTop=dp(62),barWidth=w-dp(30),barHeight=dp(7);
            paint.setColor(0xff332a3e);canvas.drawRoundRect(barLeft,barTop,barLeft+barWidth,barTop+barHeight,dp(4),dp(4),paint);
            int level=phone.startsWith("Under")?1:phone.startsWith("2–4")?2:phone.startsWith("4–6")?3:phone.startsWith("6–8")?4:phone.startsWith("Over")?5:0;
            if(level>0){
                paint.setColor(0xffb78ae5);
                float fraction=Math.min(1f,level/5f*reveal);
                canvas.drawRoundRect(barLeft,barTop,barLeft+barWidth*fraction,barTop+barHeight,dp(4),dp(4),paint);
            }else{
                paint.setTextSize(dp(8));paint.setColor(0xffbdb0cb);canvas.drawText("No estimate yet",barLeft,barTop+dp(22),paint);
            }
            float y=dp(96);
            paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",android.graphics.Typeface.BOLD));
            paint.setTextSize(dp(9));paint.setColor(0xffc9a5ef);canvas.drawText("ATTENTION PULLS",dp(15),y,paint);
            paint.setTypeface(android.graphics.Typeface.create("sans-serif",android.graphics.Typeface.NORMAL));
            paint.setTextSize(dp(10));paint.setColor(0xffe6deed);
            drawWrapped(canvas,distractions,dp(15),y+dp(17),w-dp(30),dp(14));
            y+=dp(73);
            paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",android.graphics.Typeface.BOLD));
            paint.setTextSize(dp(9));paint.setColor(0xffc9a5ef);canvas.drawText("WHAT GETS PUSHED ASIDE",dp(15),y,paint);
            paint.setTypeface(android.graphics.Typeface.create("sans-serif",android.graphics.Typeface.NORMAL));
            paint.setTextSize(dp(10));paint.setColor(0xffe6deed);
            drawWrapped(canvas,displaced,dp(15),y+dp(17),w-dp(30),dp(14));
            postInvalidateDelayed(40);
        }
        private void drawWrapped(android.graphics.Canvas c,String text,float x,float y,float max,float lineHeight){
            String[] words=text.split("\\s+");String line="";
            for(String word:words){
                String candidate=line.isEmpty()?word:line+" "+word;
                if(paint.measureText(candidate)>max&&!line.isEmpty()){
                    c.drawText(line,x,y,paint);y+=lineHeight;line=word;
                }else line=candidate;
            }
            if(!line.isEmpty())c.drawText(line,x,y,paint);
        }
    }
'''
source = replace_method(source, "    private void renderShreyaStory()", story_method) if "    private void renderShreyaStory()" in source else source.replace("    private void renderCadenzaOnboarding()", story_method + "\n    private void renderCadenzaOnboarding()", 1)
if "    private void renderShreyaStory()" not in source:
    raise SystemExit("Could not insert Bedroom cinematic renderer")

# A quiet, original 32-second ambient score. No percussion or harsh transient sounds.
raw = root / "app/src/main/res/raw"
raw.mkdir(parents=True, exist_ok=True)
wav_path = raw / "shreya_bedroom_score.wav"
sr = 22050
duration = 32.0
notes = [(130.81,0.0,8.0),(164.81,0.0,8.0),(196.00,0.0,8.0),
         (110.00,8.0,8.0),(146.83,8.0,8.0),(174.61,8.0,8.0),
         (123.47,16.0,8.0),(155.56,16.0,8.0),(185.00,16.0,8.0),
         (130.81,24.0,8.0),(164.81,24.0,8.0),(196.00,24.0,8.0)]
with wave.open(str(wav_path), "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
    frames = bytearray()
    for i in range(int(sr*duration)):
        t=i/sr
        value=0.0
        for freq,start,length in notes:
            local=t-start
            if 0<=local<length:
                fade=min(1.0,local/1.8,(length-local)/2.0)
                value += 0.018*max(0.0,fade)*(math.sin(2*math.pi*freq*t)+0.24*math.sin(2*math.pi*freq*2*t))
        # A very soft high-register motif gives the scene a warm, reflective identity.
        for freq,phase in [(392.0,0.0),(493.88,2.4),(587.33,4.8)]:
            local=(t+phase)%7.2
            env=max(0.0,1.0-local/2.4)*max(0.0,min(1.0,(2.4-local)/0.25))
            value += 0.006*env*math.sin(2*math.pi*freq*t)
        fade=min(1.0,t/2.0,(duration-t)/2.0)
        sample=max(-1.0,min(1.0,value*max(0.0,fade)))
        v=int(sample*32767)
        frames.extend(struct.pack("<hh",v,v))
    wf.writeframes(frames)

# Bump only this isolated cutscene build.
gradle = root / "app/build.gradle"
g = gradle.read_text()
g, n1 = re.subn(r"versionCode\s+\d+", "versionCode 105", g, count=1)
g, n2 = re.subn(r"""versionName\s+['"][^'"]+['"]""", "versionName '2.05'", g, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("Could not set Cadence 2.05 metadata")
gradle.write_text(g)
java.write_text(source)

for token in ('putInt("bedroom_beat",0)','show("shreya_story")','BedroomAnalysisView','R.raw.shreya_bedroom_score','Continue to Classroom'):
    if token not in source:
        raise SystemExit("Bedroom cinematic verification failed: "+token)
print("PASS: Chapter 1 Bedroom cinematic integrated; four-question trigger, three animated shots, answer-driven analysis, original ambient score; Cadence 2.05.")
