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
        final String goal=p.getString("goal","your goal");
        final String phone=p.getString("phone_time","Not sure");
        final String distractions=shreyaStoryMulti(p,"distractions","the usual digital interruptions");
        final String displaced=shreyaStoryMulti(p,"interrupted","the things you want to make time for");
        playBedroomCinematicScore();

        final FrameLayout stage=new FrameLayout(this);
        stage.setClipChildren(true);
        stage.setBackgroundColor(0xff08070d);
        final ImageView backdrop=new ImageView(this);
        backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int bgId=getResources().getIdentifier("cadence_chapter_1","drawable",getPackageName());
        if(bgId==0)throw new IllegalStateException("Missing approved Bedroom environment");
        backdrop.setImageResource(bgId);
        stage.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));

        final View atmosphere=new View(this);
        atmosphere.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x18080512,0x10080512,0x55080512,0x9c08070d}));
        stage.addView(atmosphere,new FrameLayout.LayoutParams(-1,-1));

        final BedroomCinematicOverlay effects=new BedroomCinematicOverlay(this,phone,distractions,displaced);
        stage.addView(effects,new FrameLayout.LayoutParams(-1,-1));

        // Independent sprite layer: the approved Shreya pose atlas is animated
        // continuously while the environment and camera move independently.
        final FrameLayout actor=new FrameLayout(this);
        actor.setClipChildren(false);actor.setClipToPadding(false);
        View aura=new View(this);
        android.graphics.drawable.GradientDrawable auraShape=new android.graphics.drawable.GradientDrawable();
        auraShape.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        auraShape.setGradientType(android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT);
        auraShape.setGradientRadius(dp(190));
        auraShape.setColors(new int[]{0x665d348e,0x225d348e,0x005d348e});
        aura.setBackground(auraShape);
        actor.addView(aura,new FrameLayout.LayoutParams(dp(220),dp(220),Gravity.CENTER));
        final ImageView sprite=new ImageView(this);
        sprite.setScaleType(ImageView.ScaleType.FIT_CENTER);
        android.graphics.drawable.AnimationDrawable acting=new android.graphics.drawable.AnimationDrawable();
        acting.setOneShot(false);acting.setEnterFadeDuration(180);acting.setExitFadeDuration(180);
        int[] poses={R.drawable.shreya_pose_1,R.drawable.shreya_pose_0,R.drawable.shreya_pose_7,
            R.drawable.shreya_pose_2,R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,
            R.drawable.shreya_pose_5,R.drawable.shreya_pose_6,R.drawable.shreya_pose_8};
        int[] holds={650,1050,720,850,900,820,1000,900,1250};
        for(int i=0;i<poses.length;i++)acting.addFrame(getResources().getDrawable(poses[i],getTheme()),holds[i]);
        sprite.setImageDrawable(acting);
        actor.addView(sprite,new FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(205),dp(238),Gravity.BOTTOM|Gravity.LEFT);
        actorLp.leftMargin=dp(8);actorLp.bottomMargin=dp(108);
        stage.addView(actor,actorLp);

        final TextView subtitle=txt("",14,0xfffbf7ff,true);
        subtitle.setGravity(Gravity.CENTER);
        subtitle.setMaxLines(3);
        subtitle.setShadowLayer(dp(8),0,dp(2),0xff08060e);
        subtitle.setPadding(dp(25),dp(8),dp(25),dp(14));
        FrameLayout.LayoutParams subtitleLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);
        subtitleLp.setMargins(dp(8),0,dp(8),dp(12));
        stage.addView(subtitle,subtitleLp);

        final TextView chapterTag=txt("CADENCE  ·  CHAPTER 01",9,0xffe0c8f5,true);
        chapterTag.setPadding(dp(16),dp(14),dp(16),dp(10));
        stage.addView(chapterTag,new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.LEFT));

        final TextView skip=txt("SKIP  ›",10,0xffe8d9f3,true);
        skip.setGravity(Gravity.CENTER);skip.setPadding(dp(15),dp(12),dp(15),dp(10));
        stage.addView(skip,new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.RIGHT));
        final LinearLayout footer=new LinearLayout(this);
        footer.setGravity(Gravity.CENTER);
        footer.setPadding(dp(14),dp(5),dp(14),dp(9));
        footer.setBackgroundColor(0xff09070e);
        final Button continueButton=button("Continue to Classroom  ›");
        continueButton.setVisibility(View.GONE);
        footer.addView(continueButton,new LinearLayout.LayoutParams(-1,dp(45)));
        content.addView(stage,new LinearLayout.LayoutParams(-1,0,1f));
        content.addView(footer,new LinearLayout.LayoutParams(-1,-2));

        final android.os.Handler clock=new android.os.Handler(android.os.Looper.getMainLooper());
        final boolean[] finished={false};
        final Runnable[] endScene={null};
        Runnable leave=()->{
            if(finished[0])return;
            finished[0]=true;clock.removeCallbacksAndMessages(null);
            acting.stop();effects.stop();
            stopCinematicScore();
            p.edit().putInt("step",4).remove("bedroom_beat").remove("story_step").remove("resume_step").apply();
            show("shreya_onboarding");
        };
        skip.setOnClickListener(v->{CadenceUiSounds.play(this,"page");leave.run();});
        continueButton.setOnClickListener(v->{CadenceUiSounds.play(this,"page");leave.run();});

        Runnable shot1=()->{
            if(finished[0])return;
            effects.setMode(0);
            subtitle.setText("A quiet room. A thousand small choices waiting to happen.");
            subtitle.animate().alpha(1f).setDuration(500).start();
            backdrop.animate().scaleX(1.08f).scaleY(1.08f).translationX(-dp(8)).setDuration(11000).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator()).start();
            actor.animate().alpha(1f).translationX(0f).translationY(dp(-4)).setDuration(900).start();
        };
        Runnable shot2=()->{
            if(finished[0])return;
            effects.setMode(1);
            subtitle.animate().alpha(0f).setDuration(180).withEndAction(()->{
                subtitle.setText("You said your goal is "+goal+". That's the direction. Now let's look at what competes with it.");
                subtitle.animate().alpha(1f).setDuration(420).start();
            }).start();
            backdrop.animate().scaleX(1.22f).scaleY(1.22f).translationX(dp(26)).translationY(dp(12))
                .setDuration(12500).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator()).start();
            actor.animate().translationX(dp(32)).translationY(dp(-10)).rotation(-2f).setDuration(1100).start();
        };
        Runnable shot3=()->{
            if(finished[0])return;
            effects.setMode(2);
            subtitle.animate().alpha(0f).setDuration(180).withEndAction(()->{
                subtitle.setText("Your estimate: "+phone+". Your selected attention pulls: "+distractions+".");
                subtitle.animate().alpha(1f).setDuration(420).start();
            }).start();
            backdrop.animate().scaleX(1.34f).scaleY(1.34f).translationX(-dp(24)).translationY(-dp(8))
                .setDuration(14500).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator()).start();
            actor.animate().scaleX(.76f).scaleY(.76f).translationX(-dp(42)).translationY(-dp(6)).rotation(1f)
                .setDuration(1000).start();
        };
        Runnable shot4=()->{
            if(finished[0])return;
            effects.setMode(3);
            subtitle.animate().alpha(0f).setDuration(180).withEndAction(()->{
                subtitle.setText("And this is what can get pushed aside: "+displaced+". The trade-off matters more than a screen-time label.");
                subtitle.animate().alpha(1f).setDuration(420).start();
            }).start();
            backdrop.animate().scaleX(1.42f).scaleY(1.42f).translationX(dp(38)).translationY(dp(16))
                .setDuration(12500).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator()).start();
            actor.animate().scaleX(1.18f).scaleY(1.18f).translationX(dp(54)).translationY(dp(16)).rotation(0f)
                .setDuration(1150).start();
        };
        Runnable shot5=()->{
            if(finished[0])return;
            effects.setMode(4);
            subtitle.animate().alpha(0f).setDuration(180).withEndAction(()->{
                subtitle.setText("Protect one realistic study window. Make the biggest distraction less available. Review what changes after a week.");
                subtitle.animate().alpha(1f).setDuration(500).start();
            }).start();
            backdrop.animate().scaleX(1.08f).scaleY(1.08f).translationX(0f).translationY(0f)
                .setDuration(10500).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
            actor.animate().scaleX(.94f).scaleY(.94f).translationX(dp(12)).translationY(dp(-8)).rotation(0f)
                .setDuration(1300).start();
        };
        endScene[0]=()->{
            if(finished[0])return;
            effects.setMode(5);
            subtitle.animate().alpha(0f).setDuration(180).withEndAction(()->{
                subtitle.setText("You don't need a perfect routine. You need a better next step.");
                subtitle.animate().alpha(1f).setDuration(500).start();
            }).start();
            continueButton.setVisibility(View.VISIBLE);
            continueButton.setAlpha(0f);
            continueButton.animate().alpha(1f).setStartDelay(450).setDuration(650).start();
            skip.setVisibility(View.GONE);
        };

        stage.setAlpha(0f);
        stage.animate().alpha(1f).setDuration(850).withEndAction(()->{
            acting.start();
            actor.setAlpha(0f);
            actor.setTranslationX(-getResources().getDisplayMetrics().widthPixels*.78f);
            actor.setTranslationY(dp(9));
            actor.animate().alpha(1f).translationX(0f).translationY(0f).setStartDelay(350).setDuration(1350)
                .setInterpolator(new android.view.animation.DecelerateInterpolator(1.2f)).start();
            shot1.run();
            clock.postDelayed(shot2,11500);
            clock.postDelayed(shot3,27000);
            clock.postDelayed(shot4,45500);
            clock.postDelayed(shot5,65000);
            clock.postDelayed(endScene[0],81500);
        }).start();

        stage.addOnAttachStateChangeListener(new View.OnAttachStateChangeListener(){
            @Override public void onViewAttachedToWindow(View v){}
            @Override public void onViewDetachedFromWindow(View v){
                clock.removeCallbacksAndMessages(null);acting.stop();effects.stop();
                backdrop.animate().cancel();actor.animate().cancel();subtitle.animate().cancel();
            }
        });
    }

    private void playBedroomCinematicScore(){
        try{
            if(cinematicScore!=null&&cinematicScore.isPlaying())return;
            stopCinematicScore();
            cinematicScore=android.media.MediaPlayer.create(this,R.raw.shreya_bedroom_score);
            if(cinematicScore!=null){cinematicScore.setLooping(true);cinematicScore.setVolume(.34f,.34f);cinematicScore.start();}
        }catch(Exception ignored){}
    }

    private class BedroomCinematicOverlay extends View{
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final String phone,distractions,displaced;
        private android.animation.ValueAnimator animator;
        private float phase=0f;
        private int mode=0;
        private boolean active=false;
        BedroomCinematicOverlay(android.content.Context c,String p,String d,String x){
            super(c);phone=p;distractions=d;displaced=x;setLayerType(View.LAYER_TYPE_SOFTWARE,null);
        }
        void setMode(int next){mode=next;invalidate();}
        void stop(){active=false;if(animator!=null)animator.cancel();}
        @Override protected void onAttachedToWindow(){
            super.onAttachedToWindow();
            if(animator==null){
                animator=android.animation.ValueAnimator.ofFloat(0f,1f);
                animator.setDuration(7200);animator.setRepeatCount(android.animation.ValueAnimator.INFINITE);
                animator.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidate();});
            }
            active=true;animator.start();
        }
        @Override protected void onDetachedFromWindow(){stop();super.onDetachedFromWindow();}
        private void color(int c){paint.setColor(c);paint.setStyle(android.graphics.Paint.Style.FILL);paint.setShader(null);paint.clearShadowLayer();}
        @Override protected void onDraw(android.graphics.Canvas canvas){
            super.onDraw(canvas);
            float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            // Animated rain and floating dust give the bedroom a living atmosphere.
            for(int i=0;i<34;i++){
                float x=((i*83f+phase*w*1.8f)%w);
                float y=((i*137f+phase*h*1.35f)%Math.max(1,h*.72f));
                int alpha=mode==4||mode==5?22:38+(int)(28*(.5f+.5f*Math.sin(phase*6+i)));
                color((alpha<<24)|0x00c7b9e7);
                paint.setStrokeWidth(dp(1));
                canvas.drawLine(x,y,x-dp(3),y+dp(12),paint);
            }
            for(int i=0;i<12;i++){
                float x=w*(.08f+.84f*((i/12f+phase*.16f)%1f));
                float y=h*(.18f+.62f*((i*.173f+phase*.11f)%1f));
                color(0x665e3d91);paint.setShadowLayer(dp(8),0,0,0x665e3d91);
                canvas.drawCircle(x,y,dp(1.3f+(i%3)*.55f),paint);paint.clearShadowLayer();
            }
            if(mode>=2&&mode<=4)drawAnalysis(canvas,w,h);
            if(mode>=4){
                android.graphics.drawable.Drawable glow=null;
                paint.setShader(new android.graphics.LinearGradient(0,h*.48f,0,h,
                    new int[]{0x00e6a66d,0x16e6a66d,0x55e6a66d},null,android.graphics.Shader.TileMode.CLAMP));
                canvas.drawRect(0,h*.48f,w,h,paint);paint.setShader(null);
            }
            if(mode==5){
                color(0x22c49be9);canvas.drawRect(0,0,w,h,paint);
            }
            if(active)postInvalidateDelayed(45);
        }
        private void drawAnalysis(android.graphics.Canvas c,float w,float h){
            float left=w*.47f,top=h*.22f,right=w*.94f,bottom=h*.67f;
            float pulse=(float)(.5+.5*Math.sin(phase*Math.PI*2));
            // Flow diagram, not invented percentages: each node is an actual answer.
            paint.setShader(new android.graphics.LinearGradient(left,top,right,bottom,
                new int[]{0xdd20182c,0xdd110f1b},null,android.graphics.Shader.TileMode.CLAMP));
            paint.setStyle(android.graphics.Paint.Style.FILL);
            c.drawRoundRect(left,top,right,bottom,dp(16),dp(16),paint);paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1));
            color(0x997e5cad);paint.setStyle(android.graphics.Paint.Style.STROKE);
            c.drawRoundRect(left,top,right,bottom,dp(16),dp(16),paint);paint.setStyle(android.graphics.Paint.Style.FILL);
            color(0xffd2b2f2);paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",1));
            paint.setTextSize(dp(9));c.drawText("YOUR ANSWERS",left+dp(12),top+dp(20),paint);
            float[] ys={top+dp(55),top+dp(112),top+dp(169)};
            String[] labels={"PHONE USE", "ATTENTION PULL", "PUSHED ASIDE"};
            String[] values={phone,distractions,displaced};
            for(int i=0;i<3;i++){
                color(0x665f4b78);c.drawRoundRect(left+dp(10),ys[i]-dp(13),right-dp(10),ys[i]+dp(26),dp(9),dp(9),paint);
                color(i==0?0xffc49be9:i==1?0xff9e83cf:0xffd8a6b8);
                c.drawCircle(left+dp(22),ys[i]+dp(5),dp(3.2f)+dp(1.2f)*pulse,paint);
                paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",1));
                paint.setTextSize(dp(7));color(0xffbca9ce);c.drawText(labels[i],left+dp(33),ys[i],paint);
                paint.setTypeface(android.graphics.Typeface.create("sans-serif",0));
                paint.setTextSize(dp(8));color(0xfff1eaf8);
                String value=values[i].length()>24?values[i].substring(0,22)+"…":values[i];
                c.drawText(value,left+dp(33),ys[i]+dp(14),paint);
            }
            // Draw animated connecting path and travelling signal.
            color(0x998b6ac0);paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1.5f));
            android.graphics.Path path=new android.graphics.Path();
            path.moveTo(left+dp(22),ys[0]+dp(28));path.cubicTo(left+dp(5),ys[0]+dp(49),left+dp(5),ys[1]-dp(34),left+dp(22),ys[1]-dp(16));
            path.cubicTo(left+dp(5),ys[1]+dp(40),left+dp(5),ys[2]-dp(35),left+dp(22),ys[2]-dp(16));
            c.drawPath(path,paint);paint.setStyle(android.graphics.Paint.Style.FILL);
            float signal=phase*2f%1f;float sy=ys[0]+dp(30)+(ys[2]-ys[0]-dp(30))*signal;
            color(0xffe5c8ff);c.drawCircle(left+dp(22),sy,dp(2.4f),paint);
            color(0xffc9a5ef);paint.setTextSize(dp(7));
            c.drawText("SELF-REPORTED · NOT A SCORE",left+dp(12),bottom-dp(10),paint);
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
g, n1 = re.subn(r"versionCode\s+\d+", "versionCode 106", g, count=1)
g, n2 = re.subn(r"""versionName\s+['"][^'"]+['"]""", "versionName '2.06'", g, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("Could not set Cadence 2.06 metadata")
gradle.write_text(g)
java.write_text(source)

for token in ('private void launchBedroomCutscene','clock.postDelayed(shot2,11500)','clock.postDelayed(shot5,65000)','AnimationDrawable acting','class BedroomCinematicOverlay','R.raw.shreya_bedroom_score','Continue to Classroom'):
    if token not in source:
        raise SystemExit("Bedroom cinematic verification failed: "+token)
print("PASS: Chapter 1 Bedroom cinematic integrated; four-question trigger, continuous five-shot timeline, animated Shreya sprite, environmental effects, answer-driven visualisation and original ambient score; Cadence 2.06.")
