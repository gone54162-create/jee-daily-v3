from pathlib import Path
p=Path('app/src/main/java/com/jeedaily/v3/CadenceActivity.java')
s=p.read_text()
a='''        frame.addView(center,new android.widget.FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
        setContentView(frame);'''
b='''        frame.addView(center,new android.widget.FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
        ImageView splashCompanion=new ImageView(this);splashCompanion.setImageResource(R.drawable.shreya_companion);splashCompanion.setScaleType(ImageView.ScaleType.FIT_CENTER);splashCompanion.setAlpha(0f);splashCompanion.setScaleX(.72f);splashCompanion.setScaleY(.72f);splashCompanion.setContentDescription("Cadence companion");
        android.widget.FrameLayout.LayoutParams companionLp=new android.widget.FrameLayout.LayoutParams(dp(104),dp(112),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);companionLp.bottomMargin=dp(54);frame.addView(splashCompanion,companionLp);
        splashCompanion.postDelayed(()->{if(!isFinishing()){splashCompanion.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(-dp(5)).setDuration(520).setInterpolator(new android.view.animation.OvershootInterpolator(1.2f)).withEndAction(()->splashCompanion.animate().translationY(0f).setDuration(380).start()).start();CadenceUiSounds.play(CadenceActivity.this,"select");}},760L);
        setContentView(frame);'''
if a not in s: raise SystemExit('splash companion anchor missing')
s=s.replace(a,b,1)
s=s.replace('int step=Math.max(0,Math.min(5,prefs.getInt("step",0)));','int step=Math.max(0,Math.min(8,prefs.getInt("step",0)));',1)
s=s.replace('TextView heading=txt(step==0?"Welcome to Cadence 💜":step==5?"Your phone-use snapshot":"Let\'s get to know you",22,WHITE,true);','TextView heading=txt(step==0?"Welcome to Cadence 💜":step==8?"Your personal focus diagnosis":"Let\'s understand your habits",22,WHITE,true);',1)
old='''        String[] lines={"Welcome to Cadence! I'll help you understand your phone habits and make more room for what matters.","Roughly how much time do you spend on your phone each day?","What tends to pull your attention away most?","When do distractions usually catch you?","I can read Android app-usage totals with your permission. This does not let Cadence read your messages or what you watch.","Here's the usage snapshot Android makes available. It's information, not a judgement."};'''
new='''        String[] lines={"I'm going to ask a few specific questions, then connect your answers into a practical focus plan. No judgement and no fake productivity maths.","Roughly how much time do you spend on your phone each day?","Which distraction most often steals time from what you intended to do?","When does it usually happen?","How much focused study or meaningful work do you realistically want on a normal day?","What usually happens when you try to put your phone away?","After getting distracted, how long does it usually take you to return to your task?","Optional: allow Android Usage Access so Cadence can compare your answers with app foreground-time totals. It cannot read messages or the content you watch.","Here's your behavioural readout and a Cadence plan based on what you told me. Treat estimates as estimates, not a diagnosis."};'''
if old not in s: raise SystemExit('onboarding lines anchor missing')
s=s.replace(old,new,1)
s=s.replace('''        if(step==4){
            boolean allowed=shreyaUsageAllowed();''','''        if(step==4)shreyaOptions(box,prefs,"study_goal",new String[]{"Under 1 hour","1–2 hours","2–4 hours","4–6 hours","6+ hours","Still figuring it out"});
        if(step==5)shreyaOptions(box,prefs,"phone_pattern",new String[]{"I keep scrolling longer than planned","I switch to another distracting app","Notifications pull me back in","I unlock my phone without thinking","I avoid a difficult or boring task","It depends on the day"});
        if(step==6)shreyaOptions(box,prefs,"return_time",new String[]{"Under 5 minutes","5–15 minutes","15–30 minutes","30–60 minutes","More than an hour","I often don't return to it"});
        if(step==7){
            boolean allowed=shreyaUsageAllowed();''',1)
s=s.replace('''        if(step==5){
            TextView report=txt(shreyaReport(),13,0xffe9e0f1,true);''','''        if(step==8){
            TextView report=txt(shreyaReport(),13,0xffe9e0f1,true);''',1)
