from pathlib import Path

PKG=Path("app/src/main/java/com/jeedaily/v3")
enf=PKG/"CadenceEnforcement.java"
s=enf.read_text(encoding="utf-8")

# Add the per-selected-app allowance API used by Blocks and the managed-device backend.
needle="    static long youtubeUsageMinutes(Context c){return youtubeUsageMillis(c)/60000L;}\n"
extra=r'''    static long usageTodayMs(Context c,String pkg){
        if(!hasUsageAccess(c)||pkg==null)return 0L;
        Calendar day=Calendar.getInstance();
        day.set(Calendar.HOUR_OF_DAY,0);day.set(Calendar.MINUTE,0);day.set(Calendar.SECOND,0);day.set(Calendar.MILLISECOND,0);
        long from=day.getTimeInMillis(),now=System.currentTimeMillis(),aggregate=0L,eventTotal=0L;
        try{
            UsageStatsManager manager=(UsageStatsManager)c.getSystemService(Context.USAGE_STATS_SERVICE);
            Map<String,UsageStats> stats=manager.queryAndAggregateUsageStats(from,now);
            UsageStats item=stats==null?null:stats.get(pkg);
            if(item!=null)aggregate=Math.max(0L,item.getTotalTimeInForeground());
            android.app.usage.UsageEvents events=manager.queryEvents(Math.max(0L,from-86400000L),now);
            if(events!=null){
                long open=-1L;
                android.app.usage.UsageEvents.Event event=new android.app.usage.UsageEvents.Event();
                while(events.hasNextEvent()){
                    events.getNextEvent(event);
                    if(!pkg.equals(event.getPackageName()))continue;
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
    static int dailyLimitMinutes(Context c,String pkg){
        android.content.SharedPreferences p=prefs(c);
        int fallback=YOUTUBE.equals(pkg)&&p.contains("youtube_limit_minutes")?p.getInt("youtube_limit_minutes",60):60;
        return Math.max(5,Math.min(720,p.getInt("daily_limit_"+pkg,fallback)));
    }
    static void setDailyLimitMinutes(Context c,String pkg,int minutes){
        int value=Math.max(5,Math.min(720,minutes));
        android.content.SharedPreferences.Editor e=prefs(c).edit().putInt("daily_limit_"+pkg,value);
        if(YOUTUBE.equals(pkg))e.putInt("youtube_limit_minutes",value).putBoolean("youtube_allowance_enabled",true);
        e.apply();
        CadenceDevicePolicy.reconcileSuspensions(c);
    }
    static String formatLimit(int minutes){
        return minutes<60?minutes+"m":(minutes/60)+"h"+(minutes%60==0?"":" "+(minutes%60)+"m");
    }
    static boolean allowanceExceeded(Context c,String pkg){
        return selectedPackages(c).contains(pkg)&&hasUsageAccess(c)
            &&usageTodayMs(c,pkg)>=dailyLimitMinutes(c,pkg)*60000L;
    }
    static boolean isSelectedPackage(Context c,String pkg){return pkg!=null&&selectedPackages(c).contains(pkg);}
    static boolean shouldMonitor(Context c,String pkg){return YOUTUBE.equals(pkg)||isSelectedPackage(c,pkg);}
'''
if needle not in s: raise SystemExit("Allowance insertion anchor missing")
s=s.replace(needle,needle+extra,1)

start=s.index("    static String blockingReason(")
end=s.index("    static boolean shouldBlock(",start)
new=r'''    static String blockingReason(Context c,String packageName,boolean shortsVisible){
        if(packageName==null||packageName.equals(c.getPackageName()))return null;
        if(YOUTUBE.equals(packageName)&&shortsVisible&&prefs(c).getBoolean("youtube_shorts_enabled",false))return "youtube_shorts";
        boolean selected=selectedPackages(c).contains(packageName);
        if(selected&&allowanceExceeded(c,packageName))return "daily_allowance";
        if(selected&&(CadenceStore.focusActive(c)||isBlockingEnabled(c)))return "selected_app";
        return null;
    }
'''
s=s[:start]+new+s[end:]
enf.write_text(s,encoding="utf-8")

