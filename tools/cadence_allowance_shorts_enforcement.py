from pathlib import Path
import re

PKG=Path("app/src/main/java/com/jeedaily/v3")

def replace_method(path, start, end, replacement):
    s=path.read_text(encoding="utf-8")
    a=s.find(start)
    if a<0: raise SystemExit("Missing method start: "+start)
    b=s.find(end,a+len(start))
    if b<0: raise SystemExit("Missing method end: "+end)
    path.write_text(s[:a]+replacement+"\n\n"+s[b:],encoding="utf-8")

# Persist whether the user explicitly enabled the YouTube allowance.
store=PKG/"CadenceStore.java"
s=store.read_text(encoding="utf-8")
old='''    static int limitMinutes(Context c) { return p(c).getInt("youtube_limit_minutes", 240); }
    static void setLimitMinutes(Context c, int v) { p(c).edit().putInt("youtube_limit_minutes", Math.max(1, Math.min(v, 1440))).apply(); }'''
new='''    static int limitMinutes(Context c) { return p(c).getInt("youtube_limit_minutes", 240); }
    static boolean youtubeLimitEnabled(Context c) { SharedPreferences q=p(c); return q.getBoolean("youtube_allowance_enabled",q.contains("youtube_limit_minutes")); }
    static void setYoutubeLimitEnabled(Context c,boolean enabled) { p(c).edit().putBoolean("youtube_allowance_enabled",enabled).apply(); }
    static void setLimitMinutes(Context c, int v) { p(c).edit().putInt("youtube_limit_minutes", Math.max(1, Math.min(v, 1440))).putBoolean("youtube_allowance_enabled",true).apply(); }'''
if old not in s: raise SystemExit("CadenceStore limit methods not found")
store.write_text(s.replace(old,new,1),encoding="utf-8")

