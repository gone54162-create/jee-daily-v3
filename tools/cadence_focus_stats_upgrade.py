from pathlib import Path
PKG=Path('app/src/main/java/com/jeedaily/v3')
activity=PKG/'CadenceActivity.java'
s=activity.read_text(encoding='utf-8')

# Rename the page and remove the duplicate summary card.
s=s.replace('addNav("JEE Daily","jee_daily")','addNav("Checklist","jee_daily")',1)
s=s.replace('String caption="focus".equals(dest)?"FOCUS":("jee_daily".equals(dest)?"JEE DAILY":','String caption="focus".equals(dest)?"FOCUS":("jee_daily".equals(dest)?"CHECKLIST":',1)
s=s.replace('header("JEE Daily","Track the work that moves your preparation forward.");','header("Checklist","Track lectures, questions and daily preparation tasks.");',1)
start=s.find('        LinearLayout stats=card();',s.find('private void renderJeeDaily()'))
end=s.find('        LinearLayout progress=card();',start)
if start<0 or end<0: raise RuntimeError('Could not locate redundant Checklist stats card')
s=s[:start]+s[end:]

# Replace the old Focus-only ring with Day / Week / Month analytics.
start=s.find('        long done=CadenceStore.currentFocusMs(this),goal=6L*60L*60L*1000L;',s.find('private void renderFocus()'))
end=s.find('        LinearLayout screen=card();',start)
if start<0 or end<0: raise RuntimeError('Could not locate old Focus gauge block')
s=s[:start]+'        renderFocusStats();\n\n'+s[end:]

