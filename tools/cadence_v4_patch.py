from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(".")
PKG = ROOT / "app/src/main/java/com/jeedaily/v3"
PKG.mkdir(parents=True, exist_ok=True)
ANDROID = "{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android", ANDROID[1:-1])

(PKG / "CadenceStore.java").write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.content.SharedPreferences;
final class CadenceStore {
    private static final String PREFS = "cadence_v4";
    private CadenceStore() {}
    private static SharedPreferences p(Context c) { return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE); }
    static int limitMinutes(Context c) { return p(c).getInt("youtube_limit_minutes", 240); }
    static void setLimitMinutes(Context c, int v) { p(c).edit().putInt("youtube_limit_minutes", Math.max(1, Math.min(v, 1440))).apply(); }
    static long focusEnd(Context c) { return p(c).getLong("focus_end",0L); }
    static String sessionMode(Context c) { return p(c).getString("session_mode","timer"); }
    static String sessionPhase(Context c) { return p(c).getString("session_phase","focus"); }
    static int breakMinutes(Context c) { return p(c).getInt("break_minutes",5); }
    static long sessionStarted(Context c) { return p(c).getLong("session_started",0L); }
    static boolean sessionRunning(Context c) { return focusEnd(c)>System.currentTimeMillis(); }
    static boolean focusActive(Context c) { return sessionRunning(c) && !"break".equals(sessionPhase(c)); }
    static void startFocus(Context c,int m) { startTimed(c,m,"timer",0); }
    static void startPomodoro(Context c,int focus,int rest) { startTimed(c,focus,"pomodoro",rest); }
    private static void startTimed(Context c,int m,String mode,int rest) {
        long now=System.currentTimeMillis();
        p(c).edit().putLong("focus_end",now+m*60000L).putLong("session_started",now).putInt("focus_duration",m).putInt("break_minutes",rest).putString("session_mode",mode).putString("session_phase","focus").apply();
    }
    static void startStopwatch(Context c) {
        long now=System.currentTimeMillis();
        p(c).edit().putLong("focus_end",Long.MAX_VALUE).putLong("session_started",now).putString("session_mode","stopwatch").putString("session_phase","focus").apply();
    }
    private static String dayKey() { java.util.Calendar x=java.util.Calendar.getInstance(); return x.get(java.util.Calendar.YEAR)+"_"+x.get(java.util.Calendar.DAY_OF_YEAR); }
    static long todayFocusMs(Context c) { return p(c).getLong("focus_total_"+dayKey(),0L); }
    static long currentFocusMs(Context c) {
        long total=todayFocusMs(c);
        if(sessionRunning(c) && !"break".equals(sessionPhase(c)) && sessionStarted(c)>0L) total+=Math.max(0L,System.currentTimeMillis()-sessionStarted(c));
        return total;
    }
    private static void recordFocus(Context c) {
        SharedPreferences q=p(c); long start=q.getLong("session_started",0L);
        if(start>0L && !"break".equals(q.getString("session_phase","focus"))) {
            String key="focus_total_"+dayKey(); q.edit().putLong(key,q.getLong(key,0L)+Math.max(0,System.currentTimeMillis()-start)).apply();
        }
    }
    static void startBreak(Context c) {
        int rest=breakMinutes(c); if(rest<=0){stopFocus(c);return;}
        recordFocus(c); long now=System.currentTimeMillis();
        p(c).edit().putLong("focus_end",now+rest*60000L).putLong("session_started",now).putString("session_phase","break").apply();
    }
    static void stopFocus(Context c) { recordFocus(c); p(c).edit().remove("focus_end").remove("session_started").putString("session_phase","focus").apply(); }
    static void addSchedule(Context c,String name,String time,String days) {
        try {
            org.json.JSONArray a=new org.json.JSONArray(p(c).getString("schedules_json","[]"));
            org.json.JSONObject item=new org.json.JSONObject();
            item.put("id",java.util.UUID.randomUUID().toString()); item.put("name",name); item.put("time",time); item.put("days",days);
            a.put(item); p(c).edit().putString("schedules_json",a.toString()).apply();
        } catch(Exception ignored) {}
    }
    static org.json.JSONArray schedules(Context c) {
        try { return new org.json.JSONArray(p(c).getString("schedules_json","[]")); }
        catch(Exception e) { return new org.json.JSONArray(); }
    }
    static void removeSchedule(Context c,String id) {
        org.json.JSONArray old=schedules(c), next=new org.json.JSONArray();
        for(int i=0;i<old.length();i++){org.json.JSONObject o=old.optJSONObject(i);if(o!=null&&!id.equals(o.optString("id")))next.put(o);}
        p(c).edit().putString("schedules_json",next.toString()).apply();
    }
    static void saveSchedule(Context c,String name,String time,String days) {
        p(c).edit().putString("schedule_name",name).putString("schedule_time",time).putString("schedule_days",days).apply();
    }
    static String scheduleName(Context c) { return p(c).getString("schedule_name",""); }
    static String scheduleTime(Context c) { return p(c).getString("schedule_time",""); }
    static String scheduleDays(Context c) { return p(c).getString("schedule_days",""); }
}
''', encoding="utf-8")

(PKG / "CadenceActivity.java").write_text(r'''package com.jeedaily.v3;

import android.app.Activity;
import android.app.AppOpsManager;
import android.app.usage.UsageStats;
import android.app.usage.UsageStatsManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ImageView;
import android.widget.ScrollView;
import android.app.TimePickerDialog;
import android.widget.TextView;
import java.util.Calendar;
import java.util.Map;

