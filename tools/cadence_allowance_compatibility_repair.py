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
g,n1=re.subn(r'versionCode\\s+\\d+','versionCode 25',g,count=1)
g,n2=re.subn(r"versionName\\s+'[^']+'","versionName '1.24'",g,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not advance Android version to 1.24")
gradle.write_text(g,encoding="utf-8")

print("Per-app allowance enforcement, foreground polling and missing short-form pages restored.")
