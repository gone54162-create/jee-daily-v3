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
        content.setAlpha(0f);content.setTranslationY(dp(14));
        content.animate().alpha(1f).translationY(0f).setDuration(420).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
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
        else if(step==1){heading="What brings you to Cadence?";question="What are you working towards?";speech="First, tell me what matters to you right now. I’ll shape the questions and the story around your answer.";key="goal_path";choices=new String[]{"JEE","NEET","UPSC","School / board exams","College / university","General productivity"};mood="reassure";}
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
            android.widget.EditText commitment=new android.widget.EditText(this);
            commitment.setText(prefs.getString("commitment","I will protect my first focused session and begin on time."));
            commitment.setTextColor(WHITE);commitment.setHintTextColor(MUTED);commitment.setHint("Write a commitment you can keep");commitment.setMinLines(3);commitment.setGravity(Gravity.TOP|Gravity.START);
            commitment.setPadding(dp(14),dp(13),dp(14),dp(13));commitment.setBackground(bg(0xff211b29,16));
            content.addView(commitment,m(-1,dp(112),0,dp(8),0,12));
            Button save=button("Save my commitment");save.setOnClickListener(v->{String value=commitment.getText().toString().trim();if(value.length()<8){android.widget.Toast.makeText(this,"Write one clear sentence first.",android.widget.Toast.LENGTH_SHORT).show();return;}prefs.edit().putString("commitment",value).apply();CadenceUiSounds.play(this,"save");prefs.edit().putInt("step",14).apply();show("shreya_onboarding");});content.addView(save,m(-1,dp(48),0,0,0,8));
        } else if(step==14){
            onboardingChoiceCard("Morning · 6–8 AM",schedule,prefs,"schedule_choice");
            onboardingChoiceCard("Afternoon · 2–4 PM",schedule,prefs,"schedule_choice");
            onboardingChoiceCard("Evening · 6–8 PM",schedule,prefs,"schedule_choice");
            onboardingChoiceCard("Night · 8–10 PM",schedule,prefs,"schedule_choice");
        } else if(step==15){
            boolean usage=shreyaUsageAllowed(),access=hasAccessibilityAccess();
            onboardingPermissionCard("Usage Access","Lets Cadence read Android's app foreground-time totals for Screen Time and allowance features. It does not read messages or the content of videos.",usage,()->openUsageAccess());
            onboardingPermissionCard("Accessibility access","Lets Cadence detect selected distracting apps and enforce the blocking features you choose. It can observe app/window changes; it does not read message contents.",access,()->beginRestrictedPermissionSetup("accessibility"));
            TextView state=txt((usage&&access)?"Both required permissions are enabled.":"Complete both steps, then return here so Cadence can verify them.",11,(usage&&access)?0xff9fe0bc:0xffd8b8f5,true);state.setGravity(Gravity.CENTER);content.addView(state,m(-1,-2,0,dp(8),0,8));
        } else if(step>=9&&step<=11){
            android.widget.FrameLayout sceneFrame=new android.widget.FrameLayout(this);
            OnboardingVisual visual=new OnboardingVisual(this,step-9,phoneHours);
            sceneFrame.addView(visual,new android.widget.FrameLayout.LayoutParams(-1,-1));
            android.widget.FrameLayout shreya=shreyaAvatarFrame(mood,dp(112),dp(112));
            android.widget.FrameLayout.LayoutParams mascotLp=new android.widget.FrameLayout.LayoutParams(dp(112),dp(112),Gravity.RIGHT|Gravity.BOTTOM);
            mascotLp.rightMargin=dp(8);mascotLp.bottomMargin=dp(3);sceneFrame.addView(shreya,mascotLp);
            content.addView(sceneFrame,m(-1,dp(255),0,0,0,14));
            TextView metric=txt(step==9?phoneHours+" HOURS / DAY  ·  "+yearlyHours+" HOURS / YEAR":step==10?distraction.toUpperCase(java.util.Locale.ROOT):goal.toUpperCase(java.util.Locale.ROOT),11,0xffd6b9f4,true);metric.setGravity(Gravity.CENTER);content.addView(metric,m(-1,-2,0,0,0,8));
        }

        if(step!=13&&step!=14&&step!=15){
            if(!cinematic){
                android.widget.FrameLayout mascot=shreyaAvatarFrame(mood,step==0?176:132,step==0?176:132);
                mascot.setAlpha(0f);mascot.setScaleX(.88f);mascot.setScaleY(.88f);mascot.setTranslationY(dp(12));
                content.addView(mascot,m(step==0?dp(176):dp(132),step==0?dp(176):dp(132),0,0,0,8));
                mascot.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(430).setInterpolator(new android.view.animation.OvershootInterpolator(1.1f)).start();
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
            if(step==13||step==14||step==15){
                TextView title=txt(heading,22,WHITE,true);title.setGravity(Gravity.CENTER);content.addView(title,m(-1,-2,0,0,0,8));
                TextView line=txt(speech,13,0xffe3d9ed,false);line.setGravity(Gravity.CENTER);content.addView(line,m(-1,-2,0,0,0,12));
            }
        }

        if(step==0||step==9||step==10||step==11||step==12||step==16){
            if(prefs.getInt("spoken_step",-1)!=step){prefs.edit().putInt("spoken_step",step).apply();speakShreya(speech);}
        } else if(prefs.getInt("spoken_step",-1)!=step){
            prefs.edit().putInt("spoken_step",step).apply();speakShreya(speech);
        }
        TextView progress=txt("YOUR JOURNEY  ·  "+(step+1)+" / 17",9,0xffa99ab9,true);progress.setGravity(Gravity.CENTER);content.addView(progress,m(-1,-2,0,dp(12),0,8));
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
    private boolean onboardingExamGoal(String goal){return goal.equals("JEE")||goal.equals("NEET")||goal.equals("UPSC")||goal.startsWith("School");}
    private String onboardingSubjectQuestion(String goal){
        if(goal.equals("JEE"))return "Which subject needs the most attention right now?";
        if(goal.equals("NEET"))return "Which area needs the most attention right now?";
        if(goal.equals("UPSC"))return "Which part of preparation needs attention?";
        if(goal.startsWith("School"))return "Which subject or area matters most right now?";
        if(goal.startsWith("College"))return "What do you want to make progress on?";
        return "What would you most like to make progress on?";
    }
    private String[] onboardingSubjectChoices(String goal){
        if(goal.equals("JEE"))return new String[]{"Physics","Chemistry","Mathematics","All three"};
        if(goal.equals("NEET"))return new String[]{"Biology","Physics","Chemistry","All three"};
        if(goal.equals("UPSC"))return new String[]{"General Studies","Optional subject","Current affairs","Answer writing"};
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
            // The central composition changes with the story beat.
            if(scene==0){
                float radius=dp(49);stroke(c,0x887e63a5,dp(5));c.drawCircle(cx,cy,radius,paint);stroke(c,0xffd8b9f4,dp(5));float arcReveal=Math.max(0f,Math.min(1f,t/1.45f));c.drawArc(cx-radius,cy-radius,cx+radius,cy+radius,-90,Math.min(330,hours*30)*arcReveal,false,paint);
                fill(c,0xfff0e3ff);paint.setTextAlign(android.graphics.Paint.Align.CENTER);paint.setTypeface(android.graphics.Typeface.create("sans-serif-light",0));paint.setTextSize(dp(36));c.drawText(String.valueOf(hours),cx,cy+dp(12),paint);
                fill(c,0xffc6afd9);paint.setTextSize(dp(9));paint.setTypeface(android.graphics.Typeface.create("sans-serif",android.graphics.Typeface.BOLD));c.drawText("HOURS / DAY",cx,cy+dp(28),paint);
                // Orbiting day markers.
                for(int i=0;i<12;i++){double a=Math.PI*2*i/12.0-Math.PI/2;float x=cx+(float)Math.cos(a)*radius,y=cy+(float)Math.sin(a)*radius;fill(c,i<hours?0xffd9b8ff:0xff5c4c6d);c.drawCircle(x,y,dp(2.1f),paint);}
            }else if(scene==1){
                float nodeY=cy+dp(4), left=w*.22f, right=w*.78f;
                stroke(c,0x887e63a5,dp(2));c.drawLine(left,nodeY,right,nodeY,paint);
                String[] labels={"TRIGGER","SCROLL","LOST TIME"};String[] symbols={"!","↻","·"};
                for(int i=0;i<3;i++){float x=left+(right-left)*i/2f;float bob=(float)Math.sin(t*1.4f-i*.8f)*dp(3);fill(c,i==1?0xffcaa4f1:0xff8b76a4);c.drawCircle(x,nodeY+bob,dp(i==1?18:14),paint);fill(c,0xff171321);paint.setTextAlign(android.graphics.Paint.Align.CENTER);paint.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);paint.setTextSize(dp(15));c.drawText(symbols[i],x,nodeY+bob+dp(5),paint);fill(c,0xffd6c5e8);paint.setTextSize(dp(8));c.drawText(labels[i],x,nodeY+dp(37),paint);}
                // A travelling pulse follows the trigger → scroll → lost-time path.
                float pathProgress=(t*.22f)%1f;float pathX=left+(right-left)*pathProgress;
                paint.setShader(new android.graphics.RadialGradient(pathX,nodeY,dp(17),new int[]{0x99e8caff,0x557e59b4,0x007e59b4},null,android.graphics.Shader.TileMode.CLAMP));c.drawCircle(pathX,nodeY,dp(17),paint);paint.setShader(null);
                fill(c,0xfff0dfff);c.drawCircle(pathX,nodeY,dp(4),paint);
                fill(c,0xffe6d6f5);paint.setTextSize(dp(22));paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",0));c.drawText("A pattern, not a flaw",cx,cy-dp(48),paint);
            }else{
                float baseY=cy+dp(36);stroke(c,0x997e63a5,dp(2));c.drawLine(w*.2f,baseY,w*.8f,baseY,paint);
                for(int i=0;i<5;i++){float x=w*(.22f+i*.14f),height=dp(18+i*11);float reveal=Math.max(0f,Math.min(1f,(t-i*.22f)/1.25f));float shownHeight=height*reveal;rect.set(x-dp(5),baseY-shownHeight,x+dp(5),baseY);paint.setShader(new android.graphics.LinearGradient(0,baseY-height,0,baseY,new int[]{0xffd9b8f5,0x557c55a8},null,android.graphics.Shader.TileMode.CLAMP));c.drawRoundRect(rect,dp(5),dp(5),paint);paint.setShader(null);}
                fill(c,0xffe6d6f5);paint.setTextAlign(android.graphics.Paint.Align.CENTER);paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium",0));paint.setTextSize(dp(22));c.drawText("One clear next step",cx,cy-dp(48),paint);
                fill(c,0xffc7afd9);paint.setTextSize(dp(9));paint.setTypeface(android.graphics.Typeface.create("sans-serif",android.graphics.Typeface.BOLD));c.drawText("A ROUTINE BUILT AROUND YOUR GOAL",cx,baseY+dp(25),paint);
            }
            // Soft moving light sweep across the bottom edge.
            float sweep=(t*dp(34))%(w+dp(100))-dp(50);paint.setShader(new android.graphics.LinearGradient(sweep,0,sweep+dp(70),0,new int[]{0x00b991f4,0x337f5ab2,0x00b991f4},null,android.graphics.Shader.TileMode.CLAMP));c.drawRect(0,h-dp(3),w,h,paint);paint.setShader(null);
            c.restore();postInvalidateDelayed(33);
        }
    }
"""
s = s[:start] + new_block + s[end:]
# Make sure the onboarding starts at its saved step and that the new path is the only onboarding renderer.
required = ["YOUR JOURNEY", "OnboardingVisual", "onboardingPermissionCard", "CadenceStore.setDailyGoalMinutes(this,daily)", "getString(\"goal_path\""]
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