public class CadenceActivity extends Activity {
    private static final int BG=Color.rgb(8,9,10), PANEL=Color.rgb(25,26,27),
        PANEL2=Color.rgb(34,35,36), WHITE=Color.rgb(245,245,245),
        MUTED=Color.rgb(151,153,153), GREEN=Color.rgb(167,139,250);
    private static final String YOUTUBE="com.google.android.youtube";
    private LinearLayout shell, content, nav;
    private String page="focus";
    private TextView focusStatus, focusTodayLabel;
    private FocusProgressView focusProgress;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(Color.BLACK);
        show("focus");
    }
    @Override protected void onResume() { super.onResume(); if(content!=null) show(page); }

    private void show(String target) {
        page=target;
        shell=new LinearLayout(this); shell.setOrientation(LinearLayout.VERTICAL); shell.setBackgroundColor(BG);
        content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(22),dp(20),dp(22),dp(18));
        ScrollView scroll=new ScrollView(this); scroll.setFillViewport(true); scroll.addView(content);
        shell.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        nav=new LinearLayout(this); nav.setOrientation(LinearLayout.HORIZONTAL);
        nav.setPadding(dp(10),dp(8),dp(10),dp(12)); nav.setBackgroundColor(Color.BLACK);
        addNav("Focus","focus"); addNav("Schedule","schedule"); addNav("Blocks","blocks");
        shell.addView(nav,new LinearLayout.LayoutParams(-1,dp(72)));
        setContentView(shell);
        if(target.equals("focus")) renderFocus();
        else if(target.equals("schedule")) renderSchedule();
        else if(target.equals("blocks")) renderBlocks();
        else if(target.equals("focus_settings")) renderFocusSettings();
        else if(target.equals("timer")) renderTimer();
        else if(target.equals("limit")) renderLimit();
        else if(target.equals("permissions")) renderPermissions();
        else if(target.equals("shorts")) renderShorts();
        else if(target.equals("screen_time")) renderScreenTime();
    }

    private void header(String title,String sub) {
        content.addView(txt("CADENCE",10,GREEN,true),m(-1,-2,0,0,0,10));
        content.addView(txt(title,29,WHITE,true),m(-1,-2,0,0,0,5));
        content.addView(txt(sub,13,MUTED,false),m(-1,-2,0,0,0,22));
    }
    private void renderFocus() {
        content.setPadding(dp(22),dp(18),dp(22),dp(14));
        LinearLayout top=new LinearLayout(this); top.setGravity(Gravity.CENTER_VERTICAL);
        TextView brand=txt("CADENCE",12,GREEN,true); top.addView(brand,new LinearLayout.LayoutParams(0,-2,1));
        TextView badge=txt("TODAY",11,MUTED,true); top.addView(badge);
        content.addView(top,m(-1,dp(34),0,0,0,10));
        TextView title=txt("Focus",29,WHITE,true); content.addView(title);
        content.addView(txt("Make time for what matters.",13,MUTED,false),m(-1,-2,0,3,0,12));

        LinearLayout ringWrap=new LinearLayout(this); ringWrap.setGravity(Gravity.CENTER);
        android.widget.FrameLayout ring=new android.widget.FrameLayout(this);
        focusProgress=new FocusProgressView(this);
        focusProgress.setProgress(CadenceStore.currentFocusMs(this)/(6f*60f*60f*1000f));
        ring.addView(focusProgress,new android.widget.FrameLayout.LayoutParams(-1,-1));
        LinearLayout ringText=new LinearLayout(this); ringText.setOrientation(LinearLayout.VERTICAL); ringText.setGravity(Gravity.CENTER); ringText.setPadding(dp(22),dp(22),dp(22),dp(22));
        TextView ringHeading=txt(CadenceStore.sessionRunning(this)?"SESSION ACTIVE":"FOCUS TODAY",10,MUTED,true);ringHeading.setGravity(Gravity.CENTER);ringText.addView(ringHeading,m(-1,-2,0,0,0,0));
        focusStatus=txt(CadenceStore.sessionRunning(this)?remaining():formatDuration(CadenceStore.currentFocusMs(this)),30,WHITE,true);focusStatus.setGravity(Gravity.CENTER);
        ringText.addView(focusStatus,m(-1,-2,0,5,0,3));
        focusTodayLabel=txt(CadenceStore.sessionRunning(this)?"TIME REMAINING":"OF 6H DAILY GOAL",10,MUTED,true);focusTodayLabel.setGravity(Gravity.CENTER);
        ringText.addView(focusTodayLabel,m(-1,-2,0,0,0,0));
        ring.addView(ringText,new android.widget.FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
        ringWrap.addView(ring,new LinearLayout.LayoutParams(dp(224),dp(224)));
        content.addView(ringWrap,m(-1,dp(246),0,0,0,8));
        long focusedMinutes=CadenceStore.currentFocusMs(this)/60000L;
        LinearLayout target=card();
        LinearLayout targetTop=new LinearLayout(this);targetTop.setGravity(Gravity.CENTER_VERTICAL);
        targetTop.addView(txt("DAILY FOCUS GOAL",10,MUTED,true),new LinearLayout.LayoutParams(0,-2,1));
        targetTop.addView(txt(String.format(java.util.Locale.ROOT,"%.1f / 6.0 h",focusedMinutes/60.0),13,WHITE,true));
        target.addView(targetTop);
        android.widget.ProgressBar goalBar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        goalBar.setMax(360);goalBar.setProgress((int)Math.min(360,focusedMinutes));
        if(Build.VERSION.SDK_INT>=21){goalBar.setProgressTintList(android.content.res.ColorStateList.valueOf(GREEN));goalBar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(PANEL2));}
        target.addView(goalBar,m(-1,dp(7),0,12,0,7));
        target.addView(txt(Math.min(100,focusedMinutes*100/360)+"% of your daily target · Focus time recorded by Cadence",11,MUTED,false));
        content.addView(target,m(-1,-2,0,0,0,14));
        if(CadenceStore.sessionRunning(this)) startFocusTicker();

        LinearLayout screen=card();
        screen.addView(txt("SCREEN TIME",10,MUTED,true));
        screen.addView(txt((hasUsageAccess()?String.format(java.util.Locale.ROOT,"%.1f h",usageMinutes()/60.0):"Usage access needed"),23,WHITE,true),m(-1,-2,0,6,0,2));
        screen.addView(txt("Today's device usage  ·  Tap for app breakdown  ›",12,MUTED,false));
        screen.setOnClickListener(v->show("screen_time"));
        content.addView(screen,m(-1,-2,0,0,0,14));

        content.addView(section("SUGGESTED SCHEDULE"),m(-1,-2,0,4,0,8));
        LinearLayout schedule=card(); schedule.setOrientation(LinearLayout.HORIZONTAL); schedule.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout scheduleText=new LinearLayout(this); scheduleText.setOrientation(LinearLayout.VERTICAL);
        String sn=CadenceStore.scheduleName(this).isEmpty()?"Study session":CadenceStore.scheduleName(this);
        String st=CadenceStore.scheduleTime(this).isEmpty()?"Set a study schedule":CadenceStore.scheduleTime(this)+" · "+CadenceStore.scheduleDays(this);
        scheduleText.addView(txt(sn,17,WHITE,true)); scheduleText.addView(txt(st,12,MUTED,false),m(-1,-2,0,5,0,0));
        schedule.addView(scheduleText,new LinearLayout.LayoutParams(0,-2,1));
        TextView edit=txt("＋",25,GREEN,true); edit.setGravity(Gravity.CENTER); schedule.addView(edit,m(dp(42),dp(42),8,0,0,0));
        schedule.setOnClickListener(v->show("schedule"));
        content.addView(schedule,m(-1,-2,0,0,0,14));

        Button start=button(CadenceStore.sessionRunning(this)?"End focus session":"Start focus timer");
        start.setOnClickListener(v->{ if(CadenceStore.sessionRunning(this)) { CadenceStore.stopFocus(this); if(focusTicker!=null)focusTicker.cancel(); show("focus"); } else showSessionSheet(); });
        content.addView(start,m(-1,dp(60),0,4,0,0));
    }
    private void renderSchedule() {
        header("Schedule","Build as many routines as your week needs.");
        org.json.JSONArray routines=CadenceStore.schedules(this);
        content.addView(section("YOUR ROUTINES  ·  "+routines.length()),m(-1,-2,0,0,0,10));
        if(routines.length()==0)content.addView(note("No routines yet. Create your first study block below."),m(-1,-2,0,0,0,12));
        for(int i=0;i<routines.length();i++){
            org.json.JSONObject item=routines.optJSONObject(i);if(item==null)continue;
            String id=item.optString("id"),name=item.optString("name"),time=item.optString("time"),days=item.optString("days");
            LinearLayout c=card();c.addView(txt("◷  "+name,17,WHITE,true));
            c.addView(txt(time+"   ·   "+days,12,MUTED,false),m(-1,-2,0,6,0,8));
            TextView remove=txt("REMOVE ROUTINE  ×",10,GREEN,true);c.addView(remove);
            remove.setOnClickListener(v->{CadenceStore.removeSchedule(this,id);show("schedule");});
            content.addView(c,m(-1,-2,0,0,0,9));
        }
        content.addView(section("＋  CREATE A ROUTINE"),m(-1,-2,0,18,0,10));
        EditText name=edit("e.g. Physics problem practice");content.addView(name,m(-1,dp(56),0,0,0,14));
        content.addView(section("REPEAT ON"),m(-1,-2,0,0,0,8));
        String[] days={"Mon","Tue","Wed","Thu","Fri","Sat","Sun"},letters={"M","T","W","T","F","S","S"};
        LinearLayout dayChips=new LinearLayout(this);dayChips.setGravity(Gravity.CENTER);dayChips.setBackground(bg(PANEL2,16));dayChips.setPadding(dp(5),dp(5),dp(5),dp(5));
        boolean[] chosen={true,true,true,true,true,false,false};
        for(int i=0;i<7;i++){final int ix=i;TextView chip=txt(letters[i],13,chosen[i]?BG:WHITE,true);chip.setGravity(Gravity.CENTER);chip.setBackground(bg(chosen[i]?GREEN:PANEL2,24));dayChips.addView(chip,new LinearLayout.LayoutParams(0,dp(42),1));chip.setOnClickListener(v->{chosen[ix]=!chosen[ix];chip.setTextColor(chosen[ix]?BG:WHITE);chip.setBackground(bg(chosen[ix]?GREEN:PANEL2,24));});}
        content.addView(dayChips,m(-1,-2,0,0,0,16));
        content.addView(section("TIME WINDOW"),m(-1,-2,0,0,0,8));
        final int[] st={14,0},en={16,0};TextView from=optionRow("START","02:00 PM"),to=optionRow("END","04:00 PM");
        from.setOnClickListener(v->new TimePickerDialog(this,(view,h,mn)->{st[0]=h;st[1]=mn;from.setText("START                         "+clockText(h,mn)+"   ›");},st[0],st[1],false).show());
        to.setOnClickListener(v->new TimePickerDialog(this,(view,h,mn)->{en[0]=h;en[1]=mn;to.setText("END                         "+clockText(h,mn)+"   ›");},en[0],en[1],false).show());
        content.addView(from,m(-1,dp(54),0,0,0,7));content.addView(to,m(-1,dp(54),0,0,0,16));
        Button save=button("＋  Save routine");content.addView(save,m(-1,dp(56),0,0,0,12));
        save.setOnClickListener(v->{String n=name.getText().toString().trim();if(n.isEmpty()){name.setError("Give this routine a name");return;}
            if(en[0]*60+en[1]<=st[0]*60+st[1]){android.widget.Toast.makeText(this,"End time must be later than start",android.widget.Toast.LENGTH_SHORT).show();return;}
            StringBuilder selected=new StringBuilder();for(int i=0;i<7;i++)if(chosen[i]){if(selected.length()>0)selected.append(" · ");selected.append(days[i]);}
            if(selected.length()==0){android.widget.Toast.makeText(this,"Choose at least one day",android.widget.Toast.LENGTH_SHORT).show();return;}
            CadenceStore.addSchedule(this,n,clockText(st[0],st[1])+" – "+clockText(en[0],en[1]),selected.toString());show("schedule");});
        content.addView(note("Each routine is saved independently. New routines never overwrite existing ones; schedules do not start blocking without your confirmation."),m(-1,-2,0,8,0,0));
    }
    private String clockText(int h,int minute){return String.format(java.util.Locale.ROOT,"%02d:%02d %s",h%12==0?12:h%12,minute,h<12?"AM":"PM");}
    private void renderBlocks() {
        header("Blocks","Manage the distractions you want to limit.");
        content.addView(section("APP LIMITS"),m(-1,-2,0,0,0,10));
        content.addView(navCard("YouTube","Daily allowance · "+(CadenceStore.limitMinutes(this)/60)+" h",()->show("limit")));
        content.addView(navCard("Permissions & special access","Usage Access + Accessibility",()->show("permissions")));
        content.addView(section("CONTENT CONTROLS"),m(-1,-2,0,22,0,10));
        content.addView(navCard("YouTube Shorts","Control Shorts separately from regular videos",()->show("shorts")));
        content.addView(note("A restriction is shown as configured until its enforcement service is implemented and verified. This build does not yet block apps or Shorts."));
    }
    private void renderFocusSettings() {
        header("Ultra Focus","Choose how your focus sessions should behave.");
        content.addView(settingInfo("Strict mode","Designed to keep selected distractions unavailable during a session.","Not available yet"));
        content.addView(settingInfo("YouTube Study Mode","Planned to preserve approved study videos while limiting distractions.","Not available yet"));
        content.addView(settingInfo("Block home screen","A future focus profile option; not enforced in this build.","Not available yet"));
        content.addView(note("These controls are intentionally not presented as working switches until their Android enforcement is implemented and tested."));
        content.addView(backButton("Back to Focus", "focus"));
    }
    private void renderTimer() {
        header("Focus timer","Choose a session style.");
        content.addView(navCard("Pomodoro","25 min focus · 5 min break",()->beginFocus(25)));
        content.addView(navCard("45-minute session","A longer uninterrupted block",()->beginFocus(45)));
        content.addView(navCard("90-minute session","A deep-work block",()->beginFocus(90)));
        content.addView(note("Focus sessions require Accessibility access and at least one selected app in Blocks → Choose apps. The countdown runs in the foreground; selected apps are restricted while the timed session is active."));
        content.addView(backButton("Back to Focus","focus"));
    }
    private void showSessionSheet() {
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this); panel.setOrientation(LinearLayout.VERTICAL); panel.setPadding(dp(20),dp(18),dp(20),dp(22)); panel.setBackground(bg(PANEL,26));
        TextView handle=txt("━━━━",12,MUTED,true); handle.setGravity(Gravity.CENTER); panel.addView(handle,m(-1,dp(22),0,0,0,12));
        panel.addView(txt("Start a focus session",21,WHITE,true),m(-1,-2,0,0,0,5));
        panel.addView(txt("Choose a mode. Each one behaves differently.",12,MUTED,false),m(-1,-2,0,0,0,16));
        final int[] mode={0},focus={25},rest={5},duration={45};
        LinearLayout tabs=new LinearLayout(this); tabs.setPadding(dp(4),dp(4),dp(4),dp(4)); tabs.setBackground(bg(PANEL2,16));
        TextView[] tv=new TextView[3]; String[] names={"Pomodoro","Timer","Stopwatch"};
        for(int i=0;i<3;i++){final int ix=i;TextView t=txt(names[i],13,WHITE,true);t.setGravity(Gravity.CENTER);tabs.addView(t,new LinearLayout.LayoutParams(0,dp(48),1));tv[i]=t;t.setOnClickListener(v->{mode[0]=ix;});}
        panel.addView(tabs,m(-1,-2,0,0,0,16));
        LinearLayout options=new LinearLayout(this);options.setOrientation(LinearLayout.VERTICAL);panel.addView(options,m(-1,-2,0,0,0,14));
        final TextView[] focusRow={null},breakRow={null};
        // Rebuild option rows with tap-to-configure controls for the selected mode.
        final Runnable[] refresh={null}; refresh[0]=()->{
            for(int j=0;j<3;j++){tv[j].setTextColor(j==mode[0]?GREEN:WHITE);tv[j].setBackground(bg(j==mode[0]?0xff344b30:PANEL2,14));}
            options.removeAllViews();
            if(mode[0]==0){
                TextView frow=optionRow("Focus duration",focus[0]+" minutes"); frow.setOnClickListener(v->pickMinutes("Focus duration",focus[0],n->{focus[0]=n;refresh[0].run();}));
                TextView brow=optionRow("Break duration",rest[0]==0?"No break":rest[0]+" minutes"); brow.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Break duration").setItems(new String[]{"No breaks","5 minutes","10 minutes","15 minutes"},(d,w)->{rest[0]=new int[]{0,5,10,15}[w];refresh[0].run();}).show());
                options.addView(frow,m(-1,dp(58),0,0,0,7));options.addView(brow,m(-1,dp(58),0,0,0,9));
                options.addView(txt("Focus block → timed break. App blocking pauses during the break.",12,MUTED,false));
            } else if(mode[0]==1){
                TextView drow=optionRow("Countdown duration",duration[0]+" minutes");drow.setOnClickListener(v->pickMinutes("Countdown duration",duration[0],n->{duration[0]=n;refresh[0].run();}));
                options.addView(drow,m(-1,dp(58),0,0,0,9));options.addView(txt("One countdown. The session ends automatically at zero.",12,MUTED,false));
            } else {
                options.addView(note("Counts upward from 00:00. No duration or break. Selected apps remain blocked until you stop the stopwatch."),m(-1,-2,0,0,0,8));
            }
        };
        // Rebind tab actions to the full mode renderer.
        for(int i=0;i<3;i++){final int ix=i;tv[i].setOnClickListener(v->{mode[0]=ix;refresh[0].run();});}
        Button go=button("Start session");panel.addView(go,m(-1,dp(58),0,16,0,0));
        go.setOnClickListener(v->{
            dialog.dismiss();
            if(!hasAccessibilityAccess()){show("permissions");return;}
            if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}
            if(mode[0]==0)CadenceStore.startPomodoro(this,focus[0],rest[0]);
            else if(mode[0]==1)CadenceStore.startFocus(this,duration[0]);
            else CadenceStore.startStopwatch(this);
            show("focus");
        });
        refresh[0].run();
        dialog.setContentView(panel);android.view.Window w=dialog.getWindow();
        if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(-1,-2);w.setGravity(Gravity.BOTTOM);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.65f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(-1,-2);
    }
    private interface MinutePicked { void picked(int value); }
    private void pickMinutes(String title,int current,MinutePicked picked) {
        String[] labels={"15 minutes","25 minutes","45 minutes","60 minutes","90 minutes","120 minutes"};int[] values={15,25,45,60,90,120};
        new android.app.AlertDialog.Builder(this).setTitle(title).setItems(labels,(d,w)->picked.picked(values[w])).show();
    }
    private TextView optionRow(String title,String value) {
        TextView t=txt(title+"                         "+value+"   ›",15,WHITE,true);t.setGravity(Gravity.CENTER_VERTICAL);t.setPadding(dp(14),0,dp(14),0);t.setBackground(bg(PANEL2,14));return t;
    }
    private void refreshSessionOptions(TextView[] tabs,int mode,int focus,int rest,int duration,LinearLayout options) {
        for(int j=0;j<3;j++){tabs[j].setTextColor(j==mode?GREEN:WHITE);tabs[j].setBackground(bg(j==mode?0xff344b30:PANEL2,14));}
    }
    private void renderLimit() {
        header("YouTube limit","Set your daily usage allowance.");
        LinearLayout box=card();
        box.addView(txt("DAILY ALLOWANCE",10,MUTED,true));
        int currentHours=Math.max(1,Math.min(4,CadenceStore.limitMinutes(this)/60));
        final int[] selectedHours={currentHours};
        TextView chosen=optionRow("Daily app allowance",currentHours+" h");
        chosen.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Choose daily allowance").setItems(new String[]{"1 hour","2 hours","3 hours","4 hours"},(d,w)->{selectedHours[0]=w+1;chosen.setText("Daily app allowance                         "+selectedHours[0]+" h   ›");}).show());
        box.addView(chosen,m(-1,dp(58),0,10,0,10));
        box.addView(txt("Used today: "+String.format(java.util.Locale.ROOT,"%.2f h",usageMinutes()/60.0),13,MUTED,false));
        Button save=button("Save allowance");
        save.setOnClickListener(v->{CadenceStore.setLimitMinutes(this,selectedHours[0]*60);show("blocks");});
        box.addView(save,m(-1,dp(50),0,12,0,0)); content.addView(box);
        content.addView(note("This setting is stored and usage can be measured with Usage Access. Blocking after the limit is not implemented yet."));
        content.addView(backButton("Back to Blocks","blocks"));
    }
    private void renderPermissions() {
        header("Permission setup","Cadence needs special access before it can monitor or enforce app rules. Android asks you to approve each access in Settings.");
        content.addView(settingInfo("1 · Usage access", "Reads foreground app usage so daily limits can be calculated. Cadence does not receive your passwords or message contents.",hasUsageAccess()?"Permission granted":"Permission required"));
        Button usage=button(hasUsageAccess()?"Review usage access":"Grant usage access");
        usage.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
        content.addView(usage,m(-1,dp(52),0,10,0,18));
        content.addView(settingInfo("2 · Accessibility service", "Allows Cadence to detect which app is currently on screen and bring up a restriction screen when an enabled rule is triggered. Android requires you to turn this on manually.",hasAccessibilityAccess()?"Permission granted":"Permission required"));
        Button accessibility=button(hasAccessibilityAccess()?"Review accessibility settings":"Enable Cadence accessibility");
        accessibility.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
        content.addView(accessibility,m(-1,dp(52),0,10,0,18));
        content.addView(settingInfo("Restricted settings · Android 13+","1. Open App info below.  2. Look at the top-right corner for ⋮.  3. Choose Allow restricted settings and confirm.  4. Return to Accessibility and enable Cadence. Android/OEM controls whether this option appears.", "Manual system approval"));
        Button guide=button("Where is the ⋮ menu?");
        guide.setBackground(bg(PANEL2,28));guide.setTextColor(WHITE);
        guide.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Find Allow restricted settings").setMessage("Open Android Settings → Apps → Cadence (App info). Check the top-right ⋮ menu. If Android offers Allow restricted settings, tap it and confirm. Then return to Settings → Accessibility → Installed apps → Cadence.\n\nIf there is no ⋮ menu or no Allow restricted settings entry, this is controlled by Android and your phone manufacturer. Cadence cannot switch it on itself.").setPositiveButton("Open App info",(d,w)->{try{startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,android.net.Uri.parse("package:"+getPackageName())));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}}).setNegativeButton("Close",null).show());
        content.addView(guide,m(-1,dp(50),0,10,0,8));
        Button appInfo=button("Open Cadence app info");
        appInfo.setOnClickListener(v->{try{Intent i=new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,android.net.Uri.parse("package:"+getPackageName()));startActivity(i);}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
        content.addView(appInfo,m(-1,dp(52),0,10,0,16));
        content.addView(note("After returning from Settings, Cadence re-checks both permissions. In Accessibility, find Cadence under downloaded/installed apps and switch it on. If the switch is disabled, use App info → ⋮ → Allow restricted settings first."));
        content.addView(backButton("Back to Blocks","blocks"));
    }
    private void renderShorts() {
        header("YouTube Shorts","Separate short-form content from regular videos.");
        content.addView(settingInfo("Shorts restriction","The design will keep regular YouTube videos accessible while restricting Shorts.","Research / implementation pending"));
        content.addView(note("Shorts detection needs UI-aware testing against real YouTube versions. No Shorts-blocking switch will appear until it works reliably."));
        content.addView(backButton("Back to Blocks","blocks"));
    }
    private View settingInfo(String title,String detail,String state) {
        LinearLayout c=card(); c.addView(txt(title,17,WHITE,true));
        c.addView(txt(detail,12,MUTED,false),m(-1,-2,0,7,0,8));
        c.addView(txt(state.toUpperCase(),10,GREEN,true)); return c;
    }
    private View navCard(String title,String detail,Runnable action) {
        LinearLayout c=card(); c.setClickable(true); c.setFocusable(true);
        c.addView(txt(title,17,WHITE,true)); c.addView(txt(detail,12,MUTED,false),m(-1,-2,0,6,0,0));
        c.setOnClickListener(v->action.run()); return c;
    }
    private View note(String s) { TextView t=txt(s,12,MUTED,false);t.setPadding(dp(15),dp(15),dp(15),dp(15));t.setBackground(bg(PANEL2,14));return t; }
    private LinearLayout card() { LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(17),dp(17),dp(17),dp(17));c.setBackground(bg(PANEL,18));return c; }
    private TextView section(String s) { return txt(s,10,MUTED,true); }
    private TextView txt(String s,int size,int color,boolean bold) { TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return t; }
    private EditText edit(String hint) { EditText e=new EditText(this);e.setSingleLine(true);e.setTextSize(14);e.setTextColor(WHITE);e.setHintTextColor(MUTED);e.setHint(hint);e.setPadding(dp(14),0,dp(14),0);e.setBackground(bg(PANEL,13));return e; }
    private Button button(String s) { Button b=new Button(this);b.setText(s);b.setTextSize(14);b.setTextColor(Color.rgb(12,20,10));b.setAllCaps(false);b.setTypeface(Typeface.DEFAULT,Typeface.BOLD);b.setBackground(bg(GREEN,30));return b; }
    private View backButton(String s,String dest) { Button b=button(s);b.setOnClickListener(v->show(dest));return b; }
    private void addNav(String label,String dest) {
        TextView t=txt(label,13,page.equals(dest)?GREEN:MUTED,true);t.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-1,1);nav.addView(t,p);t.setOnClickListener(v->show(dest));
    }
    private GradientDrawable bg(int color,int radius) { GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));return d; }
    private LinearLayout.LayoutParams m(int w,int h,int l,int top,int r,int bottom) { LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(w,h);p.setMargins(dp(l),dp(top),dp(r),dp(bottom));return p; }
    private int dp(float v) { return (int)(v*getResources().getDisplayMetrics().density+0.5f); }
    private boolean hasUsageAccess() {
        try { AppOpsManager a=(AppOpsManager)getSystemService(Context.APP_OPS_SERVICE);int mode;
            if(Build.VERSION.SDK_INT>=29)mode=a.unsafeCheckOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),getPackageName());
            else mode=a.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),getPackageName());
            return mode==AppOpsManager.MODE_ALLOWED;
        } catch(Exception e){return false;}
    }
    private boolean hasAccessibilityAccess() {
        try {
            String enabled=Settings.Secure.getString(getContentResolver(),Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES);
            String expected=new android.content.ComponentName(this,CadenceAccessibilityService.class).flattenToString();
            return enabled!=null && enabled.toLowerCase(java.util.Locale.ROOT).contains(expected.toLowerCase(java.util.Locale.ROOT));
        } catch(Exception e) { return false; }
    }
    private void renderScreenTime() {
        header("Screen Time","See where today's device time went.");
        if(!hasUsageAccess()) {
            content.addView(settingInfo("Usage access required","Android permission is needed to show time spent in each app.","Not enabled"));
            Button grant=button("Grant usage access");
            grant.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
            content.addView(grant,m(-1,dp(54),0,12,0,12));
            content.addView(backButton("Back to Focus","focus"));return;
        }
        Calendar day=Calendar.getInstance();day.set(Calendar.HOUR_OF_DAY,0);day.set(Calendar.MINUTE,0);day.set(Calendar.SECOND,0);day.set(Calendar.MILLISECOND,0);
        UsageStatsManager manager=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
        Map<String,UsageStats> stats=manager.queryAndAggregateUsageStats(day.getTimeInMillis(),System.currentTimeMillis());
        java.util.ArrayList<Map.Entry<String,UsageStats>> rows=new java.util.ArrayList<>(stats.entrySet());
        rows.removeIf(e->e.getKey().equals(getPackageName())||e.getValue().getTotalTimeInForeground()<=0);
        rows.sort((a,b)->Long.compare(b.getValue().getTotalTimeInForeground(),a.getValue().getTotalTimeInForeground()));
        long total=0;for(Map.Entry<String,UsageStats> e:rows)total+=e.getValue().getTotalTimeInForeground();
        LinearLayout totalCard=card();totalCard.addView(txt("TOTAL APP USAGE TODAY",10,MUTED,true));
        totalCard.addView(txt(String.format(java.util.Locale.ROOT,"%.2f h",total/3600000.0),30,WHITE,true),m(-1,-2,0,5,0,0));content.addView(totalCard,m(-1,-2,0,0,0,16));
        content.addView(section("APP BREAKDOWN  ·  MOST USED FIRST"),m(-1,-2,0,0,0,10));
        android.content.pm.PackageManager pm=getPackageManager();
        for(Map.Entry<String,UsageStats> e:rows) {
            String pkg=e.getKey(),label=pkg;android.graphics.drawable.Drawable icon=null;
            try{android.content.pm.ApplicationInfo ai=pm.getApplicationInfo(pkg,0);label=pm.getApplicationLabel(ai).toString();icon=pm.getApplicationIcon(ai);}catch(Exception ignored){}
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(12),dp(10),dp(12),dp(10));row.setBackground(bg(PANEL,14));
            if(icon!=null){ImageView iv=new ImageView(this);iv.setImageDrawable(icon);row.addView(iv,m(dp(38),dp(38),0,0,12,0));}
            LinearLayout names=new LinearLayout(this);names.setOrientation(LinearLayout.VERTICAL);names.addView(txt(label,14,WHITE,true));names.addView(txt(pkg,9,MUTED,false),m(-1,-2,0,2,0,0));
            row.addView(names,new LinearLayout.LayoutParams(0,-2,1));
            row.addView(txt(String.format(java.util.Locale.ROOT,"%.2f h",e.getValue().getTotalTimeInForeground()/3600000.0),13,GREEN,true));
            content.addView(row,m(-1,-2,0,0,0,6));
        }
        if(rows.isEmpty())content.addView(note("No app usage has been recorded today yet."));
        content.addView(backButton("Back to Focus","focus"));
    }
    private long usageMinutes() {
        if(!hasUsageAccess())return 0;
        try { Calendar c=Calendar.getInstance();c.set(Calendar.HOUR_OF_DAY,0);c.set(Calendar.MINUTE,0);c.set(Calendar.SECOND,0);c.set(Calendar.MILLISECOND,0);
            UsageStatsManager u=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
            Map<String,UsageStats> map=u.queryAndAggregateUsageStats(c.getTimeInMillis(),System.currentTimeMillis());
            long total=0L;
            for(Map.Entry<String,UsageStats> entry:map.entrySet()) {
                if(!entry.getKey().equals(getPackageName())) total+=entry.getValue().getTotalTimeInForeground();
            }
            return total/60000L;
        }catch(Exception e){return 0;}
    }
    private android.os.CountDownTimer focusTicker;
    private void beginFocus(int minutes) {
        if(!hasAccessibilityAccess()) { show("permissions"); return; }
        if(CadenceEnforcement.selectedPackages(this).isEmpty()) { show("apps"); return; }
        CadenceStore.startFocus(this,minutes);
        show("focus");
    }
    private void startFocusTicker() {
        if(focusTicker!=null)focusTicker.cancel();
        if("stopwatch".equals(CadenceStore.sessionMode(this))){
            focusTicker=new android.os.CountDownTimer(31536000000L,1000){
                @Override public void onTick(long ignored){if(focusStatus!=null)focusStatus.setText(elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(CadenceActivity.this))); updateFocusProgress();}
                @Override public void onFinish(){}
            }.start();return;
        }
        long ms=CadenceStore.focusEnd(this)-System.currentTimeMillis();
        if(ms<=0){
            if("pomodoro".equals(CadenceStore.sessionMode(this))&&"focus".equals(CadenceStore.sessionPhase(this))&&CadenceStore.breakMinutes(this)>0){CadenceStore.startBreak(this);show("focus");return;}
            CadenceStore.stopFocus(this);show("focus");return;
        }
        focusTicker=new android.os.CountDownTimer(ms,1000){
            @Override public void onTick(long left){if(focusStatus!=null)focusStatus.setText(remainingClock(left)); updateFocusProgress();}
            @Override public void onFinish(){
                if("pomodoro".equals(CadenceStore.sessionMode(CadenceActivity.this))&&"focus".equals(CadenceStore.sessionPhase(CadenceActivity.this))&&CadenceStore.breakMinutes(CadenceActivity.this)>0){CadenceStore.startBreak(CadenceActivity.this);show("focus");}
                else{CadenceStore.stopFocus(CadenceActivity.this);show("focus");}
            }
        }.start();
    }
    private void updateFocusProgress() {
        long ms=CadenceStore.currentFocusMs(this);
        if(focusProgress!=null)focusProgress.setProgress(ms/(6f*60f*60f*1000f));
        if(focusTodayLabel!=null)focusTodayLabel.setText(CadenceStore.sessionRunning(this)?"TIME REMAINING":String.format(java.util.Locale.ROOT,"%.0f%% OF 6H GOAL",Math.min(100,ms*100f/(6f*60f*60f*1000f))));
    }
    private String formatDuration(long ms) {
        return String.format(java.util.Locale.ROOT,"%.2f h",Math.max(0L,ms)/3600000.0);
    }
    private static final class FocusProgressView extends View {
        private final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        private final RectF arc=new RectF();
        private float progress;
        FocusProgressView(Context c){super(c);}
        void setProgress(float p){progress=Math.max(0f,Math.min(1f,p));invalidate();}
        @Override protected void onDraw(Canvas canvas){
            super.onDraw(canvas);float d=getResources().getDisplayMetrics().density,stroke=11f*d,pad=stroke/2f+2*d;
            float size=Math.min(getWidth(),getHeight()),left=(getWidth()-size)/2f+pad,top=(getHeight()-size)/2f+pad;
            arc.set(left,top,left+size-2*pad,top+size-2*pad);
            paint.setStyle(Paint.Style.STROKE);paint.setStrokeWidth(stroke);paint.setStrokeCap(Paint.Cap.ROUND);
            paint.setColor(Color.rgb(42,45,43));canvas.drawArc(arc,0,360,false,paint);
            paint.setColor(Color.rgb(167,139,250));canvas.drawArc(arc,-90,360f*progress,false,paint);
        }
    }
    private String elapsedClock(long ms){long seconds=Math.max(0L,ms)/1000L;long h=seconds/3600L,m=(seconds%3600L)/60L,sec=seconds%60L;return h>0?String.format(java.util.Locale.ROOT,"%d:%02d:%02d",h,m,sec):String.format(java.util.Locale.ROOT,"%02d:%02d",m,sec);}
    private String remainingClock(long ms) {long seconds=(Math.max(0L,ms)+999L)/1000L;long h=seconds/3600L,m=(seconds%3600L)/60L,sec=seconds%60L;return h>0?String.format(java.util.Locale.ROOT,"%d:%02d:%02d",h,m,sec):String.format(java.util.Locale.ROOT,"%02d:%02d",m,sec);}
    private String remaining() { return "stopwatch".equals(CadenceStore.sessionMode(this))?elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(this)):remainingClock(CadenceStore.focusEnd(this)-System.currentTimeMillis()); }
}
''', encoding="utf-8")

# Accessibility service: Android requires the user to enable this explicitly in Settings.
(PKG / "CadenceAccessibilityService.java").write_text(r'''package com.jeedaily.v3;

