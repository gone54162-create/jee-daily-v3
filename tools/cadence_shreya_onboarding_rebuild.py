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
        int rid=getResources().getIdentifier("cadence_scene_"+sceneIds[chapter],"drawable",getPackageName());
        if(rid!=0)backdrop.setImageResource(rid);
        backdrop.setScaleX(1.08f);backdrop.setScaleY(1.08f);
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

        FrameLayout actor=shreyaAvatarFrame(moods[step],230,260);
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(230),dp(260),Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        actorLp.topMargin=dp(66);
        stage.addView(actor,actorLp);
        // Shreya stays grounded and still. Expression changes carry the acting; no floating loop.

        TextView line=txt(step==0?"Hey, you're here. Let's begin by understanding what your days actually look like.":shreyaOnboardingPrompt(step,p),12,0xfffff7ff,false);
        line.setGravity(Gravity.CENTER);
        line.setLineSpacing(dp(2),1.0f);
        line.setPadding(dp(5),dp(3),dp(5),dp(3));
        line.setShadowLayer(dp(7),0f,dp(2),0xe6000000);
        FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(dp(286),-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.topMargin=dp(334);
        stage.addView(line,questionLp);
        // Dialogue is anchored in the scene, not animated like a floating HUD.

        LinearLayout lower=new LinearLayout(this);
        lower.setOrientation(LinearLayout.VERTICAL);
        lower.setPadding(dp(16),dp(6),dp(16),dp(8));
        lower.setBackgroundColor(android.graphics.Color.TRANSPARENT);
        lower.setElevation(0f);
        LinearLayout progressHead=new LinearLayout(this);
        progressHead.setGravity(Gravity.CENTER_VERTICAL);
        TextView progress=txt("QUESTION "+(step+1)+" OF "+total,9,0xffcdb7e6,true);
        progressHead.addView(progress,new LinearLayout.LayoutParams(0,-2,1f));
        progressHead.addView(txt(" "+Math.round((step+1)*100f/total)+"%",9,0xffb58ae8,true));
        lower.addView(progressHead,m(-1,-2,0,0,0,7));
        FrameLayout track=new FrameLayout(this);track.setBackground(bg(0xff30283a,8));
        View fill=new View(this);fill.setBackground(bg(0xffbd86f2,8));
        int trackWidth=Math.max(dp(2),(int)((getResources().getDisplayMetrics().widthPixels-dp(64))*((step+1)/17f)));
        track.addView(fill,new FrameLayout.LayoutParams(trackWidth,dp(4),Gravity.LEFT|Gravity.CENTER_VERTICAL));
        lower.addView(track,m(-1,dp(4),0,0,0,9));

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
        Button next=button(step==0?"Let's begin  ✦":step==16?"Enter Cadence  ✦":"Continue  →");
        next.setOnClickListener(v->{
            if((step==3&&!shreyaHasMulti(p,"distractions"))||(step==4&&!shreyaHasMulti(p,"interrupted"))||(step==8&&!shreyaHasMulti(p,"subjects"))){toastOnboarding("Choose at least one answer.");return;}
            String req=step==9?"return_support":step==11?"first_change":step==12?"target_confirm":step==13?"commitment":step==14?"schedule_pref":"";
            if(!req.isEmpty()&&!p.contains(req)){toastOnboarding("Choose an answer before continuing.");return;}
            CadenceUiSounds.play(this,"select");
            int chapterIndex=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;
            boolean chapterEnd=step==3||step==7||step==10||step==13||step==16;
            if(chapterEnd){p.edit().putInt("story_step",chapterIndex).putInt("resume_step",step+1).apply();stopCinematicScore();show("shreya_story");}
            else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}
        });
        controls.addView(next,m(-1,dp(46),0,0,0,4));
        if(step>0){TextView back=txt("‹  Back",10,0xffb8a9c9,true);back.setGravity(Gravity.CENTER);back.setPadding(0,dp(6),0,0);back.setOnClickListener(v->{p.edit().putInt("step",step-1).apply();show("shreya_onboarding");});controls.addView(back,m(-1,dp(26),0,0,0,0));}
        lower.addView(controls,m(-1,-2,0,dp(6),0,0));

        FrameLayout root=new FrameLayout(this);
        root.addView(stage,new FrameLayout.LayoutParams(-1,-1));
        FrameLayout.LayoutParams lowerLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);
        lowerLp.setMargins(dp(10),0,dp(10),dp(10));
        root.addView(lower,lowerLp);
        content.addView(root,m(-1,Math.max(dp(620),getResources().getDisplayMetrics().heightPixels),0,0,0,0));
        speakShreya(step==0?"Hey, you're here. Let's begin by understanding what your days actually look like.":shreyaOnboardingPrompt(step,p));
    }