focus_stats=r'''    private void renderFocusStats() {
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        String period=prefs.getString("focus_stats_period","day");
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xff211b2b,18));
        String[] keys={"day","week","month"},labels={"Daily","Weekly","Monthly"};
        for(int i=0;i<3;i++){
            final String key=keys[i];TextView tab=txt(labels[i],12,period.equals(key)?WHITE:MUTED,true);tab.setGravity(Gravity.CENTER);
            tab.setBackground(bg(period.equals(key)?0xff654786:0x00211b2b,14));
            tabs.addView(tab,new LinearLayout.LayoutParams(0,dp(40),1));
            tab.setOnClickListener(v->{prefs.edit().putString("focus_stats_period",key).apply();CadenceUiSounds.play(this,"select");show("focus");});
        }
        content.addView(tabs,m(-1,-2,0,0,0,12));

        Calendar now=Calendar.getInstance();Calendar start=(Calendar)now.clone();
        start.set(Calendar.HOUR_OF_DAY,0);start.set(Calendar.MINUTE,0);start.set(Calendar.SECOND,0);start.set(Calendar.MILLISECOND,0);
        long total=0L,goalMinutes=CadenceStore.dailyGoalMinutes(this);String centreLabel="FOCUS TODAY";
        Calendar selected=(Calendar)now.clone();
        if("week".equals(period)){
            start.add(Calendar.DAY_OF_YEAR,-((start.get(Calendar.DAY_OF_WEEK)+5)%7));
            total=CadenceStore.focusTotalBetween(this,start.getTimeInMillis(),now.getTimeInMillis()+86400000L);
            goalMinutes=CadenceStore.weeklyGoalMinutes(this);centreLabel="FOCUS THIS WEEK";
        }else if("month".equals(period)){
            start.set(Calendar.DAY_OF_MONTH,1);
            total=CadenceStore.focusTotalBetween(this,start.getTimeInMillis(),now.getTimeInMillis()+86400000L);
            goalMinutes=CadenceStore.monthlyGoalMinutes(this);centreLabel="FOCUS THIS MONTH";
        }else total=CadenceStore.currentFocusMs(this);
        long goal=goalMinutes*60000L;float progress=goal<=0?0f:Math.max(0f,Math.min(1f,total/(float)goal));

        if("week".equals(period)){
            content.addView(section("MONDAY  –  SUNDAY"),m(-1,-2,0,0,0,7));
            LinearLayout days=new LinearLayout(this);days.setOrientation(LinearLayout.HORIZONTAL);days.setGravity(Gravity.CENTER_VERTICAL);
            String[] names={"M","T","W","T","F","S","S"};
            Calendar monday=(Calendar)start.clone();
            for(int i=0;i<7;i++){
                Calendar day=(Calendar)monday.clone();day.add(Calendar.DAY_OF_YEAR,i);String key=CadenceStore.focusDayKey(day.getTimeInMillis());
                boolean chosen=key.equals(prefs.getString("focus_selected_day",CadenceStore.focusDayKey(now.getTimeInMillis())));
                LinearLayout cell=new LinearLayout(this);cell.setOrientation(LinearLayout.VERTICAL);cell.setGravity(Gravity.CENTER);cell.setPadding(0,dp(7),0,dp(7));
                cell.setBackground(bg(chosen?0xff59436e:0xff24212b,12));
                cell.addView(txt(names[i],10,chosen?WHITE:MUTED,true));
                cell.addView(txt(String.valueOf(day.get(Calendar.DAY_OF_MONTH)),12,chosen?WHITE:0xffd5cbdc,true),m(-1,-2,0,3,0,0));
                days.addView(cell,new LinearLayout.LayoutParams(0,dp(54),1));
                if(i<6){View gap=new View(this);days.addView(gap,new LinearLayout.LayoutParams(dp(4),1));}
                cell.setOnClickListener(v->{prefs.edit().putString("focus_selected_day",key).apply();show("focus");});
            }
            content.addView(days,m(-1,-2,0,0,0,8));
            selected=(Calendar)monday.clone();String selectedKey=prefs.getString("focus_selected_day",CadenceStore.focusDayKey(now.getTimeInMillis()));
            for(int i=0;i<7;i++){Calendar d=(Calendar)monday.clone();d.add(Calendar.DAY_OF_YEAR,i);if(CadenceStore.focusDayKey(d.getTimeInMillis()).equals(selectedKey)){selected=d;break;}}
        }

        android.widget.FrameLayout gauge=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);ring.setProgress(progress);
        gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(210),dp(210),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.addView(txt(centreLabel,9,MUTED,true));
        TextView value=txt(formatDuration(total),23,WHITE,true);value.setGravity(Gravity.CENTER);value.setSingleLine(true);value.setIncludeFontPadding(false);value.setMaxWidth(dp(170));
        value.setAutoSizeTextTypeUniformWithConfiguration(15,23,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(value,m(-1,-2,0,5,0,3));
        centre.addView(txt(Math.round(progress*100)+"% OF "+formatDuration(goal),9,0xffd7c3ed,true));
        gauge.addView(centre,new android.widget.FrameLayout.LayoutParams(dp(178),dp(100),Gravity.CENTER));
        content.addView(gauge,m(-1,dp(218),0,0,0,4));

        if("week".equals(period)||"month".equals(period)){
            int daysElapsed="week".equals(period)?Math.max(1,((now.get(Calendar.DAY_OF_WEEK)+5)%7)+1):Math.max(1,now.get(Calendar.DAY_OF_MONTH));
            TextView avg=txt("DAILY AVERAGE  ·  "+formatDuration(total/daysElapsed),11,0xffc7a6ef,true);avg.setGravity(Gravity.CENTER);
            content.addView(avg,m(-1,-2,0,0,0,10));
            if("week".equals(period)){
                TextView targetEdit=txt("EDIT WEEKLY STUDY TARGET  ✎",9,0xffc7a6ef,true);targetEdit.setGravity(Gravity.CENTER);
                targetEdit.setOnClickListener(v->editFocusGoal(true));content.addView(targetEdit,m(-1,-2,0,0,0,13));
            }
        }else{
            TextView targetEdit=txt("EDIT DAILY STUDY GOAL  ✎",10,0xffc7a6ef,true);targetEdit.setGravity(Gravity.CENTER);
            targetEdit.setOnClickListener(v->editFocusGoal(false));content.addView(targetEdit,m(-1,-2,0,0,0,13));
        }

        String sessionHeading="week".equals(period)?new java.text.SimpleDateFormat("EEEE, d MMM",java.util.Locale.getDefault()).format(selected.getTime()).toUpperCase(java.util.Locale.ROOT):("month".equals(period)?"THIS MONTH":"TODAY");
        content.addView(section("STUDY SESSIONS  ·  "+sessionHeading),m(-1,-2,0,0,0,8));
        org.json.JSONArray sessions=CadenceStore.focusSessions(this);int shown=0;
        for(int i=sessions.length()-1;i>=0;i--){
            org.json.JSONObject item=sessions.optJSONObject(i);if(item==null)continue;
            long began=item.optLong("start",0),ended=item.optLong("end",0),duration=item.optLong("duration",0);
            Calendar day=Calendar.getInstance();day.setTimeInMillis(began);
            boolean include="day".equals(period)?CadenceStore.focusDayKey(began).equals(CadenceStore.focusDayKey(now.getTimeInMillis())):
                ("week".equals(period)?CadenceStore.focusDayKey(began).equals(CadenceStore.focusDayKey(selected.getTimeInMillis())):day.get(Calendar.YEAR)==now.get(Calendar.YEAR)&&day.get(Calendar.MONTH)==now.get(Calendar.MONTH));
            if(!include)continue;
            LinearLayout row=card();row.setPadding(dp(13),dp(11),dp(13),dp(11));row.setOrientation(LinearLayout.HORIZONTAL);row.setGravity(Gravity.CENTER_VERTICAL);
            TextView index=txt(String.format(java.util.Locale.ROOT,"%02d",shown+1),10,0xffd8c3ec,true);index.setGravity(Gravity.CENTER);index.setBackground(bg(0xff393044,10));row.addView(index,m(dp(34),dp(34),0,0,10,0));
            LinearLayout detail=new LinearLayout(this);detail.setOrientation(LinearLayout.VERTICAL);
            String time=new java.text.SimpleDateFormat("h:mm a",java.util.Locale.getDefault()).format(new java.util.Date(began))+"  –  "+new java.text.SimpleDateFormat("h:mm a",java.util.Locale.getDefault()).format(new java.util.Date(ended));
            detail.addView(txt(time,13,WHITE,true));
            detail.addView(txt(new java.text.SimpleDateFormat("EEE, d MMM",java.util.Locale.getDefault()).format(new java.util.Date(began)),9,MUTED,false),m(-1,-2,0,3,0,0));
            row.addView(detail,new LinearLayout.LayoutParams(0,-2,1));row.addView(txt(formatDuration(duration),13,0xffc7a6ef,true));
            content.addView(row,m(-1,-2,0,0,0,7));shown++;if(shown>=25)break;
        }
        if(shown==0)content.addView(note("No completed focus sessions recorded for this period yet. Completed sessions will appear here with their start time, end time and duration."),m(-1,-2,0,0,0,8));
    }

    private void editFocusGoal(boolean weekly) {
        int current=weekly?CadenceStore.weeklyGoalMinutes(this):CadenceStore.dailyGoalMinutes(this);
        EditText input=edit(weekly?"Weekly target in hours":"Daily target in hours");input.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        input.setText(String.valueOf(Math.max(1,Math.round(current/60f))));
        new android.app.AlertDialog.Builder(this).setTitle(weekly?"Weekly study target":"Daily study goal").setView(input)
            .setNegativeButton("Cancel",null).setPositiveButton("Save",(d,w)->{try{int hours=Integer.parseInt(input.getText().toString().trim());if(weekly)CadenceStore.setWeeklyGoalMinutes(this,hours*60);else CadenceStore.setDailyGoalMinutes(this,hours*60);show("focus");}catch(Exception ignored){input.setError("Enter whole hours");}}).show();
    }

'''
anchor='    private void wireUiFeedback(View view) {'
if anchor not in s: raise RuntimeError('Focus stats insertion anchor missing')
s=s.replace(anchor,focus_stats+anchor,1)