import android.accessibilityservice.AccessibilityService;
import android.view.accessibility.AccessibilityEvent;

public class CadenceAccessibilityService extends AccessibilityService {
    @Override public void onAccessibilityEvent(AccessibilityEvent event) {
        if (event == null || event.getPackageName() == null) return;
        // Record the foreground package as a platform signal. Enforcement rules are
        // deliberately not advertised as active until the blocking flow is implemented.
        getSharedPreferences("cadence_v4", MODE_PRIVATE).edit()
            .putString("last_foreground_package", event.getPackageName().toString())
            .putLong("last_foreground_seen_at", System.currentTimeMillis())
            .apply();
    }
    @Override public void onInterrupt() { }
}
''', encoding="utf-8")

res = ROOT / "app/src/main/res"
(res / "xml").mkdir(parents=True, exist_ok=True)
(res / "xml/cadence_accessibility_service.xml").write_text(
    """<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowsChanged"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:notificationTimeout="100"
    android:canRetrieveWindowContent="false"
    android:description="@string/cadence_accessibility_description" />
""", encoding="utf-8")
values = res / "values"
values.mkdir(parents=True, exist_ok=True)
strings = values / "strings.xml"
if strings.exists():
    st = ET.parse(strings); sr = st.getroot()
else:
    sr = ET.Element("resources"); st = ET.ElementTree(sr)
if not any(x.get("name") == "cadence_accessibility_description" for x in sr.findall("string")):
    x=ET.SubElement(sr,"string",{"name":"cadence_accessibility_description"})
    x.text="Allows Cadence to detect the foreground app for app-limit and focus enforcement."
st.write(strings,encoding="utf-8",xml_declaration=True)

manifest = ROOT / "app/src/main/AndroidManifest.xml"
tree = ET.parse(manifest)
root = tree.getroot()
app = root.find("application")
if app is None: raise SystemExit("AndroidManifest.xml has no application element")
if not any(x.get(ANDROID+"name")=="android.permission.PACKAGE_USAGE_STATS" for x in root.findall("uses-permission")):
    ET.SubElement(root,"uses-permission",{ANDROID+"name":"android.permission.PACKAGE_USAGE_STATS"})
# Cadence's user-controlled Screen Time category manager must be able to list
# installed launchable apps on Android 11+ package-visibility restricted devices.
if not any(x.get(ANDROID+"name")=="android.permission.QUERY_ALL_PACKAGES" for x in root.findall("uses-permission")):
    ET.SubElement(root,"uses-permission",{ANDROID+"name":"android.permission.QUERY_ALL_PACKAGES"})
if not any(x.get(ANDROID+"name")==".CadenceAccessibilityService" for x in app.findall("service")):
    svc=ET.SubElement(app,"service",{
        ANDROID+"name":".CadenceAccessibilityService",
        ANDROID+"label":"Cadence app monitoring",
        ANDROID+"permission":"android.permission.BIND_ACCESSIBILITY_SERVICE",
        ANDROID+"exported":"true"
    })
    meta=ET.SubElement(svc,"meta-data",{
        ANDROID+"name":"android.accessibilityservice",
        ANDROID+"resource":"@xml/cadence_accessibility_service"
    })
    filt=ET.SubElement(svc,"intent-filter")
    ET.SubElement(filt,"action",{ANDROID+"name":"android.accessibilityservice.AccessibilityService"})
# Preserve the existing app icon and widget declarations; change only label and launcher route.
app.set(ANDROID+"label","Cadence")
launcher=None
for activity in app.findall("activity"):
    for filt in list(activity.findall("intent-filter")):
        actions=[x.get(ANDROID+"name") for x in filt.findall("action")]
        cats=[x.get(ANDROID+"name") for x in filt.findall("category")]
        if "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in cats:
            launcher=activity; activity.remove(filt); break
if launcher is None: raise SystemExit("Could not find existing launcher activity in manifest")
launcher.set(ANDROID+"exported","false")
new=ET.SubElement(app,"activity",{ANDROID+"name":".CadenceActivity",ANDROID+"exported":"true",ANDROID+"label":"Cadence"})
f=ET.SubElement(new,"intent-filter")
ET.SubElement(f,"action",{ANDROID+"name":"android.intent.action.MAIN"})
ET.SubElement(f,"category",{ANDROID+"name":"android.intent.category.LAUNCHER"})
tree.write(manifest,encoding="utf-8",xml_declaration=True)
print("Cadence UI rebuilt with dedicated destinations and contextual Usage Access / Accessibility permission setup; no Groups feature.")


# ---------------------------------------------------------------------------
# Cadence V4 enforcement engine (user-approved Accessibility + Usage access)
# ---------------------------------------------------------------------------
(PKG / "CadenceEnforcement.java").write_text(r'''package com.jeedaily.v3;