# One shared enforcement decision for app blocks, daily allowance and Shorts-only blocking.
(PKG/"CadenceEnforcement.java").write_text(r'''package com.jeedaily.v3;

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
    static final String YOUTUBE="com.google.android.youtube";
    private static final String PREFS="cadence_v4";
    private CadenceEnforcement(){}
    private static android.content.SharedPreferences prefs(Context c){return c.getSharedPreferences(PREFS,Context.MODE_PRIVATE);}

    static Set<String> selectedPackages(Context c){
        android.content.SharedPreferences p=prefs(c);
        Set<String> saved=new HashSet<>(p.getStringSet("blocked_packages",new HashSet<String>()));
        if(!p.getBoolean("youtube_selection_opt_in_v1",false)){
            saved.remove(YOUTUBE);
            p.edit().putStringSet("blocked_packages",new HashSet<>(saved)).putBoolean("youtube_selection_opt_in_v1",true).apply();
        }
        return saved;
    }
    static void saveSelectedPackages(Context c,Set<String> packages){prefs(c).edit().putStringSet("blocked_packages",new HashSet<>(packages)).apply();}
    static boolean isBlockingEnabled(Context c){return prefs(c).getBoolean("blocking_enabled",false);}
    static void setBlockingEnabled(Context c,boolean enabled){prefs(c).edit().putBoolean("blocking_enabled",enabled).apply();}

    static boolean hasUsageAccess(Context c){
        try{
            AppOpsManager a=(AppOpsManager)c.getSystemService(Context.APP_OPS_SERVICE);
            int mode=Build.VERSION.SDK_INT>=29
                ?a.unsafeCheckOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),c.getPackageName())
                :a.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),c.getPackageName());
            return mode==AppOpsManager.MODE_ALLOWED;
        }catch(Exception e){return false;}
    }

    static long youtubeUsageMillis(Context c){
        if(!hasUsageAccess(c))return 0L;
        Calendar day=Calendar.getInstance();
        day.set(Calendar.HOUR_OF_DAY,0);day.set(Calendar.MINUTE,0);day.set(Calendar.SECOND,0);day.set(Calendar.MILLISECOND,0);
        long from=day.getTimeInMillis(),now=System.currentTimeMillis(),aggregate=0L,eventTotal=0L;
        try{
            UsageStatsManager manager=(UsageStatsManager)c.getSystemService(Context.USAGE_STATS_SERVICE);
            Map<String,UsageStats> stats=manager.queryAndAggregateUsageStats(from,now);
            UsageStats youtube=stats==null?null:stats.get(YOUTUBE);
            if(youtube!=null)aggregate=Math.max(0L,youtube.getTotalTimeInForeground());
            android.app.usage.UsageEvents events=manager.queryEvents(from,now);
            if(events!=null){
                long open=-1L;
                android.app.usage.UsageEvents.Event event=new android.app.usage.UsageEvents.Event();
                while(events.hasNextEvent()){
                    events.getNextEvent(event);
                    if(!YOUTUBE.equals(event.getPackageName()))continue;
                    int type=event.getEventType();long stamp=event.getTimeStamp();
                    if(type==android.app.usage.UsageEvents.Event.MOVE_TO_FOREGROUND
                        ||(Build.VERSION.SDK_INT>=29&&type==android.app.usage.UsageEvents.Event.ACTIVITY_RESUMED)){
                        if(open<0)open=Math.max(from,stamp);
                    }else if(type==android.app.usage.UsageEvents.Event.MOVE_TO_BACKGROUND
                        ||(Build.VERSION.SDK_INT>=29&&type==android.app.usage.UsageEvents.Event.ACTIVITY_PAUSED)){
                        if(open>=0&&stamp>open)eventTotal+=stamp-open;
                        open=-1L;
                    }
                }
                if(open>=0&&now>open)eventTotal+=now-open;
            }
        }catch(Exception ignored){}
        return Math.max(aggregate,eventTotal);
    }
    static long youtubeUsageMinutes(Context c){return youtubeUsageMillis(c)/60000L;}

    static String blockingReason(Context c,String packageName,boolean shortsVisible){
        if(packageName==null||packageName.equals(c.getPackageName()))return null;
        if(YOUTUBE.equals(packageName)){
            if(shortsVisible&&prefs(c).getBoolean("youtube_shorts_enabled",false))return "youtube_shorts";
            if(CadenceStore.youtubeLimitEnabled(c)&&hasUsageAccess(c)
                &&youtubeUsageMillis(c)>=CadenceStore.limitMinutes(c)*60000L)return "daily_allowance";
        }
        boolean selected=selectedPackages(c).contains(packageName);
        if(selected&&(CadenceStore.focusActive(c)||isBlockingEnabled(c)))return "selected_app";
        return null;
    }
    static boolean shouldBlock(Context c,String packageName){return blockingReason(c,packageName,false)!=null;}
}
''',encoding="utf-8")