# HorizontalScrollView provides native horizontal gesture handling; snap each
# recommendation to a full-width page on release.
start=s.find('        final Runnable[] updatePager={()->{}};',s.find('private void renderSchedule()'))
end=s.find('        LinearLayout create=new LinearLayout(this);',start)
if start<0 or end<0: raise RuntimeError('Could not locate schedule carousel block')
carousel=r'''        final int pageWidth=getResources().getDisplayMetrics().widthPixels-dp(40);
        android.widget.HorizontalScrollView carousel=new android.widget.HorizontalScrollView(this);
        carousel.setHorizontalScrollBarEnabled(false);carousel.setFillViewport(true);carousel.setSmoothScrollingEnabled(true);
        carousel.setClipToPadding(false);carousel.setOverScrollMode(View.OVER_SCROLL_NEVER);
        LinearLayout pages=new LinearLayout(this);pages.setOrientation(LinearLayout.HORIZONTAL);
        carousel.addView(pages,new android.widget.HorizontalScrollView.LayoutParams(-2,-2));
        final TextView pager=txt("01  /  03     ●  ○  ○",10,0xffe1cdf5,true);
        final String[] dots={"●  ○  ○","○  ●  ○","○  ○  ●"};final int[] currentPage={0};
        Runnable updatePager=()->pager.setText(String.format(java.util.Locale.ROOT,"%02d  /  03     %s     ‹  SWIPE  ›",currentPage[0]+1,dots[currentPage[0]]));
        for(int i=0;i<templates.length;i++){
            final int index=i;
            LinearLayout recommendation=new LinearLayout(this);recommendation.setOrientation(LinearLayout.VERTICAL);
            recommendation.setPadding(dp(18),dp(17),dp(18),dp(16));
            android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xff30253d,0xff1b1924});
            surface.setCornerRadius(dp(21));surface.setStroke(dp(1),0xff8d69ad);
            recommendation.setBackground(surface);recommendation.setElevation(dp(9));
            LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
            top.addView(txt(templates[i][0],15,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
            top.addView(txt("SESSION  "+templates[i][4],8,0xffc7a6ef,true));recommendation.addView(top);
            TextView time=txt(templates[i][1]+"  —  "+templates[i][2],24,0xffe4d3fa,true);time.setShadowLayer(dp(8),0,0,0xff8c48ff);
            recommendation.addView(time,m(-1,-2,0,dp(14),0,dp(5)));
            recommendation.addView(txt(templates[i][5],10,0xffc7b7d1,false),m(-1,-2,0,0,0,dp(12)));
            recommendation.addView(txt("MON  ·  FRI     /     2 HOURS",8,0xff9c8da9,true),m(-1,-2,0,0,0,dp(12)));
            Button use=button("Use this recommendation  ↗");
            use.setOnClickListener(v->openScheduleTemplate(templates[index][0],templates[index][1],templates[index][2],templates[index][3]));
            recommendation.addView(use,new LinearLayout.LayoutParams(-1,dp(46)));
            LinearLayout.LayoutParams pageLp=new LinearLayout.LayoutParams(pageWidth,-2);pageLp.setMargins(0,0,dp(10),0);
            pages.addView(recommendation,pageLp);
        }
        carousel.setOnTouchListener((view,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){view.setTag(Float.valueOf(event.getX()));return false;}
            if(event.getAction()==android.view.MotionEvent.ACTION_UP){
                Object down=view.getTag();float dx=down instanceof Float?event.getX()-(Float)down:0f;
                view.post(()->{
                    int page=(int)Math.round(carousel.getScrollX()/(float)(pageWidth+dp(10)));
                    if(Math.abs(dx)>dp(22))page=Math.max(0,Math.min(templates.length-1,page+(dx<0?1:-1)));
                    else page=Math.max(0,Math.min(templates.length-1,page));
                    currentPage[0]=page;carousel.smoothScrollTo(page*(pageWidth+dp(10)),0);updatePager.run();
                });
            }
            return false;
        });
        carousel.setOnScrollChangeListener((View v,int x,int y,int oldX,int oldY)->{currentPage[0]=Math.max(0,Math.min(templates.length-1,Math.round(x/(float)(pageWidth+dp(10)))));updatePager.run();});
        content.addView(carousel,m(-1,-2,0,0,0,5));
        pager.setGravity(Gravity.CENTER);content.addView(pager,m(-1,dp(28),0,0,0,12));

'''
s=s[:start]+carousel+s[end:]