import android.app.AppOpsManager;
import android.app.usage.UsageStats;
import android.app.usage.UsageStatsManager;
import android.content.Context;
import android.os.Build;
import java.util.Calendar;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

final class CadenceEnforcement {
    private static final String PREFS = "cadence_v4";
    private CadenceEnforcement() {}
    private static android.content.SharedPreferences prefs(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }
    static Set<String> selectedPackages(Context c) {
        return new HashSet<>(prefs(c).getStringSet("blocked_packages", new HashSet<String>()));
    }
    static void saveSelectedPackages(Context c, Set<String> packages) {
        prefs(c).edit().putStringSet("blocked_packages", new HashSet<>(packages)).apply();
    }
    static boolean isBlockingEnabled(Context c) {
        return prefs(c).getBoolean("blocking_enabled", false);
    }
    static void setBlockingEnabled(Context c, boolean enabled) {
        prefs(c).edit().putBoolean("blocking_enabled", enabled).apply();
    }
    static boolean hasUsageAccess(Context c) {
        try {
            AppOpsManager a=(AppOpsManager)c.getSystemService(Context.APP_OPS_SERVICE);
            int mode;
            if(Build.VERSION.SDK_INT>=29) mode=a.unsafeCheckOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),c.getPackageName());
            else mode=a.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),c.getPackageName());
            return mode==AppOpsManager.MODE_ALLOWED;
        } catch(Exception e) { return false; }
    }
    static long youtubeUsageMinutes(Context c) {
        if(!hasUsageAccess(c)) return 0;
        try {
            Calendar day=Calendar.getInstance();
            day.set(Calendar.HOUR_OF_DAY,0); day.set(Calendar.MINUTE,0);
            day.set(Calendar.SECOND,0); day.set(Calendar.MILLISECOND,0);
            UsageStatsManager manager=(UsageStatsManager)c.getSystemService(Context.USAGE_STATS_SERVICE);
            Map<String,UsageStats> stats=manager.queryAndAggregateUsageStats(day.getTimeInMillis(),System.currentTimeMillis());
            UsageStats youtube=stats.get("com.google.android.youtube");
            return youtube==null?0:youtube.getTotalTimeInForeground()/60000L;
        } catch(Exception e) { return 0; }
    }
    static boolean shouldBlock(Context c, String packageName) {
        if(packageName==null || packageName.equals(c.getPackageName())) return false;
        // A timed Focus session automatically enforces the user's selected focus apps.
        if((CadenceStore.focusActive(c) || isBlockingEnabled(c)) && selectedPackages(c).contains(packageName)) return true;
        return packageName.equals("com.google.android.youtube")
            && hasUsageAccess(c)
            && youtubeUsageMinutes(c)>=CadenceStore.limitMinutes(c);
    }
}
''', encoding="utf-8")

(PKG / "CadenceBlockedActivity.java").write_text(r'''package com.jeedaily.v3;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