# Keep the existing managed-device suspension logic aligned with per-app allowances.
policy=PKG/"CadenceDevicePolicy.java"
p=policy.read_text(encoding="utf-8")
p=p.replace('''  boolean allowanceBlock=CadenceEnforcement.isBlockingEnabled(c);
  Set<String> selected=CadenceEnforcement.selectedPackages(c);
  for(String pkg:selected){if(pkg==null||pkg.equals(c.getPackageName()))continue;
   boolean suspend=focusBlock||(allowanceBlock&&CadenceEnforcement.allowanceExceeded(c,pkg));''','''  Set<String> selected=CadenceEnforcement.selectedPackages(c);
  for(String pkg:selected){if(pkg==null||pkg.equals(c.getPackageName()))continue;
   boolean suspend=focusBlock||CadenceEnforcement.allowanceExceeded(c,pkg);''')
p=p.replace('''boolean limit=selected&&CadenceEnforcement.isBlockingEnabled(c)&&CadenceEnforcement.allowanceExceeded(c,pkg);''','''boolean limit=selected&&CadenceEnforcement.allowanceExceeded(c,pkg);''')
policy.write_text(p,encoding="utf-8")

# Poll any selected app while it remains foreground, not only YouTube.
service=PKG/"CadenceAccessibilityService.java"
s=service.read_text(encoding="utf-8")
s=s.replace('''            if(YOUTUBE.equals(foregroundPackage)){
                evaluate(YOUTUBE);
                handler.postDelayed(this,10000L);
            }''','''            if(CadenceEnforcement.shouldMonitor(CadenceAccessibilityService.this,foregroundPackage)){
                evaluate(foregroundPackage);
                handler.postDelayed(this,10000L);
            }''')
s=s.replace('''        if(YOUTUBE.equals(pkg)){
            handler.removeCallbacks(youtubeTicker);
            handler.postDelayed(()->evaluate(YOUTUBE),250L);
            handler.postDelayed(youtubeTicker,10000L);
        }else{
            handler.removeCallbacks(youtubeTicker);
            if(!pkg.equals(getPackageName()))evaluate(pkg);
        }''','''        if(CadenceEnforcement.shouldMonitor(this,pkg)){
            handler.removeCallbacks(youtubeTicker);
            handler.postDelayed(()->evaluate(pkg),250L);
            handler.postDelayed(youtubeTicker,10000L);
        }else{
            handler.removeCallbacks(youtubeTicker);
            if(!pkg.equals(getPackageName()))evaluate(pkg);
        }''')
service.write_text(s,encoding="utf-8")

# The main Blocks page already routes to these screens; restore the two methods
# that were lost when the Shorts page was replaced.
activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")
marker="    private View settingInfo("
if marker not in s: raise SystemExit("Short-form page insertion anchor missing")
if "private void renderReels()" not in s:
    methods=r'''    private void renderReels() {
        header("Instagram Reels","Instagram feed-level detection is not enabled in this build.");
        content.addView(note("Cadence does not currently claim to identify Reels reliably. If you want Instagram restricted, add Instagram to Choose apps; that applies a whole-app rule."),m(-1,-2,0,0,0,10));
        content.addView(backButton("Back to Blocks","blocks"));
    }
    private void renderOtherShorts() {
        header("Other short-form apps","Choose whole-app restrictions for apps without a verified feed detector.");
        content.addView(note("TikTok, Facebook, Snapchat Spotlight, Moj, Josh and ShareChat can be restricted as whole apps when selected. Cadence does not claim feed-only detection for these services."),m(-1,-2,0,0,0,10));
        content.addView(backButton("Back to Blocks","blocks"));
    }

'''
    s=s.replace(marker,methods+marker,1)