s=s.replace('''        TextView progress=txt("STEP "+(step+1)+" OF 6",9,0xffa99ab9,true);''','''        TextView progress=txt("STEP "+(step+1)+" OF 9",9,0xffa99ab9,true);''',1)
s=s.replace('''        Button next=button(step==0?"Let's begin":step==5?"Enter Cadence":"Continue");next.setOnClickListener(v->{if(step==5){prefs.edit().putBoolean("completed",true).putInt("step",6).apply();show("focus");}else{prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");}});''','''        Button next=button(step==0?"Let's begin":step==8?"Build my focus plan":"Continue");next.setOnClickListener(v->{CadenceUiSounds.play(this,step==8?"complete":"select");if(step==8){prefs.edit().putBoolean("completed",true).putInt("step",9).apply();show("focus");}else{prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");}});''',1)
s=s.replace('''for(String value:choices){Button b=button((value.equals(selected)?"✓  ":"○  ")+value);b.setTextSize(13);b.setTextColor(value.equals(selected)?0xfff0dfff:WHITE);b.setBackground(bg(value.equals(selected)?0xff573773:0xff292431,13));b.setOnClickListener(v->{prefs.edit().putString(key,value).apply();show("shreya_onboarding");});''','''for(String value:choices){Button b=button((value.equals(selected)?"✓  ":"○  ")+value);b.setTextSize(13);b.setTextColor(value.equals(selected)?0xfff0dfff:WHITE);b.setBackground(bg(value.equals(selected)?0xff573773:0xff292431,13));b.setOnClickListener(v->{prefs.edit().putString(key,value).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");});''',1)
start=s.index('    private String shreyaReport(){')
end=s.index('    private final class ShreyaMascotView',start)
report=r'''    private String shreyaReport(){
        android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        String phone=p.getString("phone_time","Not answered"),distraction=p.getString("distraction","Not answered"),when=p.getString("distraction_time","Not answered"),goal=p.getString("study_goal","Not answered"),pattern=p.getString("phone_pattern","Not answered"),recovery=p.getString("return_time","Not answered");
        StringBuilder out=new StringBuilder("WHAT YOUR ANSWERS SUGGEST\n\n");
        out.append("Phone time: ").append(phone).append("\nMain pull: ").append(distraction).append("\nUsual window: ").append(when).append("\nFocus goal: ").append(goal).append("\nPattern: ").append(pattern).append("\nReturn time: ").append(recovery).append("\n\n");
        out.append("THE BOTTLENECK\n");
        if(pattern.startsWith("I keep scrolling"))out.append("Your main issue sounds like stopping at the intended point, not simply opening the app. A clear daily allowance and an end-of-session boundary may help.");
        else if(pattern.startsWith("I switch"))out.append("Blocking one app alone may just move the distraction elsewhere. A category-level distraction plan and a protected focus session are more relevant.");
        else if(pattern.startsWith("Notifications"))out.append("Interruptions appear to be the trigger. Reduce notification exposure during planned work and use a protected session for the highest-value block.");
        else if(pattern.startsWith("I unlock"))out.append("This sounds like an automatic checking loop. Add friction to selected apps and make the next intended task visible before you unlock.");
        else if(pattern.startsWith("I avoid"))out.append("The phone may be acting as an escape from difficult work. Break the task into a small first action, then start a short focus session.");
        else out.append("Your trigger varies, so start by tracking which app and time window repeatedly interrupts your plans.");
        out.append("\n\nTHE RECOVERY COST\n");
        if(recovery.startsWith("30")||recovery.startsWith("More")||recovery.startsWith("I often"))out.append("Your return-to-task delay looks like the biggest cost. Protecting the first 25 minutes after you begin may matter more than chasing longer sessions.");
        else if(recovery.startsWith("15"))out.append("You usually recover, but the restart still costs time. A short, repeatable restart routine can reduce that gap.");
        else out.append("You report returning relatively quickly. Preserve that strength; focus on reducing how often interruptions happen.");
        out.append("\n\nHOW CADENCE CAN HELP\n• Set a realistic daily focus target; start below your ideal if consistency is not established.\n• Put only the apps you choose into distracting categories and set deliberate allowances.\n• Use Focus sessions to create a protected work window.\n• Review Screen Time and Focus history weekly to compare intention with observed usage.");
        out.append("\n\nYOUR FIRST EXPERIMENT\nFor the next 7 days, schedule one protected session during ").append(when.equals("Not answered")?"your most reliable quiet period":when.toLowerCase(java.util.Locale.ROOT)).append(". Choose one task before starting, and record whether you returned within 5 minutes after any interruption.");
        if(shreyaUsageAllowed()){
            try{UsageStatsManager m=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);long end=System.currentTimeMillis(),begin=end-7L*86400000L;java.util.List<UsageStats> rows=m.queryUsageStats(UsageStatsManager.INTERVAL_DAILY,begin,end);long total=0;if(rows!=null)for(UsageStats u:rows)if(!getPackageName().equals(u.getPackageName()))total+=Math.max(0,u.getTotalTimeInForeground());if(total>0)out.append("\n\nDEVICE CHECK · Android reports about ").append(formatDuration(total/7L)).append(" of app foreground time per day on average across the last 7 days. This is a device estimate, not a measure of productive or wasted time.");else out.append("\n\nDEVICE CHECK · Usage Access is on, but Android has not supplied enough history for a useful comparison yet.");}catch(Exception e){out.append("\n\nDEVICE CHECK · Usage history could not be read. Your interpretation above uses your answers only.");}
        }else out.append("\n\nDATA LIMIT · No Usage Access data was read. This interpretation uses your answers only; it is not measured app-usage analysis.");
        out.append("\n\nThis is a practical habit interpretation, not a clinical or psychological diagnosis. Your answers are editable later.");
        return out.toString();
    }
'''
s=s[:start]+report+s[end:]
s=s.replace('''        mascot.setScaleX(.72f);mascot.setScaleY(.72f);mascot.setAlpha(0f);mascot.setTranslationY(dp(34));mascot.setRotation(-7f);''','''        View mascotHalo=new View(this);android.graphics.drawable.GradientDrawable haloShape=new android.graphics.drawable.GradientDrawable();haloShape.setShape(android.graphics.drawable.GradientDrawable.OVAL);haloShape.setColor(0x334d2675);mascotHalo.setBackground(haloShape);android.widget.FrameLayout.LayoutParams haloLp=new android.widget.FrameLayout.LayoutParams(dp(178),dp(178),Gravity.CENTER);mascot.addView(mascotHalo,0,haloLp);mascotHalo.setScaleX(.82f);mascotHalo.setScaleY(.82f);mascotHalo.animate().scaleX(1.12f).scaleY(1.12f).alpha(.35f).setDuration(1700).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator()).start();
        mascot.setScaleX(.72f);mascot.setScaleY(.72f);mascot.setAlpha(0f);mascot.setTranslationY(dp(34));mascot.setRotation(-7f);''',1)
for token in ['study_goal','phone_pattern','return_time','WHAT YOUR ANSWERS SUGGEST','DEVICE CHECK','Build my focus plan','splashCompanion']:
    if token not in s: raise SystemExit('Expected Shreya feature missing: '+token)
p.write_text(s)
print('Shreya intelligence onboarding upgrade applied.')