# Add a visible red glow to the Focus-page distracting label.
s=s.replace('txt("● Distracting  "+compactUsage(distractingMs),9,0xffef7b82,true)','txt("● Distracting  "+compactUsage(distractingMs),9,0xffff526f,true)',1)

# Replace either legacy root-drawable or intermediate background-view layer.
s=s.replace('''        CadenceGlassBackground glassBackground=new CadenceGlassBackground();
        shell.setBackgroundColor(Color.TRANSPARENT);''','''        shell.setBackgroundColor(Color.TRANSPARENT);''',1)
old_layer="""android.widget.FrameLayout root=new android.widget.FrameLayout(this);
        root.setBackgroundColor(Color.TRANSPARENT);
        View ambienceLayer=new View(this);ambienceLayer.setBackground(glassBackground);
        root.addView(ambienceLayer,new android.widget.FrameLayout.LayoutParams(-1,-1));
        root.addView(shell,new android.widget.FrameLayout.LayoutParams(-1,-1));
        setContentView(root);glassBackground.setVisible(true,true);ambienceLayer.invalidate();"""
new_layer="""android.widget.FrameLayout root=new android.widget.FrameLayout(this);
        root.setBackgroundColor(0xff050509);root.setWillNotDraw(false);
        CadenceAmbienceView ambience=new CadenceAmbienceView(this);
        root.addView(ambience,new android.widget.FrameLayout.LayoutParams(-1,-1));
        root.addView(shell,new android.widget.FrameLayout.LayoutParams(-1,-1));
        setContentView(root);ambience.setVisibility(View.VISIBLE);ambience.invalidate();"""