# Accessibility service: detect foreground transitions, periodically enforce the allowance,
# and inspect YouTube's actual Shorts player identifiers without blocking regular YouTube.
(PKG/"CadenceAccessibilityService.java").write_text(r'''package com.jeedaily.v3;

import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.AccessibilityServiceInfo;
import android.content.Intent;
import android.os.Handler;
import android.os.Looper;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import java.util.ArrayDeque;

public class CadenceAccessibilityService extends AccessibilityService {
    private static final String YOUTUBE=CadenceEnforcement.YOUTUBE;
    private final Handler handler=new Handler(Looper.getMainLooper());
    private String foregroundPackage="";
    private String lastBlockedPackage="";
    private String lastBlockedReason="";
    private long lastLaunchAt=0L;

    private final Runnable youtubeTicker=new Runnable(){
        @Override public void run(){
            if(YOUTUBE.equals(foregroundPackage)){
                evaluate(YOUTUBE);
                handler.postDelayed(this,10000L);
            }
        }
    };

    @Override protected void onServiceConnected(){
        super.onServiceConnected();
        try{
            AccessibilityServiceInfo info=getServiceInfo();
            if(info!=null){
                info.eventTypes=AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED
                    |AccessibilityEvent.TYPE_WINDOWS_CHANGED
                    |AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED
                    |AccessibilityEvent.TYPE_VIEW_SCROLLED;
                info.flags|=AccessibilityServiceInfo.FLAG_REPORT_VIEW_IDS
                    |AccessibilityServiceInfo.FLAG_RETRIEVE_INTERACTIVE_WINDOWS;
                info.notificationTimeout=100;
                setServiceInfo(info);
            }
        }catch(Exception ignored){}
    }

    @Override public void onAccessibilityEvent(AccessibilityEvent event){
        if(event==null||event.getPackageName()==null)return;
        String pkg=event.getPackageName().toString();
        foregroundPackage=pkg;
        getSharedPreferences("cadence_v4",MODE_PRIVATE).edit()
            .putString("last_foreground_package",pkg)
            .putLong("last_foreground_seen_at",System.currentTimeMillis()).apply();

        if(YOUTUBE.equals(pkg)){
            handler.removeCallbacks(youtubeTicker);
            handler.postDelayed(()->evaluate(YOUTUBE),250L);
            handler.postDelayed(youtubeTicker,10000L);
        }else{
            handler.removeCallbacks(youtubeTicker);
            if(!pkg.equals(getPackageName()))evaluate(pkg);
        }
    }

    private void evaluate(String pkg){
        if(pkg==null||!pkg.equals(foregroundPackage))return;
        boolean shorts=YOUTUBE.equals(pkg)&&isShortsPlayerVisible();
        String reason=CadenceEnforcement.blockingReason(this,pkg,shorts);
        if(reason==null)return;
        long now=System.currentTimeMillis();
        if(pkg.equals(lastBlockedPackage)&&reason.equals(lastBlockedReason)&&now-lastLaunchAt<1800L)return;
        lastBlockedPackage=pkg;lastBlockedReason=reason;lastLaunchAt=now;
        try{
            Intent block=new Intent(this,CadenceBlockedActivity.class);
            block.putExtra("blocked_app",pkg);
            block.putExtra("blocked_reason",reason);
            block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
            startActivity(block);
        }catch(Exception ignored){}
    }

    private boolean isShortsPlayerVisible(){
        AccessibilityNodeInfo root=null;
        try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return false;
        ArrayDeque<AccessibilityNodeInfo> queue=new ArrayDeque<>();
        queue.add(root);
        int visited=0;
        while(!queue.isEmpty()&&visited++<900){
            AccessibilityNodeInfo node=queue.removeFirst();
            try{
                String id=node.getViewIdResourceName();
                if(id!=null){
                    String v=id.toLowerCase(java.util.Locale.ROOT);
                    if(v.contains("reel_watch_fragment_root")
                        ||v.contains("reel_recycler")
                        ||v.contains("reel_progress_bar")
                        ||(v.contains("reel")&&(v.contains("player")||v.contains("watch")||v.contains("recycler")))){
                        return true;
                    }
                }
                for(int i=0;i<node.getChildCount();i++){
                    AccessibilityNodeInfo child=node.getChild(i);
                    if(child!=null)queue.addLast(child);
                }
            }catch(Exception ignored){}
        }
        return false;
    }

    @Override public void onInterrupt(){
        handler.removeCallbacks(youtubeTicker);
    }
    @Override public void onDestroy(){
        handler.removeCallbacksAndMessages(null);
        super.onDestroy();
    }
}
''',encoding="utf-8")

# Make the Accessibility service expose view IDs and scrolling/content events needed by Shorts detection.
xml=Path("app/src/main/res/xml/cadence_accessibility_service.xml")
xml.write_text('''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowsChanged|typeWindowContentChanged|typeViewScrolled"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:accessibilityFlags="flagReportViewIds|flagRetrieveInteractiveWindows"
    android:notificationTimeout="100"
    android:canRetrieveWindowContent="true"
    android:description="@string/cadence_accessibility_description" />
''',encoding="utf-8")

