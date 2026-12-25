from pathlib import Path
import re

activity = Path('app/src/main/java/com/jeedaily/v3/CadenceActivity.java')
s = activity.read_text()

def replace_method(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise SystemExit('Missing method: ' + signature)
    brace = src.find('{', start)
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == '{': depth += 1
        elif src[i] == '}':
            depth -= 1
            if depth == 0:
                return src[:start] + replacement + src[i+1:]
    raise SystemExit('Unclosed method: ' + signature)

# Update selected answers in place; do not rebuild the Activity or reset the ScrollView.
s = replace_method(s, '    private void shreyaSingleChoices(', r'''    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        String selected=p.getString(key,"");
        for(int i=0;i<choices.length;i++){
            final String choice=choices[i];
            shreyaChoiceCard(box,choice,i,choice.equals(selected),false,()->{
                p.edit().putString(key,choice).apply();
                shreyaRefreshChoiceCards(box,p,key,false);
            });
        }
    }
''')
s = replace_method(s, '    private void shreyaMultiChoices(', r'''    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        org.json.JSONArray selected;
        try{selected=new org.json.JSONArray(p.getString(key,"[]"));}
        catch(Exception e){selected=new org.json.JSONArray();}
        for(int i=0;i<choices.length;i++){
            final String choice=choices[i];
            boolean active=false;
            for(int j=0;j<selected.length();j++)if(choice.equals(selected.optString(j)))active=true;
            shreyaChoiceCard(box,choice,i,active,true,()->{
                try{
                    org.json.JSONArray old=new org.json.JSONArray(p.getString(key,"[]"));
                    org.json.JSONArray next=new org.json.JSONArray();
                    boolean removed=false;
                    for(int j=0;j<old.length();j++){
                        String value=old.optString(j);
                        if(value.equals(choice)){removed=true;continue;}
                        next.put(value);
                    }
                    if(!removed)next.put(choice);
                    p.edit().putString(key,next.toString()).apply();
                    shreyaRefreshChoiceCards(box,p,key,true);
                }catch(Exception ignored){}
            });
        }
    }
''')

if '    private void shreyaScrollToQuestion(){' in s:
    s = replace_method(s, '    private void shreyaScrollToQuestion(){', '')
if 'shreyaScrollToQuestion()' in s:
    raise SystemExit('A scroll-to-top call remains after answer-handler repair')

# Give Shreya independent breathing, body sway, and timed blinking while attached.
avatar = r'''    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        final android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        final int[] ids={R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,
            R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,
            R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};
        final int[] sequence;final int frameMs;
        if("welcome".equals(mood)){sequence=new int[]{0,3,0,2};frameMs=720;}
        else if("wave".equals(mood)){sequence=new int[]{3,0,3,0};frameMs=560;}
        else if("listen".equals(mood)){sequence=new int[]{2,1,2,2};frameMs=980;}
        else if("thinking".equals(mood)||"curious".equals(mood)){sequence=new int[]{1,7,1,2};frameMs=1050;}
        else if("explain".equals(mood)){sequence=new int[]{4,5,4,7};frameMs=820;}
        else if("guide".equals(mood)){sequence=new int[]{5,6,5,4};frameMs=900;}
        else if("point".equals(mood)){sequence=new int[]{6,7,6,5};frameMs=760;}
        else if("celebrate".equals(mood)){sequence=new int[]{8,3,8,0};frameMs=430;}
        else{sequence=new int[]{0,2,0,3};frameMs=1100;}

        final android.view.View aura=new android.view.View(this);
        android.graphics.drawable.GradientDrawable auraShape=new android.graphics.drawable.GradientDrawable();
        auraShape.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        auraShape.setGradientType(android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT);
        auraShape.setGradientRadius(dp(Math.max(widthDp,heightDp))*.48f);
        auraShape.setColors(new int[]{0x665d2a83,0x225d2a83,0x005d2a83});
        aura.setBackground(auraShape);aura.setAlpha(.38f);
        frame.addView(aura,new android.widget.FrameLayout.LayoutParams(dp(Math.round(widthDp*.88f)),dp(Math.round(heightDp*.84f)),android.view.Gravity.CENTER));

        final android.widget.ImageView character=new android.widget.ImageView(this);
        character.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        character.setAdjustViewBounds(true);character.setContentDescription("Shreya "+mood);
        final android.graphics.drawable.AnimationDrawable expression=new android.graphics.drawable.AnimationDrawable();
        expression.setOneShot(false);expression.setEnterFadeDuration(130);expression.setExitFadeDuration(130);
        for(int pose:sequence)expression.addFrame(getResources().getDrawable(ids[pose],getTheme()),frameMs);
        character.setImageDrawable(expression);
        character.setPivotX(dp(widthDp)*.5f);character.setPivotY(dp(heightDp)*.78f);
        android.widget.FrameLayout.LayoutParams characterLp=new android.widget.FrameLayout.LayoutParams(-1,-1,android.view.Gravity.CENTER);
        characterLp.setMargins(dp(2),dp(1),dp(2),dp(1));frame.addView(character,characterLp);

        // Short eyelid overlay: blink is independent of the nine full-body expression frames.
        final android.view.View blink=new android.view.View(this){
            private final android.graphics.Paint eyelid=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            @Override protected void onDraw(android.graphics.Canvas canvas){
                super.onDraw(canvas);float side=Math.min(getWidth(),getHeight());if(side<=0)return;
                canvas.save();canvas.translate(0,(getHeight()-side)*.5f);canvas.scale(side/418f,side/418f);
                eyelid.setStyle(android.graphics.Paint.Style.STROKE);eyelid.setStrokeCap(android.graphics.Paint.Cap.ROUND);eyelid.setStrokeJoin(android.graphics.Paint.Join.ROUND);
                eyelid.setStrokeWidth(17f);eyelid.setColor(0xffd5a4f0);
                android.graphics.Path leftEye=new android.graphics.Path();leftEye.moveTo(125,157);leftEye.quadTo(154,174,184,157);canvas.drawPath(leftEye,eyelid);
                android.graphics.Path rightEye=new android.graphics.Path();rightEye.moveTo(216,157);rightEye.quadTo(245,174,275,157);canvas.drawPath(rightEye,eyelid);
                eyelid.setStrokeWidth(4.5f);eyelid.setColor(0xfff1d5ff);canvas.drawPath(leftEye,eyelid);canvas.drawPath(rightEye,eyelid);
                canvas.restore();
            }
        };
        blink.setAlpha(0f);blink.setVisibility(View.INVISIBLE);
        frame.addView(blink,new android.widget.FrameLayout.LayoutParams(-1,-1,android.view.Gravity.CENTER));

        final android.animation.ObjectAnimator breath=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.035f,1f);
        breath.setDuration(3600);breath.setRepeatCount(android.animation.ValueAnimator.INFINITE);breath.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        final android.animation.ObjectAnimator sway=android.animation.ObjectAnimator.ofFloat(character,"rotation",-.9f,.9f,-.45f,.65f,0f);
        sway.setDuration(7200);sway.setRepeatCount(android.animation.ValueAnimator.INFINITE);sway.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        final android.animation.ObjectAnimator drift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(2),0f,dp(1),0f);
        drift.setDuration(4100);drift.setRepeatCount(android.animation.ValueAnimator.INFINITE);drift.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        final android.animation.ObjectAnimator glow=android.animation.ObjectAnimator.ofFloat(aura,"alpha",.24f,.52f,.24f);
        glow.setDuration(4300);glow.setRepeatCount(android.animation.ValueAnimator.INFINITE);glow.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        final android.animation.AnimatorSet motion=new android.animation.AnimatorSet();motion.playTogether(breath,sway,drift,glow);
        final android.os.Handler blinkHandler=new android.os.Handler(android.os.Looper.getMainLooper());
        final long[] blinkIntervals={2850L,4100L,3350L,4650L,3050L};final int[] blinkIndex={0};
        final Runnable[] blinkTask=new Runnable[1];
        blinkTask[0]=()->{
            if(!frame.isAttachedToWindow())return;
            blink.setVisibility(View.VISIBLE);blink.setAlpha(0f);
            blink.animate().alpha(1f).setDuration(35).withEndAction(()->blink.animate().alpha(0f).setDuration(95).withEndAction(()->blink.setVisibility(View.INVISIBLE)).start()).start();
            long delay=blinkIntervals[blinkIndex[0]++%blinkIntervals.length];blinkHandler.postDelayed(blinkTask[0],delay);
        };
        frame.setAlpha(0f);frame.setScaleX(.96f);frame.setScaleY(.96f);frame.setTranslationY(dp(5));
        final boolean[] started={false};
        frame.addOnAttachStateChangeListener(new android.view.View.OnAttachStateChangeListener(){
            @Override public void onViewAttachedToWindow(android.view.View v){
                if(started[0])return;started[0]=true;
                expression.start();motion.start();blinkHandler.postDelayed(blinkTask[0],1250L);
                frame.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(420).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
            }
            @Override public void onViewDetachedFromWindow(android.view.View v){
                expression.stop();motion.cancel();blinkHandler.removeCallbacks(blinkTask[0]);blink.animate().cancel();frame.animate().cancel();
                blink.setAlpha(0f);blink.setVisibility(View.INVISIBLE);started[0]=false;
            }
        });
        return frame;
    }'''
s = replace_method(s, '    private android.widget.FrameLayout shreyaAvatarFrame(', avatar)

helper = r'''    private String shreyaOnboardingPrompt(int step,android.content.SharedPreferences p){
        String goal=p.getString("goal","your goal"),phone=p.getString("phone_time","not sure yet");
        String target=p.getString("focus_target","a manageable block");
        String distractions=shreyaStoryMulti(p,"distractions","nothing selected yet");
        String interrupted=shreyaStoryMulti(p,"interrupted","nothing selected yet");
        String subjects=shreyaStoryMulti(p,"subjects","your priorities");
        switch(step){
            case 0:return "I'm Shreya. This isn't a test. We'll use your answers to shape a practical rhythm, and you can change anything later.";
            case 1:return "What are you working towards? I'll use this only to keep the next suggestions relevant.";
            case 2:return "For "+goal+", the useful starting point is your actual day—not an ideal timetable. Roughly how much time does your phone take?";
            case 3:return "You estimated "+phone.toLowerCase(java.util.Locale.ROOT)+" of phone use. Which apps or habits most often pull your attention away?";
            case 4:return "You marked "+distractions+" as common distractions. When those show up, what tends to get pushed aside?";
            case 5:return "You said "+interrupted+" can lose space. Which description best matches your usual rhythm?";
            case 6:return "A repeatable target matters more than an impressive one. What focus block feels realistic on an ordinary day?";
            case 7:return "Your current target is "+target+". How do you prefer to learn or make progress?";
            case 8:return "You chose "+p.getString("prep_style","your preferred approach").toLowerCase(java.util.Locale.ROOT)+". Which subjects or priorities should stay visible?";
            case 9:return "I'll keep "+subjects+" in view. When you get interrupted, what would help you return to the task?";
            case 10:return "You estimated "+phone.toLowerCase(java.util.Locale.ROOT)+" of phone use. That can include useful, social and relaxing time too; it isn't automatically wasted time.";
            case 11:return "So far, the pattern includes "+distractions+" and "+interrupted+". Which one small change would make the biggest practical difference?";
            case 12:return "Let's check the target against an ordinary day. If it feels too ambitious, making it easier is a sensible choice.";
            case 13:return "A plan only works if it survives imperfect days. Choose the commitment you can return to without turning it into pressure.";
            case 14:return "You don't need a perfect schedule. Which time window usually gives you the best chance to focus?";
            case 15:return "Usage Access is optional. If enabled, Cadence can read app foreground-time totals; it cannot read your messages or private content.";
            default:return "That's enough to create a starting point. You can edit these preferences later, and the plan can change as your routine changes.";
        }
    }

'''
if '    private String shreyaOnboardingPrompt(' not in s:
    anchor='    private void renderShreyaOnboarding(){'
    if anchor not in s: raise SystemExit('Onboarding render anchor missing')
    s=s.replace(anchor,helper+anchor,1)
old='TextView subtitle=txt(lines[step],13,0xffe1d9e9,false);'
new='TextView subtitle=txt(shreyaOnboardingPrompt(step,p),13,0xffe1d9e9,false);'
if old not in s: raise SystemExit('Onboarding subtitle anchor missing')
s=s.replace(old,new,1)

checks=[
    'shreyaRefreshChoiceCards(box,p,key,false)','shreyaRefreshChoiceCards(box,p,key,true)',
    'blinkHandler.postDelayed(blinkTask[0],1250L)',
    'ObjectAnimator.ofFloat(character,"scaleY",1f,1.035f,1f)',
    'ObjectAnimator.ofFloat(character,"rotation",-.9f,.9f,-.45f,.65f,0f)',
    'shreyaOnboardingPrompt(step,p)'
]
missing=[x for x in checks if x not in s]
if missing: raise SystemExit('Phase 2 verification failed: '+', '.join(missing))
if 'show("shreya_onboarding");shreyaScrollToQuestion();' in s:
    raise SystemExit('Old scroll-reset handler remains')
activity.write_text(s)

gradle=Path('app/build.gradle');g=gradle.read_text()
g,n1=re.subn(r'versionCode\s+\d+','versionCode 45',g,count=1)
g,n2=re.subn(r"versionName\s+(['\"])[^'\"]+\1","versionName '1.45'",g,count=1)
if n1!=1 or n2!=1: raise SystemExit('Phase 2 version bump failed')
gradle.write_text(g)
print('Phase 2 repair applied: in-place answer state, scroll retention, independent breathing/sway/blink, and context-aware onboarding dialogue.')

# Phase 2 acceptance checks are also enforced by the APK workflow.
