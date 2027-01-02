# Visual-first Shreya story scenes; voice/TTS is intentionally deferred.
from pathlib import Path

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()
start = s.index("    private void renderShreyaOnboarding(){")
end = s.index("    private void shreyaOptions(", start)

new_block = r"""
    private void renderShreyaOnboarding(){
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(dp(18),dp(12),dp(18),dp(20));
        // Keep the persistent dark page surface visible while the new scene is laid out.
        // Fading the entire content container from alpha 0 exposed a black frame on every step.
        content.setAlpha(1f);content.setTranslationY(dp(10));
        content.animate().translationY(0f).setDuration(300).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        final android.content.SharedPreferences prefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        int step=Math.max(0,Math.min(16,prefs.getInt("step",0)));
        String goal=prefs.getString("goal_path","JEE");
        String phone=prefs.getString("phone_time","4–6 hours");
        String distraction=prefs.getString("distraction","Short videos");
        String challenge=prefs.getString("challenge","Losing time");
        String routine=prefs.getString("routine","Inconsistent");
        String study=prefs.getString("study_goal","2–4 hours");
        String subject=prefs.getString("subject_focus","All subjects");
        String resources=prefs.getString("resources","Self-study");
        String schedule=prefs.getString("schedule_choice","Evening · 6–8 PM");
        int phoneHours=onboardingPhoneHours(phone);
        int yearlyHours=phoneHours*365;
        int goalMinutes=onboardingStudyMinutes(study);
        String question="",speech="",key="";
        String[] choices=null;
        boolean cinematic=step>=9&&step<=11;
        String mood="curious";
        String heading="Let's get to know your routine";
        if(step==0){heading="A different kind of study companion";speech="Hi. I'm Shreya. I’ll get to know how you work, what pulls you away, and what you actually want to achieve. No judgement, no magical productivity promises. Ready?";mood="welcome";}
        else if(step==1){heading="What brings you to Cadence?";question="What are you working towards?";speech="First, tell me what matters to you right now. I’ll shape the questions and the story around your answer.";key="goal_path";choices=new String[]{"JEE","NEET","School / board exams","College / university","General productivity"};mood="reassure";}
        else if(step==2){heading="Let's understand your phone habits";question="Roughly how much time do you spend on your phone each day?";speech="Be honest. This isn't a score, and I'm not here to judge you.";key="phone_time";choices=new String[]{"Under 2 hours","2–4 hours","4–6 hours","6–8 hours","8–10 hours","10+ hours","Not sure"};mood="thinking";}
        else if(step==3){heading="The biggest pull";question="What most often takes you away from what you planned to do?";speech="Pick the one that gets you most often. We can look at the others later.";key="distraction";choices=new String[]{"Short videos / reels","YouTube videos","Social media","Games","Messages and notifications","Streaming","A mix of things"};mood="curious";}
        else if(step==4){heading="What does it cost you?";question="What has been affected the most?";speech="I want to understand the actual impact, not assume that every minute on your phone is wasted.";key="challenge";choices=goal.equals("General productivity")?new String[]{"Personal projects move slowly","I struggle to stay consistent","I lose time I meant to use well","My sleep routine gets disrupted","I get pulled away from people and activities"}:new String[]{"Study or work takes longer","I struggle to concentrate","I postpone important tasks","My sleep or energy suffers","I feel behind on my goals"};mood="concern";}
        else if(step==5){heading="Your current rhythm";question="Which sounds most like your usual routine?";speech="There isn't a perfect answer. I need the version that actually happens, not the version you wish happened.";key="routine";choices=new String[]{"Consistent most days","Good days and bad days","I start strong, then drift","I mostly work near deadlines","I'm still building a routine"};mood="thinking";}
        else if(step==6){heading="A realistic daily target";question="How much focused time could you realistically set aside on a normal day?";speech="Let's start with something sustainable. We can increase it when your routine supports it.";key="study_goal";choices=new String[]{"Under 1 hour","1–2 hours","2–3 hours","3–4 hours","4–6 hours","6+ hours","Not sure yet"};mood="curious";}
        else if(step==7){heading="Your preparation style";question=onboardingExamGoal(goal)?"How are you preparing right now?":"What kind of work do you want to make more consistent?";speech="This helps me make the plan relevant instead of handing everyone the same template.";key="resources";choices=onboardingExamGoal(goal)?new String[]{"Coaching / classes","Books and self-study","Online courses","Test series and practice","A combination"}:goal.startsWith("School")?new String[]{"School classes","Tuition","Books and self-study","Online learning","A combination"}:goal.startsWith("College")?new String[]{"Lectures and assignments","Projects","Independent learning","Exam preparation","A combination"}:new String[]{"Personal projects","Skill learning","Creative practice","Work / freelancing","A combination"};mood="guide";}
        else if(step==8){heading="Where should your effort go?";question=onboardingSubjectQuestion(goal);speech="Choose the area you most want to improve first. Your plan can be edited later.";key="subject_focus";choices=onboardingSubjectChoices(goal);mood="curious";}
        else if(step==9){heading="Let's put your time in perspective";speech="You estimated "+phone+" of phone time each day. That is roughly "+phoneHours+" hours a day, or about "+yearlyHours+" hours across a year if the pattern stayed the same. This is an estimate from your answer, not measured device data.";mood="reflective";}
        else if(step==10){heading="The distraction has a pattern";speech="You said "+distraction.toLowerCase()+" is the biggest pull, and that "+challenge.toLowerCase()+". That gives us a more useful starting point than blaming the phone itself. We can design friction around the moments that matter.";mood="thinking";}
        else if(step==11){heading="Your goal deserves a plan";speech="For "+goal+", you want to focus on "+subject.toLowerCase()+". Your current routine is "+routine.toLowerCase()+". We'll build around the time you said you can realistically protect: "+study+".";mood="reassure";}
        else if(step==12){heading="A plan that starts where you are";speech="Here's the first version. It is a starting point, not a judgement. You can change it whenever your workload changes.";mood="reassure";}
        else if(step==13){heading="Make a commitment you can keep";speech="No dramatic promises. Write one clear commitment that you can actually act on. I'll keep it with your onboarding profile.";mood="guide";}
        else if(step==14){heading="When should your plan happen?";speech="Based on your answers, choose a time window that fits your day. You can edit the schedule inside Cadence later.";mood="curious";}
        else if(step==15){heading="Let's connect Cadence to Android";speech="Two permissions power the core protection features. I'll explain each one, take you to Android settings, and check whether it was actually enabled. Cadence cannot grant these permissions for you.";mood="explain";}
        else {heading="Your next chapter starts here";speech="Your plan is saved. Your goal is "+goal+", your first focus target is "+study+", and your preferred window is "+schedule+". Let's make the next session count.";mood="celebrate";}

        // Speak each onboarding scene once; the neural service has no Android TTS fallback.
        if(prefs.getInt("spoken_step",-1)!=step){
            prefs.edit().putInt("spoken_step",step).apply();
            /* Audio deferred by product scope: onboarding is visual-only. */
        }

        if(step==12){
            int daily=Math.max(30,Math.min(360,goalMinutes));
            CadenceStore.setDailyGoalMinutes(this,daily);
            LinearLayout plan=onboardingCard();
            plan.addView(txt("YOUR FIRST DAILY TARGET",10,0xffc7a6ef,true));
            plan.addView(txt((daily/60)+"h "+(daily%60)+"m focused time",25,WHITE,true),m(-1,-2,0,8,0,4));
            plan.addView(txt("Goal · "+goal,13,WHITE,true),m(-1,-2,0,8,0,4));
            plan.addView(txt("Priority · "+subject,12,MUTED,false),m(-1,-2,0,3,0,4));
            plan.addView(txt("Preparation · "+resources,12,MUTED,false),m(-1,-2,0,3,0,4));
            plan.addView(txt("Main distraction · "+distraction,12,MUTED,false),m(-1,-2,0,3,0,0));
            content.addView(plan,m(-1,-2,0,0,0,14));
            TextView note=txt("This target is connected to Cadence's daily Focus goal. You can edit it from Focus settings.",11,MUTED,false);note.setGravity(Gravity.CENTER);content.addView(note,m(-1,-2,0,0,0,12));
        } else if(step==13){
            TextView title=txt(heading,22,WHITE,true);title.setGravity(Gravity.CENTER);content.addView(title,m(-1,-2,0,0,0,8));
            TextView line=txt(speech,13,0xffe3d9ed,false);line.setGravity(Gravity.CENTER);content.addView(line,m(-1,-2,0,0,0,12));
            android.widget.EditText commitment=new android.widget.EditText(this);
            commitment.setText(prefs.getString("commitment","I will protect my first focused session and begin on time."));
            commitment.setTextColor(WHITE);commitment.setHintTextColor(MUTED);commitment.setHint("Write a commitment you can keep");commitment.setMinLines(3);commitment.setGravity(Gravity.TOP|Gravity.START);
            commitment.setPadding(dp(14),dp(13),dp(14),dp(13));commitment.setBackground(bg(0xff211b29,16));
            content.addView(commitment,m(-1,dp(112),0,dp(8),0,12));
            Button save=button("Save my commitment");save.setOnClickListener(v->{String value=commitment.getText().toString().trim();if(value.length()<8){android.widget.Toast.makeText(this,"Write one clear sentence first.",android.widget.Toast.LENGTH_SHORT).show();return;}prefs.edit().putString("commitment",value).apply();CadenceUiSounds.play(this,"save");prefs.edit().putInt("step",14).apply();show("shreya_onboarding");});content.addView(save,m(-1,dp(48),0,0,0,8));
        } else if(step==14){
            TextView title=txt(heading,22,WHITE,true);title.setGravity(Gravity.CENTER);content.addView(title,m(-1,-2,0,0,0,8));
            TextView line=txt(speech,13,0xffe3d9ed,false);line.setGravity(Gravity.CENTER);content.addView(line,m(-1,-2,0,0,0,12));
            onboardingChoiceCard("Morning · 6–8 AM",schedule,prefs,"schedule_choice");
            onboardingChoiceCard("Afternoon · 2–4 PM",schedule,prefs,"schedule_choice");
            onboardingChoiceCard("Evening · 6–8 PM",schedule,prefs,"schedule_choice");
            onboardingChoiceCard("Night · 8–10 PM",schedule,prefs,"schedule_choice");
        } else if(step==15){
            TextView title=txt(heading,22,WHITE,true);title.setGravity(Gravity.CENTER);content.addView(title,m(-1,-2,0,0,0,8));
            TextView line=txt(speech,13,0xffe3d9ed,false);line.setGravity(Gravity.CENTER);content.addView(line,m(-1,-2,0,0,0,12));
            boolean usage=shreyaUsageAllowed(),access=hasAccessibilityAccess();
            onboardingPermissionCard("Usage Access","Lets Cadence read Android's app foreground-time totals for Screen Time and allowance features. It does not read messages or the content of videos.",usage,()->openUsageAccess());
            onboardingPermissionCard("Accessibility access","Lets Cadence detect selected distracting apps and enforce the blocking features you choose. It can observe app/window changes; it does not read message contents.",access,()->beginRestrictedPermissionSetup("accessibility"));
            TextView state=txt((usage&&access)?"Both required permissions are enabled.":"Complete both steps, then return here so Cadence can verify them.",11,(usage&&access)?0xff9fe0bc:0xffd8b8f5,true);state.setGravity(Gravity.CENTER);content.addView(state,m(-1,-2,0,dp(8),0,8));
        } else if(step>=9&&step<=11){
            android.widget.FrameLayout sceneFrame=new android.widget.FrameLayout(this);
            OnboardingVisual visual=new OnboardingVisual(this,step-9,phoneHours);
            sceneFrame.addView(visual,new android.widget.FrameLayout.LayoutParams(-1,-1));
            android.widget.FrameLayout shreya=shreyaAvatarFrame(mood,dp(step==9?124:step==10?142:116),dp(step==9?124:step==10?142:116));
            int mascotGravity=step==9?(Gravity.LEFT|Gravity.BOTTOM):step==10?(Gravity.RIGHT|Gravity.CENTER_VERTICAL):(Gravity.RIGHT|Gravity.BOTTOM);
            android.widget.FrameLayout.LayoutParams mascotLp=new android.widget.FrameLayout.LayoutParams(dp(step==10?142:124),dp(step==10?142:124),mascotGravity);
            mascotLp.leftMargin=dp(8);mascotLp.rightMargin=dp(8);mascotLp.bottomMargin=dp(3);
            shreya.setRotation(step==9?-10f:step==10?8f:-5f);
            shreya.setScaleX(.72f);shreya.setScaleY(.72f);shreya.setAlpha(0f);
            sceneFrame.addView(shreya,mascotLp);
            shreya.animate().alpha(1f).scaleX(1f).scaleY(1f).rotation(0f).translationY(-dp(8)).setDuration(760).setInterpolator(new android.view.animation.OvershootInterpolator(1.05f)).start();
            content.addView(sceneFrame,m(-1,dp(310),0,0,0,14));
            TextView metric=txt(step==9?phoneHours+" HOURS / DAY  ·  "+yearlyHours+" HOURS / YEAR":step==10?distraction.toUpperCase(java.util.Locale.ROOT):goal.toUpperCase(java.util.Locale.ROOT),11,0xffd6b9f4,true);metric.setGravity(Gravity.CENTER);content.addView(metric,m(-1,-2,0,0,0,8));
        }

        if(step!=13&&step!=14&&step!=15){
            if(!cinematic&&step>0){
                int mascotSize=(step==1||step==16)?dp(148):(step%3==0?dp(126):dp(138));
                android.widget.FrameLayout poseStage=new android.widget.FrameLayout(this);
                android.widget.FrameLayout mascot=shreyaAvatarFrame(mood,mascotSize,mascotSize);
                int poseGravity=(step%4==1)?(Gravity.LEFT|Gravity.CENTER_VERTICAL):(step%4==2)?(Gravity.RIGHT|Gravity.CENTER_VERTICAL):(step%4==3)?(Gravity.CENTER|Gravity.TOP):(Gravity.CENTER|Gravity.BOTTOM);
                android.widget.FrameLayout.LayoutParams poseLp=new android.widget.FrameLayout.LayoutParams(mascotSize,mascotSize,poseGravity);
                poseLp.leftMargin=dp(14);poseLp.rightMargin=dp(14);poseLp.topMargin=dp(2);poseLp.bottomMargin=dp(2);
                mascot.setAlpha(0f);mascot.setScaleX(.62f);mascot.setScaleY(.78f);
                mascot.setTranslationX((step%2==0?1:-1)*dp(42));mascot.setTranslationY(dp(step%3==0?22:-12));
                mascot.setRotation(step%2==0?13f:-13f);
                poseStage.addView(mascot,poseLp);
                content.addView(poseStage,m(-1,dp(166),0,0,0,8));
                mascot.animate().alpha(1f).scaleX(1f).scaleY(1f).translationX(0f).translationY(0f).rotation(step%3==0?2f:0f).setDuration(760).setInterpolator(new android.view.animation.OvershootInterpolator(1.12f)).withEndAction(()->{
                    android.animation.ObjectAnimator sway=android.animation.ObjectAnimator.ofFloat(mascot,"rotation",-2.4f,2.4f);
                    sway.setDuration(1550);sway.setRepeatCount(android.animation.ValueAnimator.INFINITE);sway.setRepeatMode(android.animation.ValueAnimator.REVERSE);sway.start();
                    android.animation.ObjectAnimator breathe=android.animation.ObjectAnimator.ofFloat(mascot,"scaleY",1f,1.035f,.99f,1f);
                    breathe.setDuration(2100);breathe.setRepeatCount(android.animation.ValueAnimator.INFINITE);breathe.start();
                }).start();
            }
            TextView title=txt(heading,step==0?25:22,WHITE,true);title.setGravity(Gravity.CENTER);content.addView(title,m(-1,-2,0,0,0,8));
            if(step!=12){
                TextView line=txt(speech,14,0xffe3d9ed,false);line.setGravity(Gravity.CENTER);line.setLineSpacing(dp(3),1f);content.addView(line,m(-1,-2,0,0,0,12));
            }
            if(step==0||step==1||step==2||step==3||step==4||step==5||step==6||step==7||step==8){
                if(step>0){
                    TextView questionView=txt(question,16,WHITE,true);questionView.setGravity(Gravity.CENTER);content.addView(questionView,m(-1,-2,0,0,0,10));
                }
                if(choices!=null) onboardingChoices(prefs,key,choices);
            }
        } else {
            // Headers for commitment, schedule and permission steps are placed before their controls.
        }

        if(step==0||step==9||step==10||step==11||step==12||step==16){
            if(prefs.getInt("spoken_step",-1)!=step){prefs.edit().putInt("spoken_step",step).apply();/* Audio deferred by product scope: onboarding is visual-only. */}
        } else if(prefs.getInt("spoken_step",-1)!=step){
            prefs.edit().putInt("spoken_step",step).apply();/* Audio deferred by product scope: onboarding is visual-only. */
        }
        if(step>0&&step<16){
            Button back=button("Back");back.setOnClickListener(v->{prefs.edit().putInt("step",step-1).apply();show("shreya_onboarding");});content.addView(back,m(-1,dp(42),0,0,0,6));
        }
        if(step!=13){
            Button next=button(step==0?"Let's begin":step==16?"Enter Cadence":step==15?"Verify permissions and continue":step==12?"Use this plan":step==14?"Save my schedule":"Continue");
            next.setOnClickListener(v->{
                if(step>=1&&step<=8){
                    String required=step==1?"goal_path":step==2?"phone_time":step==3?"distraction":step==4?"challenge":step==5?"routine":step==6?"study_goal":step==7?"resources":"subject_focus";
                    if(prefs.getString(required,"").trim().isEmpty()){android.widget.Toast.makeText(this,"Choose an answer before continuing.",android.widget.Toast.LENGTH_SHORT).show();return;}
                }
                if(step==14){
                    String chosen=prefs.getString("schedule_choice","Evening · 6–8 PM");
                    CadenceStore.saveSchedule(this,"My study plan",chosen,"Daily");
                    prefs.edit().putString("schedule_choice",chosen).apply();
                }
                if(step==15&&(!shreyaUsageAllowed()||!hasAccessibilityAccess())){android.widget.Toast.makeText(this,"Cadence still needs both permissions. Complete the Android settings steps first.",android.widget.Toast.LENGTH_LONG).show();return;}
                if(step==16){prefs.edit().putBoolean("completed",true).putInt("step",17).apply();CadenceUiSounds.play(this,"complete");show("focus");return;}
                CadenceUiSounds.play(this,step>=9?"complete":"select");
                prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");
            });
            content.addView(next,m(-1,dp(50),0,0,0,4));
        }
    }

    private LinearLayout onboardingCard(){
        LinearLayout card=new LinearLayout(this);card.setOrientation(LinearLayout.VERTICAL);card.setPadding(dp(16),dp(16),dp(16),dp(16));card.setBackground(bg(0xff211b29,18));return card;
    }
    private boolean onboardingExamGoal(String goal){return goal.equals("JEE")||goal.equals("NEET")||goal.startsWith("School");}
    private String onboardingSubjectQuestion(String goal){
        if(goal.equals("JEE"))return "Which subject needs the most attention right now?";
        if(goal.equals("NEET"))return "Which area needs the most attention right now?";
        if(goal.startsWith("School"))return "Which subject or area matters most right now?";
        if(goal.startsWith("College"))return "What do you want to make progress on?";
        return "What would you most like to make progress on?";
    }
    private String[] onboardingSubjectChoices(String goal){
        if(goal.equals("JEE"))return new String[]{"Physics","Chemistry","Mathematics","All three"};
        if(goal.equals("NEET"))return new String[]{"Biology","Physics","Chemistry","All three"};
        if(goal.startsWith("School"))return new String[]{"Mathematics","Science","Languages","Humanities","Multiple subjects"};
        if(goal.startsWith("College"))return new String[]{"Coursework","Projects","Exams","Skill development"};
        return new String[]{"Learning a skill","Personal projects","Creative work","Work / freelancing","Daily routine"};
    }
    private int onboardingPhoneHours(String value){
        if(value.startsWith("Under"))return 1;if(value.startsWith("2"))return 3;if(value.startsWith("4"))return 5;if(value.startsWith("6"))return 7;if(value.startsWith("8"))return 9;if(value.startsWith("10"))return 11;return 5;
    }
    private int onboardingStudyMinutes(String value){
        if(value.startsWith("Under"))return 45;if(value.startsWith("1–2"))return 90;if(value.startsWith("2–3"))return 150;if(value.startsWith("2–4"))return 180;if(value.startsWith("3–4"))return 210;if(value.startsWith("4–6"))return 300;if(value.startsWith("6+"))return 360;return 120;
    }
    private void onboardingChoices(android.content.SharedPreferences prefs,String key,String[] choices){
        String selected=prefs.getString(key,"");
        for(String value:choices){
            Button option=button((value.equals(selected)?"✦  ":"○  ")+value);option.setTextSize(13);option.setGravity(Gravity.CENTER_VERTICAL|Gravity.LEFT);
            option.setTextColor(value.equals(selected)?0xfff0dfff:WHITE);option.setBackground(bg(value.equals(selected)?0xff56366e:0xff26222d,14));
            option.setOnClickListener(v->{prefs.edit().putString(key,value).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");});
            content.addView(option,m(-1,dp(46),0,0,0,6));
        }
    }
    private void onboardingChoiceCard(String value,String selected,android.content.SharedPreferences prefs,String key){
        Button option=button((value.equals(selected)?"✦  ":"○  ")+value);option.setTextSize(13);option.setGravity(Gravity.CENTER_VERTICAL|Gravity.LEFT);option.setTextColor(value.equals(selected)?0xfff0dfff:WHITE);option.setBackground(bg(value.equals(selected)?0xff56366e:0xff26222d,14));
        option.setOnClickListener(v->{prefs.edit().putString(key,value).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");});content.addView(option,m(-1,dp(50),0,0,0,7));
    }
    private void onboardingPermissionCard(String title,String description,boolean granted,Runnable action){
        LinearLayout card=onboardingCard();card.addView(txt(title.toUpperCase(java.util.Locale.ROOT),10,0xffc7a6ef,true));
        card.addView(txt(description,12,MUTED,false),m(-1,-2,0,7,0,9));
        card.addView(txt(granted?"✓  ENABLED":"NOT YET ENABLED",10,granted?0xff9fe0bc:0xffffc0d0,true),m(-1,-2,0,0,0,8));
        Button open=button(granted?"Review Android settings":"Open Android settings");open.setOnClickListener(v->action.run());card.addView(open,m(-1,dp(44),0,0,0,0));content.addView(card,m(-1,-2,0,0,0,10));
    }
    private final class OnboardingVisual extends View{
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.RectF rect=new android.graphics.RectF();
        private final int scene,hours;private final long start=System.currentTimeMillis();
        OnboardingVisual(Context c,int scene,int hours){super(c);this.scene=scene;this.hours=hours;setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
        private void fill(android.graphics.Canvas c,int color){paint.setShader(null);paint.setColor(color);paint.setStyle(android.graphics.Paint.Style.FILL);}
        private void stroke(android.graphics.Canvas c,int color,float width){paint.setShader(null);paint.setColor(color);paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(width);paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);}
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            float t=(System.currentTimeMillis()-start)/1000f, cx=w*.5f, cy=h*.46f;
            c.save();c.clipRect(0,0,w,h);
            // Slow camera drift and a restrained push-in make the story feel like a scene,
            // while the fixed clip keeps every animated layer inside the rounded viewport.
            float cameraZoom=1f+0.018f*(.5f+.5f*(float)Math.sin(t*.24f));
            float cameraPanX=(float)Math.sin(t*.19f)*dp(3.5f);
            float cameraPanY=(float)Math.cos(t*.16f)*dp(2.5f);
            c.translate(cx+cameraPanX,cy+cameraPanY);c.scale(cameraZoom,cameraZoom);c.translate(-cx,-cy);
            paint.setShader(new android.graphics.LinearGradient(0,0,w,h,new int[]{0xff332047,0xff171321,0xff09090f},null,android.graphics.Shader.TileMode.CLAMP));c.drawRect(0,0,w,h,paint);paint.setShader(null);
            paint.setShader(new android.graphics.RadialGradient(cx+((float)Math.sin(t*.18f)*w*.08f),cy,w*.72f,new int[]{0x995f3b83,0x333a2858,0x00090810},null,android.graphics.Shader.TileMode.CLAMP));c.drawRect(0,0,w,h,paint);paint.setShader(null);
            // Distant atmospheric layers and a slow parallax horizon.
            android.graphics.Path ridge=new android.graphics.Path();ridge.moveTo(0,h*.72f);ridge.cubicTo(w*.18f,h*.54f,w*.27f,h*.83f,w*.48f,h*.67f);ridge.cubicTo(w*.67f,h*.51f,w*.82f,h*.78f,w,h*.59f);ridge.lineTo(w,h);ridge.lineTo(0,h);ridge.close();fill(c,0xff171322);c.drawPath(ridge,paint);
            android.graphics.Path foreground=new android.graphics.Path();foreground.moveTo(0,h*.84f);foreground.cubicTo(w*.24f,h*.73f,w*.38f,h*.94f,w*.61f,h*.79f);foreground.cubicTo(w*.78f,h*.69f,w*.9f,h*.88f,w,h*.76f);foreground.lineTo(w,h);foreground.lineTo(0,h);foreground.close();fill(c,0xff0e0d16);c.drawPath(foreground,paint);
            for(int i=0;i<34;i++){float x=(i*79f+(float)Math.sin(t*.22f+i*1.7f)*dp(12))%w;float y=(i*43f+(float)Math.cos(t*.17f+i)*dp(7))% (h*.72f);float pulse=.45f+.55f*(float)Math.sin(t*1.2f+i);fill(c,(i%4==0?0x99d8b4ff:0x557c70ad));c.drawCircle(x,y,dp(0.7f+(i%3)*.45f)*(.7f+pulse*.3f),paint);}
            // A luminous orbit gives the scene depth instead of a flat text card.
            float orbit=dp(65)+(float)Math.sin(t*.55f)*dp(3);stroke(c,0x557d5ca6,dp(1));rect.set(cx-orbit*1.48f,cy-orbit*.66f,cx+orbit*1.48f,cy+orbit*.66f);c.drawOval(rect,paint);
            stroke(c,0x997e5ba8,dp(1));rect.set(cx-orbit,cy-orbit*.55f,cx+orbit,cy+orbit*.55f);c.drawArc(rect,(t*8f)%360,205,false,paint);
            float orbX=cx+(float)Math.cos(t*.42f)*orbit*1.42f,orbY=cy+(float)Math.sin(t*.42f)*orbit*.48f;
            paint.setShader(new android.graphics.RadialGradient(orbX,orbY,dp(19),new int[]{0xfff0dfff,0x997d55b8,0x007d55b8},null,android.graphics.Shader.TileMode.CLAMP));c.drawCircle(orbX,orbY,dp(19),paint);paint.setShader(null);
            // Three distinct narrative set-pieces, each with its own animated visual metaphor.
            if(scene==0){
                // A star-built India/time constellation: phone hours become a year of visible time.
                float mapScale=Math.min(w,h)*.43f;
                c.save();c.translate(cx,cy-dp(2));c.scale(mapScale,mapScale);
                android.graphics.Path india=new android.graphics.Path();
                india.moveTo(-.18f,-.53f);india.cubicTo(-.05f,-.49f,.04f,-.43f,.16f,-.41f);
                india.cubicTo(.20f,-.31f,.17f,-.22f,.28f,-.14f);india.cubicTo(.24f,-.02f,.18f,.03f,.23f,.14f);
                india.cubicTo(.17f,.25f,.13f,.37f,.09f,.48f);india.cubicTo(.05f,.61f,.01f,.70f,-.04f,.76f);
                india.cubicTo(-.12f,.62f,-.15f,.49f,-.21f,.37f);india.cubicTo(-.28f,.27f,-.24f,.14f,-.32f,.04f);
                india.cubicTo(-.28f,-.08f,-.34f,-.19f,-.27f,-.29f);india.cubicTo(-.31f,-.40f,-.24f,-.47f,-.18f,-.53f);india.close();
                paint.setShader(new android.graphics.LinearGradient(-.2f,-.5f,.2f,.7f,new int[]{0x996d4aa0,0x55432a70,0x22301c52},null,android.graphics.Shader.TileMode.CLAMP));c.drawPath(india,paint);paint.setShader(null);
                stroke(c,0xffbd9bf1,dp(1.5f)/mapScale);c.drawPath(india,paint);
                float[] nx={-.18f,-.48f,-.04f,-.42f,.12f,-.36f,.19f,-.18f,.25f,-.02f,.20f,.12f,.12f,.35f,.02f,.62f,-.08f,.45f,-.16f,.26f,-.27f,.08f,-.31f,-.16f,-.25f,-.35f};
                for(int i=0;i<nx.length;i+=2){
                    float x=nx[i],y=nx[i+1];
                    if(i>=2){stroke(c,0x667c5caa,dp(1)/mapScale);c.drawLine(nx[i-2],nx[i-1],x,y,paint);}
                    float pulse=.55f+.45f*(float)Math.sin(t*1.6f+i);
                    fill(c,i%4==0?0xfff0d8ff:0xffc59ce9);c.drawCircle(x,y,dp((i%6==0?3.1f:1.7f)*pulse)/mapScale,paint);
                }
                for(int i=0;i<34;i++){
                    float a=i*2.39996f,rr=.18f+.34f*((i*17)%31)/31f;
                    float x=(float)Math.cos(a)*rr,y=(float)Math.sin(a)*rr;
                    float pulse=.45f+.55f*(float)Math.sin(t*1.35f+i*.7f);
                    fill(c,0x99e8d2ff);c.drawCircle(x,y,dp(.8f+1.3f*pulse)/mapScale,paint);
                }
                c.restore();
                float arcReveal=Math.max(0f,Math.min(1f,t/1.45f));
                fill(c,0xfff0e3ff);paint.setTextAlign(android.graphics.Paint.Align.CENTER);paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",0));paint.setTextSize(dp(20));c.drawText(hours+" HOURS",cx,cy+dp(88),paint);
                fill(c,0xffc6afd9);paint.setTextSize(dp(9));paint.setTypeface(android.graphics.Typeface.create("sans-serif",android.graphics.Typeface.BOLD));c.drawText("EVERY DAY  ×  365 DAYS",cx,cy+dp(105),paint);
                stroke(c,0xffd8b9f4,dp(2));c.drawArc(cx-dp(83),cy-dp(83),cx+dp(83),cy+dp(83),-90,Math.min(330,hours*30)*arcReveal,false,paint);
            }else if(scene==1){
                // A human profile assembled from particles while distraction symbols orbit and collapse inward.
                android.graphics.Path head=new android.graphics.Path();
                head.moveTo(cx+dp(18),cy-dp(68));head.cubicTo(cx+dp(62),cy-dp(66),cx+dp(69),cy-dp(26),cx+dp(49),cy-dp(5));
                head.lineTo(cx+dp(62),cy+dp(12));head.lineTo(cx+dp(45),cy+dp(20));head.cubicTo(cx+dp(42),cy+dp(48),cx+dp(16),cy+dp(65),cx-dp(15),cy+dp(57));
                head.cubicTo(cx-dp(56),cy+dp(45),cx-dp(65),cy-dp(4),cx-dp(50),cy-dp(40));head.cubicTo(cx-dp(39),cy-dp(70),cx-dp(5),cy-dp(82),cx+dp(18),cy-dp(68));head.close();
                float assemble=Math.max(0f,Math.min(1f,t/2.6f));float assembleEase=assemble*assemble*(3f-2f*assemble);
                paint.setShader(new android.graphics.LinearGradient(cx-dp(45),cy-dp(65),cx+dp(50),cy+dp(60),new int[]{0xff49336a,0xff21172f,0xff100d1a},null,android.graphics.Shader.TileMode.CLAMP));paint.setAlpha((int)(145*assembleEase));c.drawPath(head,paint);paint.setAlpha(255);paint.setShader(null);
                stroke(c,0xffa986db,dp(2.2f));paint.setAlpha((int)(255*assembleEase));c.drawPath(head,paint);paint.setAlpha(255);
                // Particles travel inward from a loose halo and lock onto the silhouette contour.
                // The shape is revealed in sync, so the human profile is visibly assembled rather than pre-drawn.
                for(int i=0;i<76;i++){
                    float a=(float)(Math.PI*2*i/76.0),pulse=.55f+.45f*(float)Math.sin(t*1.8f+i*.63f);
                    float tx=cx+(float)Math.cos(a)*dp(51),ty=cy+(float)Math.sin(a)*dp(65);
                    float spread=dp(48+(i%7)*7);float startX=cx+(float)Math.cos(a*1.37f+i*.11f)*spread;
                    float startY=cy+(float)Math.sin(a*1.19f+i*.17f)*spread*1.18f;
                    float drift=(1f-assembleEase)*dp(5)*(float)Math.sin(t*2.1f+i);
                    float x=startX+(tx-startX)*assembleEase+drift;
                    float y=startY+(ty-startY)*assembleEase-drift*.6f;
                    fill(c,i%5==0?0xfff0d8ff:0x997e63b8);
                    c.drawCircle(x,y,dp((i%4==0?2.1f:1.1f)*pulse),paint);
                }
                String[] glyphs={"▶","◎","✦","⌁","▣"};float pathProgress=(t*.22f)%1f;
                for(int i=0;i<5;i++){
                    float a=(float)(-Math.PI*.82+i*Math.PI*.39+t*.14f),glyphOrbit=dp(91+(i%2)*7);
                    float x=cx+(float)Math.cos(a)*glyphOrbit,y=cy+(float)Math.sin(a)*glyphOrbit*.72f;
                    rect.set(x-dp(13),y-dp(13),x+dp(13),y+dp(13));fill(c,0xff33234d);c.drawRoundRect(rect,dp(7),dp(7),paint);
                    stroke(c,0x997e5bb0,dp(1));c.drawRoundRect(rect,dp(7),dp(7),paint);
                    fill(c,0xfff0dfff);paint.setTextAlign(android.graphics.Paint.Align.CENTER);paint.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);paint.setTextSize(dp(11));c.drawText(glyphs[i],x,y+dp(4),paint);
                }
                float pulseX=cx-dp(78)+dp(156)*pathProgress,pulseY=cy+dp(72)-dp(130)*pathProgress;
                paint.setShader(new android.graphics.RadialGradient(pulseX,pulseY,dp(21),new int[]{0xfff0dfff,0x887d55b8,0x007d55b8},null,android.graphics.Shader.TileMode.CLAMP));c.drawCircle(pulseX,pulseY,dp(21),paint);paint.setShader(null);
                fill(c,0xffe6d6f5);paint.setTextAlign(android.graphics.Paint.Align.CENTER);paint.setTextSize(dp(18));paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",0));c.drawText("A pattern, not a flaw",cx,cy+dp(105),paint);
            }else{
                // Scene 11: distractions orbit as separate fragments, then resolve into a
                // perspective cube. The cube rotates in 3D projection and its route lights
                // travel across the faces; this is a transformation, not camera drift.
                float assemble=Math.max(0f,Math.min(1f,t/2.35f));
                float ease=assemble*assemble*(3f-2f*assemble);
                float cubeYaw=(float)Math.sin(t*.48f)*.23f;
                float cubePitch=(float)Math.cos(t*.31f)*.10f;
                float half=dp(43),depth=dp(35),focal=dp(280);
                float[] vx={-1,1,1,-1,-1,1,1,-1};
                float[] vy={-1,-1,1,1,-1,-1,1,1};
                float[] vz={-1,-1,-1,-1,1,1,1,1};
                float[] px=new float[8],py=new float[8],pz=new float[8];
                for(int i=0;i<8;i++){
                    float xx=vx[i]*half, yy=vy[i]*half, zz=vz[i]*depth;
                    float rx=(float)(xx*Math.cos(cubeYaw)+zz*Math.sin(cubeYaw));
                    float rz=(float)(-xx*Math.sin(cubeYaw)+zz*Math.cos(cubeYaw));
                    float ry=(float)(yy*Math.cos(cubePitch)-rz*Math.sin(cubePitch));
                    float rz2=(float)(yy*Math.sin(cubePitch)+rz*Math.cos(cubePitch));
                    float perspective=focal/(focal+rz2+dp(150));
                    px[i]=cx+rx*perspective;
                    py[i]=cy+ry*perspective-dp(4);
                    pz[i]=rz2;
                }
                int[][] faces={{0,1,2,3},{4,5,6,7},{0,1,5,4},{3,2,6,7},{0,3,7,4},{1,2,6,5}};
                int[] faceColors={0x553e2b62,0x774b327c,0x995c3d91,0x66462d70,0x443b285b,0x884f347f};
                for(int fi=0;fi<faces.length;fi++){
                    android.graphics.Path face=new android.graphics.Path();
                    face.moveTo(px[faces[fi][0]],py[faces[fi][0]]);
                    for(int k=1;k<4;k++)face.lineTo(px[faces[fi][k]],py[faces[fi][k]]);
                    face.close();fill(c,faceColors[fi]);c.drawPath(face,paint);
                }
                int[][] edges={{0,1},{1,2},{2,3},{3,0},{4,5},{5,6},{6,7},{7,4},{0,4},{1,5},{2,6},{3,7}};
                for(int e=0;e<edges.length;e++){
                    int i=edges[e][0],j=edges[e][1];
                    float glow=.55f+.45f*(float)Math.sin(t*1.4f+e*.7f);
                    stroke(c,e%3==0?0xffe8d0ff:0xffaa83df,dp(e%3==0?2.3f:1.35f));
                    paint.setAlpha((int)(150+105*glow));c.drawLine(px[i],py[i],px[j],py[j],paint);paint.setAlpha(255);
                }
                // Five distraction tokens begin outside the cube and converge into its
                // vertices. Their violet trails become one connected route as the cube forms.
                String[] glyphs={"▶","◎","✦","⌁","▣"};
                for(int i=0;i<glyphs.length;i++){
                    float angle=(float)(-Math.PI*.88+i*Math.PI*.44+t*.08f);
                    float radius=dp(116+(i%2)*13);
                    float sx=cx+(float)Math.cos(angle)*radius;
                    float sy=cy+(float)Math.sin(angle)*radius*.68f;
                    int target=(i*3+1)%8;
                    float x=sx+(px[target]-sx)*ease;
                    float y=sy+(py[target]-sy)*ease;
                    float tokenSize=dp(12)*(1f-.22f*ease);
                    rect.set(x-tokenSize,y-tokenSize,x+tokenSize,y+tokenSize);
                    fill(c,0xff302144);c.drawRoundRect(rect,dp(6),dp(6),paint);
                    stroke(c,0x997e5bb0,dp(1));c.drawRoundRect(rect,dp(6),dp(6),paint);
                    fill(c,0xfff0dfff);paint.setTextAlign(android.graphics.Paint.Align.CENTER);
                    paint.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);paint.setTextSize(dp(10));
                    c.drawText(glyphs[i],x,y+dp(3.5f),paint);
                    float trailAlpha=(1f-ease)*.65f;
                    stroke(c,(int)(trailAlpha*255)<<24|0x00b991f4,dp(1.2f));
                    c.drawLine(sx,sy,x,y,paint);
                }
                // A route is drawn progressively across the finished geometry.
                android.graphics.Path route=new android.graphics.Path();
                route.moveTo(cx-dp(104),cy+dp(104));
                route.cubicTo(cx-dp(75),cy+dp(48),cx-dp(5),cy+dp(42),cx+dp(20),cy+dp(4));
                route.cubicTo(cx+dp(43),cy-dp(30),cx+dp(70),cy-dp(55),cx+dp(106),cy-dp(102));
                android.graphics.PathMeasure measure=new android.graphics.PathMeasure(route,false);
                android.graphics.Path visible=new android.graphics.Path();
                measure.getSegment(0,measure.getLength()*Math.min(1f,Math.max(0f,(t-1.0f)/1.5f)),visible,true);
                stroke(c,0x557f5ab2,dp(8));c.drawPath(visible,paint);
                stroke(c,0xffe1c5ff,dp(2.2f));c.drawPath(visible,paint);
                for(int i=0;i<5;i++){
                    float reveal=Math.max(0f,Math.min(1f,(t-1.15f-i*.17f)/.8f));
                    int target=(i*3+1)%8;
                    fill(c,0xfff0dfff);paint.setAlpha((int)(255*reveal));
                    c.drawCircle(px[target],py[target],dp(2.7f),paint);paint.setAlpha(255);
                }
                fill(c,0xffe6d6f5);paint.setTextAlign(android.graphics.Paint.Align.CENTER);
                paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",0));
                paint.setTextSize(dp(19));c.drawText("One clear next step",cx,cy-dp(104),paint);
                fill(c,0xffc7afd9);paint.setTextSize(dp(9));
                paint.setTypeface(android.graphics.Typeface.create("sans-serif",android.graphics.Typeface.BOLD));
                c.drawText("START  ·  FOCUS  ·  GOAL",cx,cy+dp(120),paint);
            }
            // Soft moving light sweep across the bottom edge.
            float sweep=(t*dp(34))%(w+dp(100))-dp(50);paint.setShader(new android.graphics.LinearGradient(sweep,0,sweep+dp(70),0,new int[]{0x00b991f4,0x337f5ab2,0x00b991f4},null,android.graphics.Shader.TileMode.CLAMP));c.drawRect(0,h-dp(3),w,h,paint);paint.setShader(null);
            c.restore();postInvalidateDelayed(33);
        }
    }
"""
s = s[:start] + new_block + s[end:]
# Make sure the onboarding starts at its saved step and that the new path is the only onboarding renderer.
required = ["OnboardingVisual", "onboardingPermissionCard", "CadenceStore.setDailyGoalMinutes(this,daily)", "getString(\"goal_path\""]
missing = [x for x in required if x not in s]
if missing:
    raise SystemExit("Onboarding patch verification failed: " + ", ".join(missing))
p.write_text(s)

gradle = Path("app/build.gradle")
g = gradle.read_text()
import re
g, n1 = re.subn(r"versionCode\s+\d+", "versionCode 38", g, count=1)
g, n2 = re.subn(r"versionName\s+(['\"])[^'\"]+\1", "versionName '1.37'", g, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("Could not advance the installable Cadence version")
gradle.write_text(g)
print("Installed isolated adaptive Shreya onboarding flow and advanced install version.")