public class CadenceBlockedActivity extends Activity {
    private int dp(float v) { return (int)(v*getResources().getDisplayMetrics().density+0.5f); }
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(8,9,10));
        getWindow().setNavigationBarColor(Color.BLACK);
        String app=getIntent().getStringExtra("blocked_app");
        LinearLayout root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(dp(28),dp(28),dp(28),dp(28));
        root.setBackgroundColor(Color.rgb(8,9,10));
        TextView brand=new TextView(this); brand.setText("CADENCE"); brand.setTextColor(Color.rgb(167,139,250)); brand.setTextSize(12); brand.setTypeface(Typeface.DEFAULT,Typeface.BOLD);
        brand.setGravity(Gravity.CENTER);
        root.addView(brand);
        TextView title=new TextView(this); title.setText("This app is blocked"); title.setTextColor(Color.WHITE); title.setTextSize(27); title.setTypeface(Typeface.DEFAULT,Typeface.BOLD); title.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams tp=new LinearLayout.LayoutParams(-1,-2); tp.topMargin=dp(18); root.addView(title,tp);
        TextView detail=new TextView(this);
        detail.setText("Your Cadence restriction is active. The selected app"+(app==null?"":" ("+app+")")+" is unavailable during this block.");
        detail.setTextColor(Color.rgb(160,162,162)); detail.setTextSize(14); detail.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams dp=new LinearLayout.LayoutParams(-1,-2); dp.topMargin=dp(12); root.addView(detail,dp);
        Button home=new Button(this); home.setText("Return to home screen"); home.setAllCaps(false); home.setTextColor(Color.BLACK);
        GradientDrawable bg=new GradientDrawable(); bg.setColor(Color.rgb(167,139,250)); bg.setCornerRadius(dp(28)); home.setBackground(bg);
        LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(-1,dp(54)); bp.topMargin=dp(30); root.addView(home,bp);
        home.setOnClickListener(v->{
            Intent i=new Intent(Intent.ACTION_MAIN); i.addCategory(Intent.CATEGORY_HOME);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(i); finish();
        });
        setContentView(root);
    }
    @Override public void onBackPressed() {
        Intent i=new Intent(Intent.ACTION_MAIN); i.addCategory(Intent.CATEGORY_HOME);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(i); finish();
    }
}
''', encoding="utf-8")

(PKG / "CadenceAccessibilityService.java").write_text(r'''package com.jeedaily.v3;