direct_layer="""android.widget.FrameLayout root=new android.widget.FrameLayout(this);
        root.setBackground(glassBackground);root.setWillNotDraw(false);
        root.addView(shell,new android.widget.FrameLayout.LayoutParams(-1,-1));
        setContentView(root);glassBackground.setVisible(true,true);"""
if new_layer not in s:
    if old_layer in s:s=s.replace(old_layer,new_layer,1)
    elif direct_layer in s:s=s.replace(direct_layer,new_layer,1)
    else:raise RuntimeError("Could not find either known root ambience implementation")
activity.write_text(s,encoding='utf-8')

# Store focus sessions by their real start/end timestamps and by start day.
store=PKG/'CadenceStore.java'
t=store.read_text(encoding='utf-8')
t=t.replace('''    private static String dayKey() { java.util.Calendar x=java.util.Calendar.getInstance(); return x.get(java.util.Calendar.YEAR)+"_"+x.get(java.util.Calendar.DAY_OF_YEAR); }
    static long todayFocusMs(Context c) { return p(c).getLong("focus_total_"+dayKey(),0L); }''','''    private static String dayKey() { return focusDayKey(System.currentTimeMillis()); }
    static String focusDayKey(long timestamp) { java.util.Calendar x=java.util.Calendar.getInstance();x.setTimeInMillis(timestamp);return x.get(java.util.Calendar.YEAR)+"_"+x.get(java.util.Calendar.DAY_OF_YEAR); }
    static long todayFocusMs(Context c) { return p(c).getLong("focus_total_"+dayKey(),0L); }
    static int dailyGoalMinutes(Context c) { return Math.max(60,p(c).getInt("focus_daily_goal_minutes",360)); }
    static void setDailyGoalMinutes(Context c,int minutes) { p(c).edit().putInt("focus_daily_goal_minutes",Math.max(60,Math.min(1440,minutes))).apply(); }
    static int weeklyGoalMinutes(Context c) { return Math.max(60,p(c).getInt("focus_weekly_goal_minutes",dailyGoalMinutes(c)*7)); }
    static void setWeeklyGoalMinutes(Context c,int minutes) { p(c).edit().putInt("focus_weekly_goal_minutes",Math.max(60,Math.min(10080,minutes))).apply(); }
    static int monthlyGoalMinutes(Context c) { return Math.max(60,p(c).getInt("focus_monthly_goal_minutes",dailyGoalMinutes(c)*30)); }
    static org.json.JSONArray focusSessions(Context c) { try{return new org.json.JSONArray(p(c).getString("focus_sessions_json","[]"));}catch(Exception e){return new org.json.JSONArray();} }
    static long focusTotalBetween(Context c,long from,long to) { long total=0;java.util.Calendar d=java.util.Calendar.getInstance();d.setTimeInMillis(from);d.set(java.util.Calendar.HOUR_OF_DAY,0);d.set(java.util.Calendar.MINUTE,0);d.set(java.util.Calendar.SECOND,0);d.set(java.util.Calendar.MILLISECOND,0);while(d.getTimeInMillis()<to){total+=p(c).getLong("focus_total_"+focusDayKey(d.getTimeInMillis()),0L);d.add(java.util.Calendar.DAY_OF_YEAR,1);}return total; }''',1)
t=t.replace('''            String key="focus_total_"+dayKey(); q.edit().putLong(key,q.getLong(key,0L)+Math.max(0,System.currentTimeMillis()-start)).apply();''','''            long end=System.currentTimeMillis(),elapsed=Math.max(0,end-start);String day=focusDayKey(start);String key="focus_total_"+day;
            org.json.JSONArray sessions=focusSessions(c);org.json.JSONObject item=new org.json.JSONObject();
            try{item.put("start",start);item.put("end",end);item.put("duration",elapsed);sessions.put(item);}catch(Exception ignored){}
            q.edit().putLong(key,q.getLong(key,0L)+elapsed).putString("focus_sessions_json",sessions.toString()).apply();''',1)