# Daily allowance UI: report YouTube-only usage, save/enable the rule, and allow disabling it.
activity=PKG/"CadenceActivity.java"
replace_method(activity,"    private void renderLimit() {","    private void renderPermissions() {",r'''    private void renderLimit() {
        header("YouTube limit","Set a daily allowance for YouTube without blocking regular use before the limit.");
        LinearLayout box=card();
        box.addView(txt("DAILY ALLOWANCE",10,MUTED,true));
        int currentHours=Math.max(1,Math.min(4,CadenceStore.limitMinutes(this)/60));
        final int[] selectedHours={currentHours};
        TextView chosen=optionRow("Daily YouTube allowance",currentHours+" h");
        chosen.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Choose daily allowance").setItems(new String[]{"1 hour","2 hours","3 hours","4 hours"},(d,w)->{selectedHours[0]=w+1;chosen.setText("Daily YouTube allowance                         "+selectedHours[0]+" h   ›");}).show());
        box.addView(chosen,m(-1,dp(58),0,10,0,10));
        long used=CadenceEnforcement.youtubeUsageMillis(this);
        box.addView(txt("YouTube used today: "+formatDuration(used),13,MUTED,false));
        box.addView(txt(CadenceStore.youtubeLimitEnabled(this)?"ALLOWANCE ENFORCEMENT · ON":"ALLOWANCE ENFORCEMENT · OFF",9,CadenceStore.youtubeLimitEnabled(this)?0xff9bdfad:MUTED,true),m(-1,-2,0,7,0,0));
        Button save=button("Save and enable allowance");
        save.setOnClickListener(v->{CadenceStore.setLimitMinutes(this,selectedHours[0]*60);show("blocks");});
        box.addView(save,m(-1,dp(50),0,12,0,0));
        if(CadenceStore.youtubeLimitEnabled(this)){
            Button disable=button("Disable daily allowance");
            disable.setBackground(bg(PANEL2,16));disable.setTextColor(WHITE);
            disable.setOnClickListener(v->{CadenceStore.setYoutubeLimitEnabled(this,false);show("limit");});
            box.addView(disable,m(-1,dp(46),0,8,0,0));
        }
        content.addView(box);
        if(!hasUsageAccess()){
            content.addView(note("Usage Access is required to measure YouTube time and enforce this allowance. Grant it below; the saved rule will then be enforced."),m(-1,-2,0,10,0,8));
            Button grant=button("Grant Usage Access");
            grant.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
            content.addView(grant,m(-1,dp(48),0,0,0,8));
        }else{
            content.addView(note("When YouTube reaches the saved limit, Cadence blocks YouTube until the next local day. This rule works independently of the general app-blocking switch."),m(-1,-2,0,10,0,8));
        }
        content.addView(backButton("Back to Blocks","blocks"));
    }''')

# Shorts UI: explicit opt-in toggle. The regular YouTube app remains available.
replace_method(activity,"    private void renderShorts() {","    private View settingInfo(",r'''    private void renderShorts() {
        header("YouTube Shorts","Restrict the Shorts player while keeping regular YouTube videos accessible.");
        LinearLayout box=card();
        box.addView(txt("SHORTS-ONLY RESTRICTION",10,MUTED,true));
        box.addView(txt("Cadence checks YouTube's accessibility view identifiers for the Shorts player. It does not select or block the whole YouTube app for this rule.",12,WHITE,false),m(-1,-2,0,8,0,12));
        android.widget.Switch toggle=new android.widget.Switch(this);
        toggle.setText("Block YouTube Shorts");
        toggle.setTextColor(WHITE);
        toggle.setTextSize(14);
        toggle.setChecked(getSharedPreferences("cadence_v4",MODE_PRIVATE).getBoolean("youtube_shorts_enabled",false));
        toggle.setOnCheckedChangeListener((button,enabled)->getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putBoolean("youtube_shorts_enabled",enabled).apply());
        box.addView(toggle,m(-1,dp(52),0,0,0,0));
        content.addView(box);
        if(!hasAccessibilityAccess()){
            content.addView(note("Accessibility access is required for Shorts detection. Enable Cadence in Permissions before expecting this rule to work."),m(-1,-2,0,10,0,8));
            Button permissions=button("Open permission setup");
            permissions.setOnClickListener(v->show("permissions"));
            content.addView(permissions,m(-1,dp(48),0,0,0,8));
        }else{
            content.addView(note("Detection depends on YouTube exposing its Shorts player identifiers. YouTube updates can change those identifiers, so test this on your installed YouTube version."),m(-1,-2,0,10,0,8));
        }
        content.addView(backButton("Back to Blocks","blocks"));
    }''')