import android.accessibilityservice.AccessibilityService;
import android.content.Intent;
import android.view.accessibility.AccessibilityEvent;

public class CadenceAccessibilityService extends AccessibilityService {
    private String lastBlockedPackage = "";
    private long lastLaunchAt = 0L;

    @Override public void onAccessibilityEvent(AccessibilityEvent event) {
        if (event == null || event.getPackageName() == null) return;
        String foreground = event.getPackageName().toString();
        getSharedPreferences("cadence_v4", MODE_PRIVATE).edit()
            .putString("last_foreground_package", foreground)
            .putLong("last_foreground_seen_at", System.currentTimeMillis())
            .apply();

        if (!CadenceEnforcement.shouldBlock(this, foreground)) return;
        long now = System.currentTimeMillis();
        if (foreground.equals(lastBlockedPackage) && now-lastLaunchAt < 1200L) return;
        lastBlockedPackage = foreground;
        lastLaunchAt = now;
        try {
            Intent block = new Intent(this, CadenceBlockedActivity.class);
            block.putExtra("blocked_app", foreground);
            block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
            startActivity(block);
        } catch (Exception ignored) { }
    }
    @Override public void onInterrupt() { }
}
''', encoding="utf-8")

# Register the restriction screen and launcher-app visibility query.
tree = ET.parse(manifest)
root = tree.getroot()
app = root.find("application")
queries = root.find("queries")
if queries is None:
    queries = ET.Element("queries")
    root.insert(list(root).index(app), queries)
if not any(q.tag == "intent" for q in queries.findall("intent")):
    intent = ET.SubElement(queries, "intent")
    ET.SubElement(intent, "action", {ANDROID+"name":"android.intent.action.MAIN"})
    ET.SubElement(intent, "category", {ANDROID+"name":"android.intent.category.LAUNCHER"})
if not any(x.get(ANDROID+"name")==".CadenceBlockedActivity" for x in app.findall("activity")):
    ET.SubElement(app,"activity",{
        ANDROID+"name":".CadenceBlockedActivity",
        ANDROID+"exported":"false",
        ANDROID+"excludeFromRecents":"true",
        ANDROID+"launchMode":"singleTop"
    })
tree.write(manifest,encoding="utf-8",xml_declaration=True)

# Extend the existing dedicated Blocks destination and add an app-selection page.
activity_file = PKG / "CadenceActivity.java"
src = activity_file.read_text(encoding="utf-8")
src = src.replace('else if(target.equals("shorts")) renderShorts();',
                  'else if(target.equals("shorts")) renderShorts();\n        else if(target.equals("apps")) renderApps();')
start = src.index('    private void renderBlocks() {')
end = src.index('    private void renderFocusSettings()', start)
src = src[:start] + r'''    private void renderBlocks() {
        header("Blocks","Set restrictions that are enforced on this device.");
        content.addView(section("APP RESTRICTIONS"),m(-1,-2,0,0,0,10));
        content.addView(navCard("Choose apps","Select apps that Cadence should block",()->show("apps")));
        int count=CadenceEnforcement.selectedPackages(this).size();
        boolean active=CadenceEnforcement.isBlockingEnabled(this);
        content.addView(settingInfo("App blocking",count+" apps selected. Accessibility service is "+(hasAccessibilityAccess()?"enabled.":"not enabled."),active?"Blocking session active":"Blocking session stopped"));
        Button toggle=button(active?"Stop blocking":"Start blocking");
        toggle.setOnClickListener(v->{
            if(active) { CadenceEnforcement.setBlockingEnabled(this,false); show("blocks"); return; }
            if(!hasAccessibilityAccess()) { show("permissions"); return; }
            if(count==0) { show("apps"); return; }
            CadenceEnforcement.setBlockingEnabled(this,true); show("blocks");
        });
        content.addView(toggle,m(-1,dp(54),0,12,0,18));
        content.addView(section("DAILY LIMITS"),m(-1,-2,0,10,0,10));
        content.addView(navCard("YouTube","Daily allowance · "+CadenceStore.limitMinutes(this)+" min · Used "+CadenceEnforcement.youtubeUsageMinutes(this)+" min",()->show("limit")));
        content.addView(navCard("Permissions & special access","Usage Access + Accessibility",()->show("permissions")));
        content.addView(section("CONTENT CONTROLS"),m(-1,-2,0,22,0,10));
        content.addView(navCard("YouTube Shorts","Separate Shorts restriction from regular videos",()->show("shorts")));
        content.addView(note("Selected-app blocking requires Accessibility access. YouTube's daily limit also requires Usage Access. Android may delay or restrict background launches on some devices; verify enforcement on this phone."));
    }
    private void renderApps() {
        header("Choose apps","Select what Cadence should restrict during a focus session.");
        java.util.Set<String> selected=CadenceEnforcement.selectedPackages(this);
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        android.content.pm.PackageManager pm=getPackageManager();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)){if(info.packageName.equals(getPackageName()))continue;if(pm.getLaunchIntentForPackage(info.packageName)!=null)apps.add(info);}
        java.util.Collections.sort(apps,(a,b)->pm.getApplicationLabel(a).toString().compareToIgnoreCase(pm.getApplicationLabel(b).toString()));
        LinearLayout summary=card();summary.setOrientation(LinearLayout.HORIZONTAL);summary.setGravity(Gravity.CENTER_VERTICAL);
        summary.addView(txt("SELECTED APPS",10,MUTED,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView count=txt(selected.size()+" selected",15,GREEN,true);summary.addView(count);content.addView(summary,m(-1,dp(54),0,0,0,12));
        EditText search=edit("Search installed apps");content.addView(search,m(-1,dp(52),0,0,0,12));
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);content.addView(list,m(-1,-2,0,0,0,8));
        java.util.ArrayList<android.widget.CheckBox> checks=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:apps){
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(10),dp(5),dp(10),dp(5));row.setBackground(bg(PANEL,14));
            ImageView icon=new ImageView(this);try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
            row.addView(icon,m(dp(38),dp(38),0,0,12,0));
            LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
            String label=pm.getApplicationLabel(info).toString();labels.addView(txt(label,14,WHITE,true));labels.addView(txt(info.packageName,9,MUTED,false),m(-1,-2,0,2,0,0));
            row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
            android.widget.CheckBox check=new android.widget.CheckBox(this);check.setButtonTintList(android.content.res.ColorStateList.valueOf(GREEN));check.setChecked(selected.contains(info.packageName));check.setTag(info.packageName);
            row.addView(check,m(dp(42),dp(48),4,0,0,0));row.setOnClickListener(v->check.setChecked(!check.isChecked()));
            list.addView(row,m(-1,dp(60),0,0,0,6));checks.add(check);row.setTag((label+" "+info.packageName).toLowerCase(java.util.Locale.ROOT));
        }
        search.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence c,int st,int n,int after){}
            public void onTextChanged(CharSequence c,int st,int before,int countText){String q=c.toString().trim().toLowerCase(java.util.Locale.ROOT);for(int i=0;i<list.getChildCount();i++){View row=list.getChildAt(i);row.setVisibility(((String)row.getTag()).contains(q)?View.VISIBLE:View.GONE);}}
            public void afterTextChanged(android.text.Editable e){}
        });
        Button save=button("Save  ·  "+selected.size()+" selected");
        for(android.widget.CheckBox cb:checks)cb.setOnCheckedChangeListener((v,checked)->{int n=0;for(android.widget.CheckBox item:checks)if(item.isChecked())n++;count.setText(n+" selected");save.setText("Save  ·  "+n+" selected");});
        content.addView(save,m(-1,dp(56),0,12,0,8));
        save.setOnClickListener(v->{java.util.HashSet<String> chosen=new java.util.HashSet<>();for(android.widget.CheckBox cb:checks)if(cb.isChecked())chosen.add((String)cb.getTag());CadenceEnforcement.saveSelectedPackages(this,chosen);show("blocks");});
        content.addView(note("✓ Icons and names come from Android's installed-app list. Selected apps are restricted only while a focus session or blocking rule is active."),m(-1,-2,0,8,0,8));
        content.addView(backButton("Back to Blocks","blocks"));
    }