# Ensure the Blocks copy does not overclaim Instagram feed-level detection.
s=s.replace('''addShortAppToggle("Instagram Reels","Feed-only detection where Instagram exposes its Reels selection.","com.instagram.android","instagram_reels_enabled");''','''addShortAppToggle("Instagram","Whole-app restriction · Reels-only detection is not yet verified.","com.instagram.android","short_app_block_com.instagram.android");''')
s=s.replace('''content.addView(note("No app is selected automatically. YouTube Shorts and Instagram Reels use feed-level detection; the other switches block the entire selected app during timed Focus."),m(-1,-2,0,0,0,10));''','''content.addView(note("No app is selected automatically. YouTube Shorts uses feed-level detection; the other switches apply whole-app restrictions."),m(-1,-2,0,0,0,10));''')
activity.write_text(s,encoding="utf-8")
# Keep the legacy YouTube limit page and the per-app allowance on the same stored value.
store=PKG/"CadenceStore.java"
st=store.read_text(encoding="utf-8")
st=st.replace('''static void setLimitMinutes(Context c, int v) { p(c).edit().putInt("youtube_limit_minutes", Math.max(1, Math.min(v, 1440))).putBoolean("youtube_allowance_enabled",true).apply(); }''',
'''static void setLimitMinutes(Context c, int v) { int value=Math.max(1,Math.min(v,1440)); p(c).edit().putInt("youtube_limit_minutes",value).putInt("daily_limit_com.google.android.youtube",value).putBoolean("youtube_allowance_enabled",true).apply(); }''')
store.write_text(st,encoding="utf-8")

# Require the user to select YouTube before its allowance can block the whole app.
activity=PKG/"CadenceActivity.java"
a=activity.read_text(encoding="utf-8")
a=a.replace('''When YouTube reaches the saved limit, Cadence blocks YouTube until the next local day. This rule works independently of the general app-blocking switch.''',
'''Select YouTube in Choose apps for its saved allowance to be enforced. Cadence will block it only after the selected app reaches its limit; YouTube is never selected automatically.''')
# Do not let the dedicated Shorts screen enable a rule without Accessibility.
a=a.replace('''toggle.setOnCheckedChangeListener((button,enabled)->getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putBoolean("youtube_shorts_enabled",enabled).apply());''',
'''toggle.setOnCheckedChangeListener((button,enabled)->{if(enabled&&!hasAccessibilityAccess()){button.setChecked(false);show("permissions");return;}getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putBoolean("youtube_shorts_enabled",enabled).apply();});''')
activity.write_text(a,encoding="utf-8")