# Show reason-specific text on the blocking screen.
blocked=PKG/"CadenceBlockedActivity.java"
blocked.write_text(r'''package com.jeedaily.v3;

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
    private int dp(float v){return (int)(v*getResources().getDisplayMetrics().density+0.5f);}
    @Override protected void onCreate(Bundle state){super.onCreate(state);renderBlock();}
    @Override protected void onNewIntent(Intent intent){super.onNewIntent(intent);setIntent(intent);renderBlock();}
    private void renderBlock(){
        getWindow().setStatusBarColor(Color.rgb(8,9,10));
        getWindow().setNavigationBarColor(Color.BLACK);
        String app=getIntent().getStringExtra("blocked_app");
        String reason=getIntent().getStringExtra("blocked_reason");
        String title="This app is blocked";
        String message="Your Cadence restriction is active. The selected app is unavailable right now.";
        if("daily_allowance".equals(reason)){
            title="Daily allowance reached";
            message="You've used today's YouTube allowance. YouTube will be available again after the daily reset.";
        }else if("youtube_shorts".equals(reason)){
            title="Shorts are blocked";
            message="The YouTube Shorts player is restricted. Regular YouTube videos remain available.";
        }else if(app!=null){
            message="Your Cadence restriction is active for "+app+".";
        }
        LinearLayout root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(dp(28),dp(28),dp(28),dp(28));
        root.setBackgroundColor(Color.rgb(8,9,10));
        TextView brand=new TextView(this);brand.setText("CADENCE");brand.setTextColor(Color.rgb(167,139,250));brand.setTextSize(12);brand.setTypeface(Typeface.DEFAULT,Typeface.BOLD);brand.setGravity(Gravity.CENTER);root.addView(brand);
        TextView heading=new TextView(this);heading.setText(title);heading.setTextColor(Color.WHITE);heading.setTextSize(27);heading.setTypeface(Typeface.DEFAULT,Typeface.BOLD);heading.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams hp=new LinearLayout.LayoutParams(-1,-2);hp.topMargin=dp(18);root.addView(heading,hp);
        TextView detail=new TextView(this);detail.setText(message);detail.setTextColor(Color.rgb(160,162,162));detail.setTextSize(14);detail.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams dpv=new LinearLayout.LayoutParams(-1,-2);dpv.topMargin=dp(12);root.addView(detail,dpv);
        Button home=new Button(this);home.setText("Return to home screen");home.setAllCaps(false);home.setTextColor(Color.BLACK);
        GradientDrawable bg=new GradientDrawable();bg.setColor(Color.rgb(167,139,250));bg.setCornerRadius(dp(28));home.setBackground(bg);
        LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(-1,dp(54));bp.topMargin=dp(30);root.addView(home,bp);
        home.setOnClickListener(v->{Intent i=new Intent(Intent.ACTION_MAIN);i.addCategory(Intent.CATEGORY_HOME);i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);startActivity(i);finish();});
        setContentView(root);
    }
    @Override public void onBackPressed(){Intent i=new Intent(Intent.ACTION_MAIN);i.addCategory(Intent.CATEGORY_HOME);i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);startActivity(i);finish();}
}
''',encoding="utf-8")

# Advance the installable build version.
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g,n1=re.subn(r'versionCode\s+\d+','versionCode 24',g,count=1)
g,n2=re.subn(r"versionName\s+'[^']+'","versionName '1.23'",g,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not advance Android version")
gradle.write_text(g,encoding="utf-8")
print("Daily YouTube allowance enforcement and opt-in Shorts detection patch applied.")