''' + src[end:]
activity_file.write_text(src,encoding="utf-8")
print("Cadence V4 enforcement engine added: selectable app rules, persistent block-session state, Accessibility-triggered restriction screen, and Usage Access-based YouTube daily-limit enforcement.")


# ---------------------------------------------------------------------------
# Focus Environment: selectable visual themes, custom wallpaper, ambient audio
# ---------------------------------------------------------------------------
focus_java = PKG / "CadenceActivity.java"
focus_src = focus_java.read_text(encoding="utf-8")
focus_src = focus_src.replace('else if(target.equals("focus_settings")) renderFocusSettings();',
    'else if(target.equals("focus_settings")) renderFocusSettings();\n        else if(target.equals("focus_environment")) renderFocusEnvironment();')
focus_src = focus_src.replace('        setContentView(shell);\n        if(target.equals("focus")) renderFocus();',
    '        setContentView(shell);\n        if(target.equals("focus")) { applyFocusBackground(); renderFocus(); }')
focus_src = focus_src.replace('        content.addView(screen,m(-1,-2,0,0,0,14));',
    '        content.addView(screen,m(-1,-2,0,0,0,14));\n        content.addView(navCard("Focus environment","✦  Backgrounds · Music · Ambient sounds",()->show("focus_environment")),m(-1,-2,0,0,0,14));')
# Add dedicated environment screen before renderFocusSettings.
anchor = '    private void renderFocusSettings() {'
method = r'''    private void renderFocusEnvironment() {
        header("Focus environment","Set the atmosphere for your next deep-work session.");
        content.addView(section("✦  BACKGROUND"),m(-1,-2,0,0,0,10));
        String[] themes={"Midnight violet","Deep ocean","Forest dusk","Warm desk","Minimal charcoal"};
        String current=getSharedPreferences("cadence_v4",MODE_PRIVATE).getString("focus_theme","Midnight violet");
        content.addView(navCard("Choose a visual theme","Current · "+current,()->new android.app.AlertDialog.Builder(this).setTitle("Focus background").setItems(themes,(d,w)->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_theme",themes[w]).remove("focus_wallpaper").apply();show("focus_environment");}).show()));
        content.addView(navCard("Use your own wallpaper","Choose an image from your phone",()->{Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);pick.addCategory(Intent.CATEGORY_OPENABLE);pick.setType("image/*");startActivityForResult(pick,4101);}));
        content.addView(section("♫  MUSIC & AMBIENCE"),m(-1,-2,0,22,0,10));
        String sound=getSharedPreferences("cadence_v4",MODE_PRIVATE).getString("focus_sound","Off");
        content.addView(navCard("Sound selection","Current · "+sound,()->{
            String[] sounds={"Off","Rain ambience","White noise","Brown noise","Choose audio from device"};
            new android.app.AlertDialog.Builder(this).setTitle("Focus sound").setItems(sounds,(d,w)->{
                if(w==4){Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);pick.addCategory(Intent.CATEGORY_OPENABLE);pick.setType("audio/*");startActivityForResult(pick,4102);return;}
                String selected=sounds[w];getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_sound",selected).remove("focus_audio_uri").apply();
                if(w==0)CadenceFocusAudio.stop();else CadenceFocusAudio.playAmbience(this,w==1?"rain":w==2?"white":"brown");
                show("focus_environment");
            }).show();
        }));
        content.addView(note("Backgrounds and sound are optional and independent of the focus timer. Your selections are saved. Device audio files stay on your phone; Cadence does not upload them."));
        content.addView(backButton("Back to Focus","focus"));
    }
    private void applyFocusBackground() {
        try {
            android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String uri=p.getString("focus_wallpaper",null);
            if(uri!=null) {
                java.io.InputStream in=getContentResolver().openInputStream(android.net.Uri.parse(uri));
                android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeStream(in);
                if(in!=null)in.close();
                if(bitmap!=null){shell.setBackground(new android.graphics.drawable.BitmapDrawable(getResources(),bitmap));return;}
            }
            String theme=p.getString("focus_theme","Midnight violet");
            int a=0xff10101b,b=0xff08090a;
            if("Deep ocean".equals(theme)){a=0xff102b3a;b=0xff080d16;}
            else if("Forest dusk".equals(theme)){a=0xff18332b;b=0xff090f0d;}
            else if("Warm desk".equals(theme)){a=0xff38271f;b=0xff100d0b;}
            else if("Minimal charcoal".equals(theme)){a=0xff252629;b=0xff08090a;}
            else {a=0xff28203c;b=0xff08090a;}
            android.graphics.drawable.GradientDrawable gradient=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{a,b});
            shell.setBackground(gradient);
        } catch(Exception ignored) {}
    }
    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(resultCode!=RESULT_OK || data==null || data.getData()==null)return;
        android.net.Uri uri=data.getData();
        try { getContentResolver().takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch(Exception ignored) {}
        if(requestCode==4101) {
            getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_wallpaper",uri.toString()).apply();
            show("focus_environment");
        } else if(requestCode==4102) {
            getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_sound","Your audio").putString("focus_audio_uri",uri.toString()).apply();
            CadenceFocusAudio.playFile(this,uri);
            show("focus_environment");
        }
    }