t=t.replace('''    static void pauseFocus(Context c) {
        if(!sessionRunning(c) || sessionPaused(c)) return;
        long remaining="stopwatch".equals(sessionMode(c)) ? Math.max(0L,System.currentTimeMillis()-sessionStarted(c)) : Math.max(0L,focusEnd(c)-System.currentTimeMillis());
        p(c).edit().putBoolean("session_paused",true).putLong("paused_remaining",remaining).putLong("focus_end",0L).apply(); CadenceDevicePolicy.release(c);
    }''','''    static void pauseFocus(Context c) {
        if(!sessionRunning(c) || sessionPaused(c)) return;
        long remaining="stopwatch".equals(sessionMode(c)) ? Math.max(0L,System.currentTimeMillis()-sessionStarted(c)) : Math.max(0L,focusEnd(c)-System.currentTimeMillis());
        recordFocus(c);
        p(c).edit().putBoolean("session_paused",true).putLong("paused_remaining",remaining).putLong("focus_end",0L).apply(); CadenceDevicePolicy.release(c);
    }''',1)
t=t.replace('''    static void resumeFocus(Context c) {
        if(!sessionPaused(c)) return;
        long now=System.currentTimeMillis(), remaining=pausedRemaining(c);
        if("stopwatch".equals(sessionMode(c))) p(c).edit().putLong("session_started",now-remaining).putLong("focus_end",Long.MAX_VALUE).putBoolean("session_paused",false).remove("paused_remaining").apply();
        else p(c).edit().putLong("focus_end",now+remaining).putBoolean("session_paused",false).remove("paused_remaining").apply(); CadenceDevicePolicy.applyFocusRestrictions(c);
    }''','''    static void resumeFocus(Context c) {
        if(!sessionPaused(c)) return;
        long now=System.currentTimeMillis(), remaining=pausedRemaining(c);
        if("stopwatch".equals(sessionMode(c))) p(c).edit().putLong("session_started",now).putLong("focus_end",Long.MAX_VALUE).putBoolean("session_paused",false).remove("paused_remaining").apply();
        else p(c).edit().putLong("session_started",now).putLong("focus_end",now+remaining).putBoolean("session_paused",false).remove("paused_remaining").apply(); CadenceDevicePolicy.applyFocusRestrictions(c);
    }''',1)
t=t.replace('if(sessionRunning(c) && !"break".equals(sessionPhase(c)) && sessionStarted(c)>0L)', 'if(sessionRunning(c) && !sessionPaused(c) && !"break".equals(sessionPhase(c)) && sessionStarted(c)>0L)',1)
store.write_text(t,encoding='utf-8')

(PKG/'CadenceAmbienceView.java').write_text(r'''package com.jeedaily.v3;
import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.view.View;
import android.view.animation.LinearInterpolator;

final class CadenceAmbienceView extends View {
    private final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
    private final ValueAnimator animator;
    private float phase=0.22f;
    CadenceAmbienceView(Context context){super(context);setLayerType(View.LAYER_TYPE_HARDWARE,null);
        animator=ValueAnimator.ofFloat(0f,1f);animator.setDuration(22000L);animator.setRepeatCount(ValueAnimator.INFINITE);animator.setRepeatMode(ValueAnimator.REVERSE);animator.setInterpolator(new LinearInterpolator());
        animator.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidate();});}
    @Override protected void onAttachedToWindow(){super.onAttachedToWindow();if(!animator.isStarted())animator.start();}
    @Override protected void onDetachedFromWindow(){animator.cancel();super.onDetachedFromWindow();}
    private void glow(Canvas c,float x,float y,float radius,int[] colors){paint.setShader(new RadialGradient(x,y,radius,colors,null,Shader.TileMode.CLAMP));c.drawRect(0,0,getWidth(),getHeight(),paint);paint.setShader(null);}
    @Override protected void onDraw(Canvas c){super.onDraw(c);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;c.drawColor(0xff050509);float wave=(float)Math.sin(phase*Math.PI*2);
        glow(c,w*(.18f+.08f*wave),h*.28f,Math.max(w*1.05f,h*.62f),new int[]{0x997e43e8,0x666b36c8,0x333d267e,0x00000000});
        glow(c,w*(.84f-.07f*wave),h*.56f,Math.max(w*.92f,h*.68f),new int[]{0x887b48df,0x554c329f,0x222b205f,0x00000000});
        glow(c,w*(.42f+.10f*wave),h*.90f,Math.max(w*.84f,h*.48f),new int[]{0x665e38b5,0x334a2c88,0x00000000});
    }
}
''',encoding='utf-8')
print('Applied Focus statistics, persisted session history, native schedule swipe pages, animated ambience and Checklist cleanup.')