# Advance install version after the failed intermediate compile.
import re
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g,n1=re.subn(r'versionCode\s+\d+','versionCode 25',g,count=1)
g,n2=re.subn(r"versionName\s+'[^']+'","versionName '1.24'",g,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not advance Android version to 1.24")
gradle.write_text(g,encoding="utf-8")

print("Per-app allowance enforcement, foreground polling and missing short-form pages restored.")



# Advanced protection repair: inspect all interactive windows and cover selected
# apps in supported split-screen/floating layouts with an Accessibility overlay.
from pathlib import Path
import re
PKG=Path("app/src/main/java/com/jeedaily/v3")
activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")
a=s.index("    private void addAdvancedProtectionTile(")
b=s.index("\n    private void addShortAppToggle(",a)
s=s[:a]+r'''    private void addAdvancedProtectionTile(String title,String detail,String key,boolean ignoredManaged){
        boolean uninstall="advanced_protect_uninstall".equals(key);
        boolean ready=uninstall||hasAccessibilityAccess();
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        android.app.admin.DevicePolicyManager d=(android.app.admin.DevicePolicyManager)getSystemService(DEVICE_POLICY_SERVICE);
        boolean adminActive=false;
        try{adminActive=d!=null&&d.isAdminActive(CadenceDevicePolicy.admin(this));}catch(Exception ignored){}
        boolean enabled=uninstall?adminActive:(ready&&prefs.getBoolean(key,false));
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(12),dp(10),dp(11),dp(10));row.setBackground(bg(0xff211e29,15));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        String shown=uninstall?"Optional Android admin warning before Cadence is deactivated. It cannot prevent uninstall without Device Owner.":detail;
        labels.addView(txt(title,12,WHITE,true));labels.addView(txt(shown,9,MUTED,false),m(-1,-2,0,3,0,3));
        String status=uninstall?(adminActive?"WARNING PROTECTION · ON":"OPTIONAL ADMIN · OFF"):(ready?(enabled?"READY · ON":"READY · OFF"):"ACCESSIBILITY REQUIRED");
        labels.addView(txt(status,8,uninstall?(adminActive?0xff8bd49a:0xffffb36b):(ready?0xff8bd49a:0xffffb36b),true));
        row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch toggle=new android.widget.Switch(this);toggle.setChecked(enabled);toggle.setEnabled(ready);
        toggle.setOnCheckedChangeListener((button,on)->{
            if(uninstall){
                if(on&&d!=null&&!d.isAdminActive(CadenceDevicePolicy.admin(this))){
                    Intent request=new Intent(android.app.admin.DevicePolicyManager.ACTION_ADD_DEVICE_ADMIN);
                    request.putExtra(android.app.admin.DevicePolicyManager.EXTRA_DEVICE_ADMIN,CadenceDevicePolicy.admin(this));
                    request.putExtra(android.app.admin.DevicePolicyManager.EXTRA_ADD_EXPLANATION,"Cadence will show a warning if you try to deactivate its admin protection. This is not a hard uninstall lock; Android still lets you deactivate it.");
                    try{startActivity(request);}catch(Exception e){button.setChecked(false);}
                }else if(!on&&d!=null&&d.isAdminActive(CadenceDevicePolicy.admin(this)))d.removeActiveAdmin(CadenceDevicePolicy.admin(this));
                button.setChecked(false);return;
            }
            prefs.edit().putBoolean(key,on).apply();CadenceUiSounds.play(this,"save");
        });
        row.addView(toggle,m(dp(52),dp(42),4,0,0,0));
        row.setOnClickListener(v->{
            if(uninstall){
                if(adminActive)new android.app.AlertDialog.Builder(this).setTitle("Warning protection is active").setMessage("Cadence warns before its Device Admin is deactivated. It does not prevent uninstall: Android still allows deactivation and removal. A hard uninstall block requires Device Owner, which this setup does not use.").setPositiveButton("OK",null).setNegativeButton("Turn off",(x,w)->{try{d.removeActiveAdmin(CadenceDevicePolicy.admin(this));}catch(Exception ignored){}show("blocks");}).show();
                else toggle.setChecked(true);
                return;
            }
            if(!ready){show("permissions");return;}toggle.setChecked(!toggle.isChecked());
        });
        content.addView(row,m(-1,-2,0,0,0,7));
    }
''' + s[b:]
oldnote="Accessibility can detect and interrupt some selected apps in split-screen or floating-window layouts. Android does not let an ordinary app disable every system window mode. Uninstall blocking is not available with these five permissions."
newnote="Cadence monitors interactive app windows during Focus and places a blocking panel over selected apps detected in split-screen or floating windows. Some Android/OEM window modes may not expose app identities. Optional Device Admin adds a warning before deactivation, but only Device Owner can hard-block uninstall."
if oldnote not in s: raise SystemExit("Advanced protection note anchor missing")
s=s.replace(oldnote,newnote,1)
activity.write_text(s,encoding="utf-8")

service=PKG/"CadenceAccessibilityService.java"
service.write_text(r'''package com.jeedaily.v3;
import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.AccessibilityServiceInfo;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityWindowInfo;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.util.ArrayDeque;
import java.util.List;
import java.util.Set;

public class CadenceAccessibilityService extends AccessibilityService {
    private static final String YOUTUBE=CadenceEnforcement.YOUTUBE;
    private final Handler handler=new Handler(Looper.getMainLooper());
    private String foregroundPackage="",lastBlockedPackage="",lastBlockedReason="",protectionPackage="";
    private long lastLaunchAt=0L;
    private WindowManager wm;
    private android.view.View protectionOverlay;
    private final Rect protectionBounds=new Rect();
    private final Runnable windowTicker=new Runnable(){public void run(){
        inspectAdvancedWindows();
        handler.postDelayed(this,CadenceStore.focusActive(CadenceAccessibilityService.this)?900L:1800L);
    }};
    private final Runnable youtubeTicker=new Runnable(){public void run(){
        if(YOUTUBE.equals(foregroundPackage)){evaluate(YOUTUBE);handler.postDelayed(this,10000L);}
    }};
    @Override protected void onServiceConnected(){
        super.onServiceConnected();wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        try{AccessibilityServiceInfo i=getServiceInfo();if(i!=null){
            i.eventTypes=AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED|AccessibilityEvent.TYPE_WINDOWS_CHANGED|AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED|AccessibilityEvent.TYPE_VIEW_SCROLLED;
            i.flags|=AccessibilityServiceInfo.FLAG_REPORT_VIEW_IDS|AccessibilityServiceInfo.FLAG_RETRIEVE_INTERACTIVE_WINDOWS;
            i.notificationTimeout=100;setServiceInfo(i);
        }}catch(Exception ignored){}
        handler.removeCallbacks(windowTicker);handler.post(windowTicker);
    }
    @Override public void onAccessibilityEvent(AccessibilityEvent e){
        if(e==null)return;
        if(e.getPackageName()!=null){
            String pkg=e.getPackageName().toString();foregroundPackage=pkg;
            getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("last_foreground_package",pkg).putLong("last_foreground_seen_at",System.currentTimeMillis()).apply();
            if(CadenceEnforcement.shouldMonitor(this,pkg)){
                handler.removeCallbacks(youtubeTicker);handler.postDelayed(()->evaluate(pkg),250L);handler.postDelayed(youtubeTicker,10000L);
            }else{handler.removeCallbacks(youtubeTicker);if(!pkg.equals(getPackageName()))evaluate(pkg);}
        }
        inspectAdvancedWindows();
    }
    private void evaluate(String pkg){
        if(pkg==null||!pkg.equals(foregroundPackage))return;
        String reason=CadenceEnforcement.blockingReason(this,pkg,YOUTUBE.equals(pkg)&&isShortsPlayerVisible());
        if(reason==null)return;
        long now=System.currentTimeMillis();
        if(pkg.equals(lastBlockedPackage)&&reason.equals(lastBlockedReason)&&now-lastLaunchAt<1800L)return;
        lastBlockedPackage=pkg;lastBlockedReason=reason;lastLaunchAt=now;
        try{Intent i=new Intent(this,CadenceBlockedActivity.class);i.putExtra("blocked_app",pkg);i.putExtra("blocked_reason",reason);i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);startActivity(i);}catch(Exception ignored){}
    }
    private void inspectAdvancedWindows(){
        if(!CadenceStore.focusActive(this)||"stopwatch".equals(CadenceStore.sessionMode(this))){removeProtectionOverlay();return;}
        android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean split=p.getBoolean("advanced_block_split",false),floating=p.getBoolean("advanced_block_windows",false);
        if(!split&&!floating){removeProtectionOverlay();return;}
        Set<String> selected=CadenceEnforcement.selectedPackages(this);if(selected.isEmpty()){removeProtectionOverlay();return;}
        List<AccessibilityWindowInfo> ws;try{ws=getWindows();}catch(Exception e){return;}
        if(ws==null||ws.isEmpty()){removeProtectionOverlay();return;}
        int appCount=0;for(AccessibilityWindowInfo w:ws)if(w!=null&&w.getType()==AccessibilityWindowInfo.TYPE_APPLICATION)appCount++;
        boolean isSplit=appCount>=2;
        for(AccessibilityWindowInfo w:ws){
            if(w==null||w.getType()!=AccessibilityWindowInfo.TYPE_APPLICATION)continue;
            AccessibilityNodeInfo root=null;try{root=w.getRoot();}catch(Exception ignored){}
            if(root==null||root.getPackageName()==null)continue;
            String pkg=root.getPackageName().toString();if(!selected.contains(pkg)||pkg.equals(getPackageName()))continue;
            Rect r=new Rect();try{w.getBoundsInScreen(r);}catch(Exception ignored){}
            if(r.isEmpty())continue;
            boolean splitHit=split&&isSplit;
            boolean floatHit=floating&&!isSplit&&isFloating(r);
            if(splitHit||floatHit){showProtection(pkg,r,splitHit?"Split-screen restriction":"Floating-window restriction");return;}
        }
        removeProtectionOverlay();
    }
    private boolean isFloating(Rect r){
        int sw=getResources().getDisplayMetrics().widthPixels,sh=getResources().getDisplayMetrics().heightPixels;
        if(sw<=0||sh<=0)return false;
        long area=(long)r.width()*r.height(),screen=(long)sw*sh;
        return area<screen*78/100||r.width()<sw*.88f||r.height()<sh*.82f;
    }
    private void showProtection(String pkg,Rect r,String reason){
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);if(wm==null)return;
        if(protectionOverlay!=null&&pkg.equals(protectionPackage)&&r.equals(protectionBounds))return;
        removeProtectionOverlay();
        int sw=getResources().getDisplayMetrics().widthPixels,sh=getResources().getDisplayMetrics().heightPixels;
        int width=Math.max(dp(150),Math.min(r.width(),sw)),height=Math.max(dp(120),Math.min(r.height(),sh));
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setGravity(Gravity.CENTER);panel.setPadding(dp(14),dp(12),dp(14),dp(12));
        GradientDrawable bg=new GradientDrawable();bg.setColor(0xf20b0911);bg.setCornerRadius(dp(18));bg.setStroke(dp(1),0xff8d61bd);panel.setBackground(bg);
        TextView brand=new TextView(this);brand.setText("CADENCE · FOCUS GUARD");brand.setTextColor(0xffc8a8f2);brand.setTextSize(10);brand.setGravity(Gravity.CENTER);brand.setTypeface(null,android.graphics.Typeface.BOLD);panel.addView(brand);
        TextView heading=new TextView(this);heading.setText(reason);heading.setTextColor(Color.WHITE);heading.setTextSize(18);heading.setGravity(Gravity.CENTER);heading.setTypeface(null,android.graphics.Typeface.BOLD);
        LinearLayout.LayoutParams hp=new LinearLayout.LayoutParams(-1,-2);hp.topMargin=dp(9);panel.addView(heading,hp);
        TextView detail=new TextView(this);detail.setText("This selected app is not allowed in this window layout during Focus.");detail.setTextColor(0xffc0bacb);detail.setTextSize(12);detail.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams tp=new LinearLayout.LayoutParams(-1,-2);tp.topMargin=dp(7);panel.addView(detail,tp);
        Button home=new Button(this);home.setText("Return to home");home.setAllCaps(false);home.setTextColor(Color.BLACK);
        GradientDrawable bb=new GradientDrawable();bb.setColor(0xffc4a0f2);bb.setCornerRadius(dp(22));home.setBackground(bb);
        LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(-1,dp(42));bp.topMargin=dp(12);panel.addView(home,bp);
        home.setOnClickListener(v->{removeProtectionOverlay();performGlobalAction(GLOBAL_ACTION_HOME);});
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(width,height,WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.TOP|Gravity.LEFT;lp.x=Math.max(0,r.left);lp.y=Math.max(0,r.top);
        try{wm.addView(panel,lp);protectionOverlay=panel;protectionPackage=pkg;protectionBounds.set(r);}catch(Exception ignored){protectionOverlay=null;protectionPackage="";}
    }
    private int dp(float v){return (int)(v*getResources().getDisplayMetrics().density+.5f);}
    private void removeProtectionOverlay(){if(protectionOverlay!=null&&wm!=null)try{wm.removeView(protectionOverlay);}catch(Exception ignored){}protectionOverlay=null;protectionPackage="";protectionBounds.setEmpty();}
    private boolean isShortsPlayerVisible(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}if(root==null)return false;
        ArrayDeque<AccessibilityNodeInfo> q=new ArrayDeque<>();q.add(root);int n=0;
        while(!q.isEmpty()&&n++<900){AccessibilityNodeInfo node=q.removeFirst();try{
            String id=node.getViewIdResourceName();if(id!=null){String v=id.toLowerCase(java.util.Locale.ROOT);
                if(v.contains("reel_watch_fragment_root")||v.contains("reel_recycler")||v.contains("reel_progress_bar")||(v.contains("reel")&&(v.contains("player")||v.contains("watch")||v.contains("recycler"))))return true;}
            for(int j=0;j<node.getChildCount();j++){AccessibilityNodeInfo child=node.getChild(j);if(child!=null)q.addLast(child);}
        }catch(Exception ignored){}}
        return false;
    }
    @Override public void onInterrupt(){handler.removeCallbacks(youtubeTicker);removeProtectionOverlay();}
    @Override public void onDestroy(){handler.removeCallbacksAndMessages(null);removeProtectionOverlay();super.onDestroy();}
}
''',encoding="utf-8")

receiver=PKG/"CadenceDeviceAdminReceiver.java"
receiver.write_text(r'''package com.jeedaily.v3;
import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;
public final class CadenceDeviceAdminReceiver extends DeviceAdminReceiver {
    @Override public CharSequence onDisableRequested(Context context,Intent intent){
        return "Cadence warning protection is being turned off. You can still continue and uninstall Cadence; Android does not allow this standard Device Admin to prevent removal. A true uninstall block requires Device Owner.";
    }
    @Override public void onDisabled(Context context,Intent intent){super.onDisabled(context,intent);CadenceDevicePolicy.release(context);}
}
''',encoding="utf-8")

g=Path("app/build.gradle");t=g.read_text(encoding="utf-8")
t,n1=re.subn(r'versionCode\s+\d+','versionCode 26',t,count=1)
t,n2=re.subn(r"versionName\s+'[^']+'","versionName '1.25'",t,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not set Cadence 1.25 version")
g.write_text(t,encoding="utf-8")
if "TYPE_ACCESSIBILITY_OVERLAY" not in service.read_text(encoding="utf-8"): raise SystemExit("Window overlay verification failed")
if "getWindows()" not in service.read_text(encoding="utf-8"): raise SystemExit("Interactive window scan missing")
if "onDisableRequested" not in receiver.read_text(encoding="utf-8"): raise SystemExit("Device Admin warning missing")
print("Cadence split-screen/floating-window enforcement and uninstall warning protection patched.")


# Java compile fix: query the active-admin state inside the click callback
# instead of capturing the mutable setup variable.
from pathlib import Path
p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text(encoding="utf-8")
old="if(adminActive)new android.app.AlertDialog.Builder(this)"
new="if(d!=null&&d.isAdminActive(CadenceDevicePolicy.admin(this)))new android.app.AlertDialog.Builder(this)"
if old not in s: raise SystemExit("Uninstall warning dialog compile-fix anchor missing")
p.write_text(s.replace(old,new,1),encoding="utf-8")
print("Fixed admin-warning callback capture.")