'''
s = replace_method(s, "    private void renderShreyaOnboarding()", new_method)

# Cinematic chapter scenes cannot be skipped; users can still return to review answers.
s = s.replace('TextView skip=txt("SKIP SCENE",9,0xff8e849a,true);', 'TextView skip=txt("",9,0xff8e849a,true);')
s = s.replace('actions.addView(skip);controls.addView(actions,m(-1,-2,0,0,0,0));', 'controls.addView(actions,m(-1,-2,0,0,0,0));')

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

# Answer options are scene dialogue choices, not rounded app cards or a boxed QA widget.
single = r'''
    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",9,0xffbda9d2,true),m(-1,-2,0,0,0,5));
        String selected=p.getString(key,"");
        for(String value:choices){
            final String choice=value;
            boolean active=value.equals(selected);
            TextView option=txt((active?"✦   ":"   ")+value,13,
                active?0xfff4e7ff:0xffe1d9e9,active);
            option.setGravity(Gravity.CENTER_VERTICAL);
            option.setPadding(dp(8),0,dp(8),0);
            option.setBackgroundColor(android.graphics.Color.TRANSPARENT);
            option.setMinimumHeight(dp(38));
            option.setOnClickListener(v->{
                p.edit().putString(key,choice).apply();
                CadenceUiSounds.play(this,"select");
                show("shreya_onboarding");
            });
            box.addView(option,m(-1,dp(38),0,0,0,1));
            View rule=new View(this);
            rule.setBackgroundColor(0x334f435e);
            box.addView(rule,m(-1,dp(1),dp(8),0,dp(8),0));
        }
    }'''
multi = r'''
    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",9,0xffbda9d2,true),m(-1,-2,0,0,0,5));
        org.json.JSONArray selected;
        try{selected=new org.json.JSONArray(p.getString(key,"[]"));}
        catch(Exception e){selected=new org.json.JSONArray();}
        for(String value:choices){
            boolean active=false;
            for(int i=0;i<selected.length();i++)if(value.equals(selected.optString(i)))active=true;
            final String choice=value;
            TextView option=txt((active?"✦   ":"   ")+value,12,
                active?0xfff4e7ff:0xffe1d9e9,active);
            option.setGravity(Gravity.CENTER_VERTICAL);
            option.setPadding(dp(8),0,dp(8),0);
            option.setBackgroundColor(android.graphics.Color.TRANSPARENT);
            option.setMinimumHeight(dp(36));
            option.setOnClickListener(v->{
                try{
                    org.json.JSONArray old=new org.json.JSONArray(p.getString(key,"[]"));
                    org.json.JSONArray next=new org.json.JSONArray();
                    boolean removed=false;
                    for(int i=0;i<old.length();i++){
                        String item=old.optString(i);
                        if(item.equals(choice)){removed=true;continue;}
                        next.put(item);
                    }
                    if(!removed)next.put(choice);
                    p.edit().putString(key,next.toString()).apply();
                    CadenceUiSounds.play(this,"select");
                    show("shreya_onboarding");
                }catch(Exception ignored){}
            });
            box.addView(option,m(-1,dp(36),0,0,0,1));
            View rule=new View(this);
            rule.setBackgroundColor(0x334f435e);
            box.addView(rule,m(-1,dp(1),dp(8),0,dp(8),0));
        }
    }'''
s = replace_method(s, "    private void shreyaSingleChoices(", single);
s = replace_method(s, "    private void shreyaMultiChoices(", multi);

# Native-resolution scenes are center-cropped without the previous 8% artificial zoom.
s = s.replace('backdrop.setScaleX(1.08f);backdrop.setScaleY(1.08f);','backdrop.setScaleX(1f);backdrop.setScaleY(1f);');
s = s.replace('FrameLayout actor=shreyaAvatarFrame(moods[step],230,260);\n        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(230),dp(260),Gravity.TOP|Gravity.CENTER_HORIZONTAL);\n        actorLp.topMargin=dp(66);\n        stage.addView(actor,actorLp);',
'''FrameLayout actor=shreyaAvatarFrame(moods[step],178,202);
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(178),dp(202),Gravity.BOTTOM|Gravity.RIGHT);
        actorLp.rightMargin=dp(8);
        actorLp.bottomMargin=dp(330);
        stage.addView(actor,actorLp);''');
s = s.replace('TextView line=txt(step==0?"Hey, you're here. Let\'s begin by understanding what your days actually look like.":shreyaOnboardingPrompt(step,p),12,0xfffff7ff,false);\n        line.setGravity(Gravity.CENTER);',
'''TextView line=txt(step==0?"Hey, you're here. Let's begin by understanding what your days actually look like.":shreyaOnboardingPrompt(step,p),13,0xfffff7ff,false);
        line.setGravity(Gravity.CENTER);''');
s = s.replace('FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(dp(286),-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);\n        questionLp.topMargin=dp(334);',
'''FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(dp(292),-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.topMargin=dp(292);''');
s = s.replace('root.addView(lower,lowerLp);',
'''root.addView(lower,lowerLp);
        // Keep Shreya planted immediately above the answer area on every screen size.
        lower.post(()->{
            actorLp.bottomMargin=lower.getHeight()+dp(8);
            actor.setLayoutParams(actorLp);
        });''');
# Remove any remaining scale/translation animation on the character in this renderer.

java.write_text(s)
print("Rebuilt Shreya onboarding renderer: 17 retained questions, five chapter environments, cinematic character staging, dialogue, adaptive answer controls and non-skippable chapter transitions.")
