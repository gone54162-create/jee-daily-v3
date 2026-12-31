from pathlib import Path
import sys

root = Path(sys.argv[1])
java = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
s = java.read_text()

def replace_method(source, signature, replacement):
    start = source.find(signature)
    if start < 0:
        raise SystemExit("Missing method: " + signature)
    brace = source.find("{", start)
    depth = 0
    end = -1
    for i in range(brace, len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end < 0:
        raise SystemExit("Unbalanced method: " + signature)
    return source[:start] + replacement + source[end:]

new_method = r'''
    private void renderShreyaOnboarding(){
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);
        android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        final int step=Math.max(0,Math.min(16,p.getInt("step",0)));
        final int total=17;
        final String goal=p.getString("goal","your goal");
        final String[] titles={"A different kind of day begins.","What are you moving towards?","Let's look at your everyday rhythm.","What keeps pulling your attention?","What gets pushed aside?","Every journey has a pattern.","How much focus feels repeatable?","How do you like to learn?","What deserves your attention?","Picture the next hour.","A clearer picture, without judgement.","Choose the first small shift.","Build a target you can return to.","Make a promise you can keep.","When does your mind feel ready?","Let's connect the useful signals.","Your Cadence setup is ready."};
        final String[] moods={"welcome","wave","curious","thinking","explain","thinking","guide","curious","point","listen","thinking","guide","explain","celebrate","curious","explain","celebrate"};
        final int chapter=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;
        final String[] chapterNames={"THE PATTERN","THE FRICTION","THE INTERPRETATION","THE INTERVENTION","THE BEGINNING"};
        final int[] sceneIds={0,1,2,3,4};
        FrameLayout stage=new FrameLayout(this);
        stage.setClipChildren(true);
        stage.setBackgroundColor(0xff08070d);
        ImageView backdrop=new ImageView(this);
        backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int rid=getResources().getIdentifier("cadence_scene_step_"+step,"drawable",getPackageName());
        if(rid!=0)backdrop.setImageResource(rid);
        backdrop.setScaleX(1.035f);backdrop.setScaleY(1.035f);backdrop.setAlpha(0f);backdrop.setTranslationY(dp(10));backdrop.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setDuration(720).setInterpolator(new android.view.animation.DecelerateInterpolator(1.35f)).start();
        stage.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));
        // Keep the illustrated environment still; no artificial camera zoom or pan.
        View shade=new View(this);
        shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x18000000,0x18000000,0x72080710,0xf508070d}));
        stage.addView(shade,new FrameLayout.LayoutParams(-1,-1));

        LinearLayout top=new LinearLayout(this);
        top.setOrientation(LinearLayout.VERTICAL);
        top.setPadding(dp(20),dp(18),dp(20),0);
        TextView brand=txt("CADENCE   /   PERSONAL SETUP",9,0xffe5d8f4,true);
        top.addView(brand);
        TextView chapterLabel=txt("CHAPTER "+(chapter+1)+"  ·  "+chapterNames[chapter],9,0xffd0adf2,true);
        chapterLabel.setPadding(0,dp(8),0,0);
        top.addView(chapterLabel);
        stage.addView(top,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));

        // Shreya is composited into the scene artwork at the room's floor plane.

        // Small floating speech bubble: keep the illustrated scene and Cadenza visible.
        FrameLayout questionBubble=new FrameLayout(this);
        questionBubble.setClipChildren(false);
        android.graphics.drawable.GradientDrawable bubbleSkin=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xe62b2037,0xd9161221});
        bubbleSkin.setCornerRadius(dp(25));
        bubbleSkin.setStroke(dp(1),0x9fc6a5ed);
        questionBubble.setBackground(bubbleSkin);
        questionBubble.setElevation(dp(7));
        TextView line=txt(step==0?"Hey, you're here. Let's begin by understanding what your days actually look like.":shreyaOnboardingPrompt(step,p),14,0xfffff8ff,false);
        line.setGravity(Gravity.CENTER);
        line.setLineSpacing(dp(2),1.0f);
        line.setPadding(dp(15),dp(11),dp(15),dp(11));
        line.setMaxWidth(dp(252));
        questionBubble.addView(line,new FrameLayout.LayoutParams(-1,-2));
        FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(dp(280),-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.setMargins(dp(18),dp(150),dp(18),0);
        stage.addView(questionBubble,questionLp);
        questionBubble.setAlpha(0f);questionBubble.setTranslationY(dp(16));questionBubble.setScaleX(.88f);questionBubble.setScaleY(.88f);
        questionBubble.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f)
            .setStartDelay(100).setDuration(520)
            .setInterpolator(new android.view.animation.OvershootInterpolator(1.25f)).start();
        android.animation.ObjectAnimator bubbleTilt=android.animation.ObjectAnimator.ofFloat(questionBubble,"rotation",-1.1f,1.1f);
        bubbleTilt.setDuration(2800);bubbleTilt.setRepeatCount(-1);bubbleTilt.setRepeatMode(android.animation.ValueAnimator.REVERSE);
        bubbleTilt.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());bubbleTilt.start();
        android.animation.ObjectAnimator bubbleFloat=android.animation.ObjectAnimator.ofFloat(questionBubble,"translationY",dp(-2),dp(3));
        bubbleFloat.setDuration(2100);bubbleFloat.setRepeatCount(-1);bubbleFloat.setRepeatMode(android.animation.ValueAnimator.REVERSE);
        bubbleFloat.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());bubbleFloat.start();

        LinearLayout lower=new LinearLayout(this);
        lower.setOrientation(LinearLayout.VERTICAL);
        lower.setPadding(dp(13),dp(12),dp(13),dp(11));
        lower.setClipChildren(false);lower.setClipToPadding(false);
        // A compact translucent answer dock, not a full-screen purple slab.
        android.graphics.drawable.GradientDrawable answerSkin=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xf02b2238,0xeb17131f});
        answerSkin.setCornerRadius(dp(25));
        answerSkin.setStroke(dp(1),0x9b9c79b8);
        lower.setBackground(answerSkin);
        lower.setElevation(dp(14));
        // Deliberately no numbered question counter or progress bar.

        if(step==0)lower.addView(txt("A few thoughtful questions. Your answers shape a setup you can change later.",12,0xffd6cbdc,false),m(-1,-2,0,0,0,8));
        if(step==1)shreyaSingleChoices(lower,p,"goal",new String[]{"JEE","NEET","School / board exams","College / university","General productivity"});
        if(step==2)shreyaSingleChoices(lower,p,"phone_time",new String[]{"Under 2 hours","2–4 hours","4–6 hours","6–8 hours","Over 8 hours","Not sure"});
        if(step==3)shreyaMultiChoices(lower,p,"distractions",new String[]{"Short-form videos (Shorts / Reels)","Social media feeds","Long-form video / streaming","Games","Messaging / notifications","Browsing / other apps"});
        if(step==4)shreyaMultiChoices(lower,p,"interrupted",new String[]{"Study or coursework","Sleep / winding down","Exercise or movement","Family / offline time","Personal projects","Nothing specific"});
        if(step==5)shreyaSingleChoices(lower,p,"rhythm",new String[]{"Mostly consistent","Good days and difficult days","Often start late","Frequent interruptions","Still finding a routine"});
        if(step==6)shreyaSingleChoices(lower,p,"focus_target",new String[]{"30 minutes","1 hour","2 hours","3 hours","4 hours","5+ hours","Not sure yet"});
        if(step==7)shreyaSingleChoices(lower,p,"prep_style",new String[]{"Lectures + practice questions","Textbooks + problem solving","Revision + mock tests","Projects / independent work","A mix depending on the day"});
        if(step==8)shreyaMultiChoices(lower,p,"subjects",goal.equals("JEE")?new String[]{"Physics","Chemistry","Mathematics"}:goal.equals("NEET")?new String[]{"Physics","Chemistry","Biology"}:new String[]{"Maths / quantitative work","Science","Languages / writing","Projects","Exam preparation","Other"});
        if(step==9)shreyaSingleChoices(lower,p,"return_support",new String[]{"A protected focus session","Fewer notifications","A clear first step","A short planned break","A gentle reminder"});
        if(step==10)lower.addView(txt("Your phone time estimate: "+p.getString("phone_time","unknown")+". Useful, social and relaxing time counts too; it isn't automatically wasted.",12,0xffe1dbe8,false),m(-1,-2,0,0,0,8));
        if(step==11)shreyaSingleChoices(lower,p,"first_change",new String[]{"Protect one study window","Set a boundary for short-form apps","Reduce interruptions","Make starting easier","Track my routine for a week first"});
        if(step==12)shreyaSingleChoices(lower,p,"target_confirm",new String[]{"This feels realistic","Make it a little easier","I'll choose later"});
        if(step==13)shreyaSingleChoices(lower,p,"commitment",new String[]{"I'll focus on showing up","I'll review progress weekly","I'll adjust without giving up","I'll start small and build gradually"});
        if(step==14)shreyaSingleChoices(lower,p,"schedule_pref",new String[]{"Early morning","Late morning / afternoon","Evening","Night","Different every day"});
        if(step==15){
            boolean allowed=shreyaUsageAllowed();
            lower.addView(txt(allowed?"USAGE ACCESS CONNECTED":"OPTIONAL CONNECTION",9,0xffc7b5d9,true),m(-1,-2,0,0,0,6));
            lower.addView(txt("Usage Access lets Cadence read app foreground-time totals. It does not expose messages or private content.",11,0xffd8cfdf,false),m(-1,-2,0,0,0,7));
            Button perm=button(allowed?"Review permission":"Open Usage Access settings");
            perm.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
            lower.addView(perm,m(-1,dp(42),0,0,0,5));
        }
        if(step==16)lower.addView(txt("GOAL  ·  "+goal+"\nPHONE ESTIMATE  ·  "+p.getString("phone_time","Not answered")+"\nFOCUS TARGET  ·  "+p.getString("focus_target","1 hour")+"\nFIRST CHANGE  ·  "+p.getString("first_change","Not selected")+"\nPREFERRED WINDOW  ·  "+p.getString("schedule_pref","Not selected"),11,0xffe1dbe8,false),m(-1,-2,0,0,0,8));

        LinearLayout controls=new LinearLayout(this);controls.setOrientation(LinearLayout.VERTICAL);
        final FrameLayout[] transitionRoot=new FrameLayout[1];
        Button next=button(step==0?"Let's begin  ✦":step==16?"Enter Cadence  ✦":"Continue  →");
        next.setOnClickListener(v->{
            if((step==3&&!shreyaHasMulti(p,"distractions"))||(step==4&&!shreyaHasMulti(p,"interrupted"))||(step==8&&!shreyaHasMulti(p,"subjects"))){toastOnboarding("Choose at least one answer.");return;}
            String req=step==9?"return_support":step==11?"first_change":step==12?"target_confirm":step==13?"commitment":step==14?"schedule_pref":"";
            if(!req.isEmpty()&&!p.contains(req)){toastOnboarding("Choose an answer before continuing.");return;}
            CadenceUiSounds.play(this,"select");
            Runnable advance=()->{
                int chapterIndex=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;
                boolean chapterEnd=step==7||step==10||step==13||step==16; // Chapter 1 has no cutscene; continue directly to Chapter 2 questions.
                if(chapterEnd){p.edit().putInt("story_step",chapterIndex).putInt("resume_step",step+1).apply();stopCinematicScore();show("shreya_story");}
                else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}
            };
            if(transitionRoot[0]!=null)transitionRoot[0].animate().alpha(0f).translationY(dp(8)).setDuration(170).withEndAction(advance).start();
            else advance.run();
        });
        controls.addView(next,m(-1,dp(46),0,0,0,4));
        TextView skipForNow=txt("Skip onboarding for now  ↗",10,0xffbba8d5,true);
        skipForNow.setGravity(Gravity.CENTER);skipForNow.setPadding(dp(8),dp(7),dp(8),dp(7));
        skipForNow.setOnClickListener(v->{
            p.edit().putBoolean("completed",true).putBoolean("skipped_once",true).remove("story_step").remove("resume_step").apply();
            stopCinematicScore();CadenceUiSounds.play(this,"select");show("focus");
        });
        controls.addView(skipForNow,m(-1,dp(32),0,dp(3),0,0));
        if(step>0){TextView back=txt("‹  Back",10,0xffb8a9c9,true);back.setGravity(Gravity.CENTER);back.setPadding(0,dp(6),0,0);back.setOnClickListener(v->{p.edit().putInt("step",step-1).apply();show("shreya_onboarding");});controls.addView(back,m(-1,dp(26),0,0,0,0));}
        lower.addView(controls,m(-1,-2,0,dp(6),0,0));

        FrameLayout root=new FrameLayout(this);
        transitionRoot[0]=root;
        root.addView(stage,new FrameLayout.LayoutParams(-1,-1));
        FrameLayout.LayoutParams lowerLp=new FrameLayout.LayoutParams(-1,(int)(getResources().getDisplayMetrics().heightPixels*0.27f),Gravity.BOTTOM);
        lowerLp.setMargins(dp(10),0,dp(10),dp(9));
        android.widget.ScrollView answerScroll=new android.widget.ScrollView(this);
        answerScroll.setFillViewport(false);
        answerScroll.setClipToPadding(false);
        answerScroll.setVerticalScrollBarEnabled(false);
        answerScroll.addView(lower,new android.widget.ScrollView.LayoutParams(-1,-2));
        root.addView(answerScroll,lowerLp);
        answerScroll.setAlpha(0f);answerScroll.setTranslationY(dp(30));answerScroll.setScaleX(.96f);answerScroll.setScaleY(.96f);
        answerScroll.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f)
            .setStartDelay(110).setDuration(520)
            .setInterpolator(new android.view.animation.OvershootInterpolator(0.72f)).start();
        content.addView(root,m(-1,getResources().getDisplayMetrics().heightPixels,0,0,0,0));
        // Voice is intentionally disabled throughout the onboarding Q&A.

    }
'''
s = replace_method(s, "    private void renderShreyaOnboarding()", new_method)

# Cinematic chapter scenes cannot be skipped; users can still return to review answers.
s = s.replace('TextView skip=txt("SKIP SCENE",9,0xff8e849a,true);', 'TextView skip=txt("SKIP ONBOARDING FOR NOW",9,0xffbba8d5,true);')
s = s.replace('actions.addView(skip);controls.addView(actions,m(-1,-2,0,0,0,0));', 'actions.addView(skip);controls.addView(actions,m(-1,-2,0,0,0,0));')

# Keep Shreya routes exempt from active-session redirection.
old = '''        if (CadenceStore.sessionRunning(this)
                && !target.equals("active_focus")
                && !target.equals("focus_environment") && !target.equals("focus_theme") && !target.equals("focus_sound")) {'''
new = '''        if (CadenceStore.sessionRunning(this)
                && !target.equals("active_focus")
                && !target.equals("focus_environment") && !target.equals("focus_theme") && !target.equals("focus_sound")
                && !target.startsWith("shreya_")) {'''
if old in s:
    s = s.replace(old,new,1)
elif '&& !target.startsWith("shreya_")' not in s:
    raise SystemExit("Could not isolate Shreya navigation from active Focus redirect")


# Preserve the current question index when skipping so setup can be resumed later.
s=s.replace('intro.addView(desc,m(-1,-2,0,0,0,7));',
'''intro.addView(desc,m(-1,-2,0,0,0,7));
        TextView revisit=txt("REVISIT SETUP QUESTIONS  ↗",8,0xffc7b5d9,true);
        revisit.setPadding(0,dp(5),0,0);
        revisit.setOnClickListener(v->{shreyaData().edit().putBoolean("completed",false).apply();show("shreya_onboarding");});
        intro.addView(revisit,m(-1,-2,0,dp(2),0,0));''',1)
# Replace the character renderer itself: one expressive pose per question, grounded and still.
avatar = r'''
    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);
        int pose="welcome".equals(mood)?0:"wave".equals(mood)?3:"listen".equals(mood)?2:
            "thinking".equals(mood)||"curious".equals(mood)?1:"explain".equals(mood)?4:
            "guide".equals(mood)?5:"point".equals(mood)?6:"celebrate".equals(mood)?8:7;
        int[] ids={R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,
            R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,
            R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};
        ImageView character=new ImageView(this);
        character.setScaleType(ImageView.ScaleType.FIT_CENTER);
        character.setAdjustViewBounds(true);
        character.setImageResource(ids[pose]);
        character.setContentDescription("Shreya "+mood);
        character.setTranslationY(0f);
        character.setRotation(0f);
        frame.addView(character,new android.widget.FrameLayout.LayoutParams(-1,-1));
        return frame;
    }'''
s = replace_method(s, "    private android.widget.FrameLayout shreyaAvatarFrame(", avatar)

# Compact two-column answer choices; preserve the original answer keys and multi-select semantics.
single = r'''
    private void cadenzaChoiceGrid(LinearLayout box,String key,String[] choices,boolean multi,android.content.SharedPreferences p){
        android.widget.GridLayout grid=new android.widget.GridLayout(this);
        grid.setColumnCount(2);
        org.json.JSONArray selected=new org.json.JSONArray();
        String one=p.getString(key,"");
        if(multi){try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception ignored){}}
        for(int i=0;i<choices.length;i++){
            final String choice=choices[i];boolean active=false;
            if(multi){for(int j=0;j<selected.length();j++)if(choice.equals(selected.optString(j)))active=true;}
            else active=choice.equals(one);
            final boolean chosen=active;
            LinearLayout tile=new LinearLayout(this);
            tile.setOrientation(LinearLayout.VERTICAL);tile.setGravity(Gravity.CENTER);
            tile.setPadding(dp(5),dp(2),dp(5),dp(2));
            android.graphics.drawable.GradientDrawable shape=new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                new int[]{chosen?0xff49345f:0xff25202e,chosen?0xff30213f:0xff191620});
            shape.setCornerRadius(dp(13));shape.setStroke(dp(chosen?2:1),chosen?0xffc7a0f2:0xff51465d);
            tile.setBackground(shape);
            TextView marker=txt(chosen?"✓":(multi?"＋":"✦"),10,chosen?0xffffffff:0xffbda7d7,true);
            marker.setGravity(Gravity.CENTER);tile.addView(marker,m(-1,dp(11),0,0,0,1));
            TextView label=txt(choice,9,chosen?0xffffffff:0xffe8e0ef,true);
            label.setGravity(Gravity.CENTER);label.setMaxLines(2);
            tile.addView(label,new LinearLayout.LayoutParams(-1,0,1f));
            tile.setClickable(true);tile.setFocusable(true);tile.setAlpha(0f);tile.setScaleX(.94f);tile.setScaleY(.94f);tile.setTranslationY(dp(9));tile.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setStartDelay(120+i*34L).setDuration(360).setInterpolator(new android.view.animation.OvershootInterpolator(1.12f)).start();
            tile.setOnClickListener(v->{
                CadenceUiSounds.play(this,"select");
                if(!multi){p.edit().putString(key,choice).apply();show("shreya_onboarding");}
                else try{
                    org.json.JSONArray prior=new org.json.JSONArray(p.getString(key,"[]")),next=new org.json.JSONArray();boolean removed=false;
                    for(int j=0;j<prior.length();j++){String item=prior.optString(j);if(item.equals(choice)){removed=true;continue;}next.put(item);}
                    if(!removed)next.put(choice);p.edit().putString(key,next.toString()).apply();show("shreya_onboarding");
                }catch(Exception ignored){}
            });
            android.widget.GridLayout.LayoutParams lp=new android.widget.GridLayout.LayoutParams(
                android.widget.GridLayout.spec(i/2,1f),android.widget.GridLayout.spec(i%2,1f));
            lp.width=0;lp.height=dp(40);lp.setMargins(dp(2),dp(2),dp(2),dp(2));grid.addView(tile,lp);
        }
        box.addView(grid,m(-1,-2,0,0,0,3));
    }
    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",9,0xffc7b2e2,true),m(-1,-2,0,0,0,3));
        cadenzaChoiceGrid(box,key,choices,false,p);
    }'''
multi = r'''
    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",9,0xffc7b2e2,true),m(-1,-2,0,0,0,3));
        cadenzaChoiceGrid(box,key,choices,true,p);
    }'''
s = replace_method(s, "    private void shreyaSingleChoices(", single)
s = replace_method(s, "    private void shreyaMultiChoices(", multi)

# Keep the character scene stable and remove the prior artificial camera zoom.
s = s.replace('backdrop.setScaleX(1.08f);backdrop.setScaleY(1.08f);','backdrop.setScaleX(1f);backdrop.setScaleY(1f);')
s = s.replace('FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(dp(286),-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);\\n        questionLp.topMargin=dp(334);',
'''FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.setMargins(dp(18),dp(132),dp(18),0);''')
s = s.replace('FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(dp(292),-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);\\n        questionLp.topMargin=dp(292);',
'''FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.setMargins(dp(18),dp(132),dp(18),0);''')

# Tighten every spoken/displayed onboarding prompt without changing steps or answer keys.
prompt_method = r'''
    private String shreyaOnboardingPrompt(int step,android.content.SharedPreferences p){
        switch(step){
            case 0:return "Hey. Let's make Cadence fit your real day.";
            case 1:return "What's your main goal?";
            case 2:return "About how long are you on your phone each day?";
            case 3:return "What most often pulls you away?";
            case 4:return "What gets pushed aside?";
            case 5:return "Which sounds like your usual week?";
            case 6:return "What focus block feels realistic?";
            case 7:return "How do you prefer to learn?";
            case 8:return "Which subjects or priorities matter most?";
            case 9:return "What helps you get back on task?";
            case 10:return "Phone time isn't all wasted. Some is useful, social or rest.";
            case 11:return "What's one change that would help most?";
            case 12:return "Does this target feel realistic?";
            case 13:return "Which commitment can you keep?";
            case 14:return "When do you focus best?";
            case 15:return "Connect optional Usage Access?";
            default:return "Here's your starting setup.";
        }
    }'''
s = replace_method(s, "    private String shreyaOnboardingPrompt(", prompt_method)

# Replace long vertical rows with compact, animated two-column choices.
choice_methods = r'''
    private void cadenzaCompactChoiceGrid(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices,boolean multi){
        android.widget.GridLayout grid=new android.widget.GridLayout(this);
        grid.setColumnCount(2);
        org.json.JSONArray selected=new org.json.JSONArray();
        String single=p.getString(key,"");
        if(multi){try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception ignored){}}
        for(int i=0;i<choices.length;i++){
            final String choice=choices[i];
            boolean active=false;
            if(multi){for(int j=0;j<selected.length();j++)if(choice.equals(selected.optString(j)))active=true;}
            else active=choice.equals(single);
            TextView tile=txt((active?"✓  ":"")+(multi?"＋  ":"")+choice,10,active?0xffffffff:0xffe6deed,true);
            tile.setGravity(Gravity.CENTER);
            tile.setPadding(dp(7),dp(5),dp(7),dp(5));
            tile.setMinHeight(dp(42));
            tile.setMaxLines(2);
            tile.setTag(choice);
            tile.setBackground(cadenzaChoiceBackground(active));
            tile.setElevation(dp(active?3:1));
            tile.setFocusable(true);
            tile.setClickable(true);
            tile.setContentDescription(choice+(active?", selected":", not selected"));
            tile.setAlpha(0f);tile.setScaleX(.94f);tile.setScaleY(.94f);tile.setTranslationY(dp(7));
            tile.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f)
                .setStartDelay(75+i*42L).setDuration(390)
                .setInterpolator(new android.view.animation.OvershootInterpolator(0.82f)).start();
            tile.setOnClickListener(v->{
                CadenceUiSounds.play(this,"select");
                if(multi){
                    try{
                        org.json.JSONArray old=new org.json.JSONArray(p.getString(key,"[]"));
                        org.json.JSONArray next=new org.json.JSONArray();boolean removed=false;
                        for(int j=0;j<old.length();j++){
                            String item=old.optString(j);
                            if(item.equals(choice)){removed=true;continue;}
                            next.put(item);
                        }
                        if(!removed)next.put(choice);
                        p.edit().putString(key,next.toString()).apply();
                    }catch(Exception ignored){}
                }else p.edit().putString(key,choice).apply();
                org.json.JSONArray now=new org.json.JSONArray();
                String current=p.getString(key,"");
                if(multi){try{now=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception ignored){}}
                for(int j=0;j<grid.getChildCount();j++){
                    View child=grid.getChildAt(j);
                    if(!(child instanceof TextView))continue;
                    TextView option=(TextView)child;
                    String label=String.valueOf(option.getTag());
                    boolean isActive=multi?false:label.equals(current);
                    if(multi)for(int k=0;k<now.length();k++)if(label.equals(now.optString(k)))isActive=true;
                    option.animate().cancel();option.setScaleX(.94f);option.setScaleY(.94f);
                    option.animate().scaleX(1f).scaleY(1f).setDuration(190)
                        .setInterpolator(new android.view.animation.OvershootInterpolator(1.25f)).start();
                    option.setBackground(cadenzaChoiceBackground(isActive));
                    option.setText((isActive?"✓  ":"")+(multi?"＋  ":"")+label);
                    option.setTextColor(isActive?0xffffffff:0xffe6deed);
                    option.setElevation(dp(isActive?3:1));
                    option.setContentDescription(label+(isActive?", selected":", not selected"));
                }
            });
            android.widget.GridLayout.LayoutParams lp=new android.widget.GridLayout.LayoutParams(
                android.widget.GridLayout.spec(i/2,1f),android.widget.GridLayout.spec(i%2,1f));
            lp.width=0;lp.height=dp(43);lp.setMargins(dp(2),dp(2),dp(2),dp(2));
            grid.addView(tile,lp);
        }
        box.addView(grid,m(-1,-2,0,0,0,3));
    }
    private android.graphics.drawable.GradientDrawable cadenzaChoiceBackground(boolean active){
        android.graphics.drawable.GradientDrawable d=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{active?0xff49345f:0xff25202e,active?0xff30213f:0xff191620});
        d.setCornerRadius(dp(12));
        d.setStroke(dp(active?2:1),active?0xffc7a0f2:0xff51465d);
        return d;
    }
    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",8,0xffc7b2e2,true),m(-1,-2,0,0,0,2));
        cadenzaCompactChoiceGrid(box,p,key,choices,false);
    }
    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",8,0xffc7b2e2,true),m(-1,-2,0,0,0,2));
        cadenzaCompactChoiceGrid(box,p,key,choices,true);
    }'''
# Remove the original multi-select helper before inserting its replacement.
s = replace_method(s, "    private void shreyaMultiChoices(", "")
s = replace_method(s, "    private void shreyaSingleChoices(", choice_methods)

# Remove the overlong opening copy; the bubble already introduces the experience.
s = s.replace('A few thoughtful moments. One plan shaped around your real life.', 'Choose what fits. You can change it later.')
s = s.replace('A few thoughtful moments. One plan shaped around your real life.', 'Choose what fits. You can change it later.')

# Make question bubble motion softer and more character-like, without a constant rocking card effect.
s = s.replace('android.animation.ObjectAnimator.ofFloat(questionBubble,"rotation",-1.1f,1.1f)',
              'android.animation.ObjectAnimator.ofFloat(questionBubble,"rotation",-0.45f,0.45f)')
s = s.replace('bubbleTilt.setDuration(2800)', 'bubbleTilt.setDuration(3600)')
s = s.replace('android.animation.ObjectAnimator.ofFloat(questionBubble,"translationY",dp(-2),dp(3))',
              'android.animation.ObjectAnimator.ofFloat(questionBubble,"translationY",dp(-1),dp(2))')
s = s.replace('bubbleFloat.setDuration(2100)', 'bubbleFloat.setDuration(2800)')
s = s.replace('setInterpolator(new android.view.animation.OvershootInterpolator(1.25f))',
              'setInterpolator(new android.view.animation.OvershootInterpolator(0.9f))')
s = s.replace('answerScroll.setTranslationY(dp(22))', 'answerScroll.setTranslationY(dp(14))')
s = s.replace('.setStartDelay(180).setDuration(430)', '.setStartDelay(140).setDuration(360)')


# Make the cinematic story's skip control skip the entire onboarding, not only one scene.
import re
story_skip = r'''skip\.setOnClickListener\(v->\{if\(scene\[0\]<4\)\{.*?\}else\{.*?\}\}\);'''
story_action = r'''skip.setOnClickListener(v->{
            p.edit().putBoolean("completed",true).putBoolean("skipped_once",true).putInt("step",17).remove("story_step").remove("resume_step").apply();
            stopCinematicScore();CadenceUiSounds.play(this,"select");show("focus");
        });'''
s, story_count = re.subn(story_skip, story_action, s, count=1, flags=re.S)
if story_count != 1:
    raise SystemExit("Could not wire story skip to skip the complete onboarding")
java.write_text(s)
java.write_text(s)
java.write_text(s)
print("Applied voice-free onboarding, removed numeric progress, and polished animated answer dock.")