'''
if anchor not in focus_src: raise RuntimeError("Focus settings insertion point missing")
focus_src = focus_src.replace(anchor,method+anchor);
focus_java.write_text(focus_src,encoding="utf-8");

(PKG / "CadenceFocusAudio.java").write_text(r'''package com.jeedaily.v3;

import android.content.Context;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.media.MediaPlayer;
import android.net.Uri;
import java.util.Random;

final class CadenceFocusAudio {
    private static AudioTrack track;
    private static Thread worker;
    private static volatile boolean running;
    private static MediaPlayer player;
    private CadenceFocusAudio() {}

    static synchronized void stop() {
        running=false;
        if(worker!=null){worker.interrupt();worker=null;}
        if(track!=null){try{track.pause();track.flush();track.release();}catch(Exception ignored){}track=null;}
        if(player!=null){try{player.stop();}catch(Exception ignored){}try{player.release();}catch(Exception ignored){}player=null;}
    }
    static synchronized void playFile(Context context,Uri uri) {
        stop();
        try {
            player=new MediaPlayer();
            player.setAudioStreamType(AudioManager.STREAM_MUSIC);
            player.setDataSource(context,uri);
            player.setOnPreparedListener(mp->{mp.setLooping(true);mp.start();});
            player.prepareAsync();
        } catch(Exception e){stop();}
    }
    static synchronized void playAmbience(Context context,String type) {
        stop();
        final int rate=22050;
        int min=AudioTrack.getMinBufferSize(rate,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT);
        if(min<=0)return;
        try {
            track=new AudioTrack(AudioManager.STREAM_MUSIC,rate,AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT,Math.max(min,rate/2),AudioTrack.MODE_STREAM);
            final AudioTrack output=track;
            output.play();running=true;
            worker=new Thread(()->{
                short[] samples=new short[2048];Random random=new Random();
                double brown=0,pink=0;
                while(running && !Thread.currentThread().isInterrupted()) {
                    for(int i=0;i<samples.length;i++){
                        double white=random.nextDouble()*2.0-1.0;
                        double value=white;
                        if("brown".equals(type)){brown=(brown+0.02*white)/1.02;value=brown*3.5;}
                        else if("rain".equals(type)){pink=0.985*pink+0.12*white;value=pink*2.0; if(random.nextDouble()<0.003)value+=white*0.7;}
                        samples[i]=(short)Math.max(-32767,Math.min(32767,(int)(value*4200)));
                    }
                    try{output.write(samples,0,samples.length);}catch(Exception e){break;}
                }
            },"CadenceFocusAmbience");
            worker.setDaemon(true);worker.start();
        } catch(Exception e){stop();}
    }
}
''',encoding="utf-8");
