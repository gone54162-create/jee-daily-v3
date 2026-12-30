from pathlib import Path

PKG = Path("app/src/main/java/com/jeedaily/v3")
activity_path = PKG / "CadenceActivity.java"
activity = activity_path.read_text(encoding="utf-8")

def replace_between(source, start_marker, end_marker, replacement):
    start = source.find(start_marker)
    if start < 0:
        raise RuntimeError("Missing start marker: " + start_marker)
    end = source.find(end_marker, start + len(start_marker))
    if end < 0:
        raise RuntimeError("Missing end marker: " + end_marker)
    return source[:start] + replacement + "\n\n" + source[end:]

# A polished app chooser: app icons, live selection state, search, and a clear save action.
render_apps = r'''    private void renderApps() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Choose apps","Select the apps you want Cadence to treat as distracting.");
        android.content.pm.PackageManager pm=getPackageManager();
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(android.content.pm.PackageManager.GET_META_DATA)) {
            if(info.packageName.equals(getPackageName()))continue;
            if(pm.getLaunchIntentForPackage(info.packageName)==null)continue;
            apps.add(info);
        }
        java.util.Collections.sort(apps,(a,b)->pm.getApplicationLabel(a).toString().compareToIgnoreCase(pm.getApplicationLabel(b).toString()));

        LinearLayout summary=card();summary.setPadding(dp(14),dp(13),dp(14),dp(13));
        summary.setBackground(bg(0xff292231,18));
        summary.addView(txt("YOUR DISTRACTION LIST",9,0xffff7189,true));
        TextView count=txt("0 apps selected",18,WHITE,true);
        summary.addView(count,m(-1,-2,0,5,0,3));
        summary.addView(txt("Daily allowances are configured separately for each selected app on the Blocks page.",10,MUTED,false));
        content.addView(summary,m(-1,-2,0,0,0,12));

        EditText search=edit("Search installed apps");
        content.addView(search,m(-1,dp(48),0,0,0,10));
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);
        content.addView(list);
        java.util.ArrayList<android.widget.Switch> switches=new java.util.ArrayList<>();
        java.util.ArrayList<String> packages=new java.util.ArrayList<>();
        java.util.ArrayList<TextView> states=new java.util.ArrayList<>();
        java.util.ArrayList<LinearLayout> tiles=new java.util.ArrayList<>();

        Runnable refreshCount=()->{
            int selected=0;
            for(android.widget.Switch sw:switches)if(sw.isChecked())selected++;
            count.setText(selected+" app"+(selected==1?"":"s")+" selected");
        };

        for(android.content.pm.ApplicationInfo info:apps) {
            final String pkg=info.packageName;
            String label=pm.getApplicationLabel(info).toString();
            boolean selected="Distracting".equals(appCategory(pkg));
            LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);
            tile.setPadding(dp(11),dp(8),dp(11),dp(8));
            android.graphics.drawable.GradientDrawable surface=bg(selected?0xff2b2235:0xff1b1a22,16);
            surface.setStroke(dp(selected?2:1),selected?0xffa56ce8:0xff393442);
            tile.setBackground(surface);tile.setElevation(dp(selected?5:2));

            ImageView icon=new ImageView(this);
            try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
            tile.addView(icon,m(dp(40),dp(40),0,0,11,0));

            LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
            labels.addView(txt(label,13,WHITE,true));
            TextView state=txt(selected?"ADDED TO BLOCKS":"NOT SELECTED",8,selected?0xffff7189:MUTED,true);
            labels.addView(state,m(-1,-2,0,3,0,0));
            tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));

            android.widget.Switch toggle=new android.widget.Switch(this);
            toggle.setChecked(selected);
            if(Build.VERSION.SDK_INT>=21){
                toggle.setThumbTintList(new android.content.res.ColorStateList(
                    new int[][]{new int[]{android.R.attr.state_checked},new int[]{}},
                    new int[]{0xffff7890,0xff8d8797}));
                toggle.setTrackTintList(new android.content.res.ColorStateList(
                    new int[][]{new int[]{android.R.attr.state_checked},new int[]{}},
                    new int[]{0x887b3f65,0x555d5865}));
            }
            toggle.setOnCheckedChangeListener((button,checked)->{
                state.setText(checked?"ADDED TO BLOCKS":"NOT SELECTED");
                state.setTextColor(checked?0xffff7189:MUTED);
                android.graphics.drawable.GradientDrawable updated=bg(checked?0xff2b2235:0xff1b1a22,16);
                updated.setStroke(dp(checked?2:1),checked?0xffa56ce8:0xff393442);
                tile.setBackground(updated);tile.setElevation(dp(checked?5:2));
                CadenceUiSounds.play(this,"select");
                refreshCount.run();
            });
            tile.addView(toggle,m(dp(52),dp(42),5,0,0,0));
            tile.setOnClickListener(v->toggle.setChecked(!toggle.isChecked()));
            tile.setTag(label.toLowerCase(java.util.Locale.ROOT));
            list.addView(tile,m(-1,dp(62),0,0,0,6));
            switches.add(toggle);packages.add(pkg);states.add(state);tiles.add(tile);
        }
        refreshCount.run();

        search.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence c,int start,int count,int after){}
            public void onTextChanged(CharSequence c,int start,int before,int count){
                String query=c.toString().trim().toLowerCase(java.util.Locale.ROOT);
                for(int i=0;i<list.getChildCount();i++){
                    View row=list.getChildAt(i);
                    row.setVisibility(((String)row.getTag()).contains(query)?View.VISIBLE:View.GONE);
                }
            }
            public void afterTextChanged(android.text.Editable e){}
        });

        if(apps.isEmpty())content.addView(note("No launchable apps were found on this device."),m(-1,-2,0,0,0,8));
        Button save=button("Save distracting apps");
        content.addView(save,m(-1,dp(52),0,12,0,8));
        save.setOnClickListener(v->{
            java.util.HashSet<String> selectedNow=new java.util.HashSet<>();
            for(int i=0;i<packages.size();i++){
                String pkg=packages.get(i);
                if(switches.get(i).isChecked()){setAppCategory(pkg,"Distracting");selectedNow.add(pkg);}
                else if("Distracting".equals(appCategory(pkg)))setAppCategory(pkg,"Neutral");
            }
            CadenceEnforcement.saveSelectedPackages(this,selectedNow);
            CadenceUiSounds.play(this,"save");
            show("blocks");
        });
        content.addView(backButton("Back to Blocks","blocks"));
    }'''
activity = replace_between(activity, "    private void renderApps() {", "    private void restoreCadenceFocusAudio()", render_apps)

# Distinguish standard split-screen enforcement from managed-only system restrictions.
old_note = 'if(!managed)content.addView(note("Advanced system restrictions require Cadence to be provisioned as Android device owner. A normal APK install cannot grant these powers. Standard blocking remains available; do not reset your everyday phone just to enable managed mode."),m(-1,-2,0,0,0,8));'
new_note = 'if(!managed)content.addView(note("Standard mode can block selected distracting apps during Focus, including when they appear in split screen, when Accessibility is enabled. System-wide floating-window suppression and uninstall protection require Android device-owner provisioning. Do not factory-reset your primary phone just to enable managed mode."),m(-1,-2,0,0,0,8));'
activity = activity.replace(old_note,new_note)

# A switch is only actionable when its enforcement backend is genuinely available.
advanced_helper = r'''    private void addAdvancedProtectionTile(String title,String detail,String key,boolean managed){
        boolean splitRule="advanced_block_split".equals(key);
        boolean accessibilityReady=hasAccessibilityAccess();
        boolean standardReady=splitRule&&accessibilityReady;
        boolean available=managed||standardReady;
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean enabled=available&&prefs.getBoolean(key,false);
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(12),dp(10),dp(11),dp(10));row.setBackground(bg(0xff211e29,15));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt(title,12,WHITE,true));
        labels.addView(txt(detail,9,MUTED,false),m(-1,-2,0,3,0,3));
        String status=managed?"MANAGED DEVICE":(standardReady?"STANDARD MODE READY":"MANAGED MODE REQUIRED");
        labels.addView(txt(status,8,managed?0xffa78bfa:(standardReady?0xff55b7ff:0xffffb36b),true));
        row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch toggle=new android.widget.Switch(this);
        toggle.setChecked(enabled);toggle.setEnabled(available);
        toggle.setOnCheckedChangeListener((button,on)->{
            prefs.edit().putBoolean(key,on).apply();
            CadenceUiSounds.play(this,"save");
            if(CadenceStore.focusActive(this))CadenceDevicePolicy.enterFocusRestrictions(this);
            show("blocks");
        });
        row.addView(toggle,m(dp(52),dp(42),4,0,0,0));
        row.setOnClickListener(v->{
            if(!managed&&!standardReady){
                String message=splitRule
                    ?"Grant Cadence Accessibility access first. Standard mode can then detect selected distracting apps while they are in use, including split-screen windows."
                    :"Android only exposes system-wide floating-window and uninstall restrictions to an enrolled device owner. A normal APK installation cannot enable them. Keep Standard mode, or use a separately provisioned test device; do not reset your primary phone for this feature.";
                new android.app.AlertDialog.Builder(this).setTitle("Advanced protection unavailable")
                    .setMessage(message).setPositiveButton("OK",null).show();
            }else toggle.setChecked(!toggle.isChecked());
        });
        content.addView(row,m(-1,-2,0,0,0,7));
    }'''
activity = replace_between(activity, "    private void addAdvancedProtectionTile(", "    private void showAppAllowanceDialog(", advanced_helper)

# Give blue, red and purple text a consistent restrained neon halo.
activity = activity.replace(
'''if(color==0xff55b7ff)t.setShadowLayer(dp(5),0,0,0x9955b7ff);else if(color==0xffff526f||color==0xffff7189||color==0xffff667f)t.setShadowLayer(dp(5),0,0,0x99ff526f);return t;''',
'''if(color==0xff55b7ff||color==0xff75aaff)t.setShadowLayer(dp(6),0,0,0xaa238fff);else if(color==0xffff526f||color==0xffff7189||color==0xffff667f)t.setShadowLayer(dp(6),0,0,0xaaff345f);else if(color==0xffa78bfa||color==0xffc99bff||color==0xffe2d1f0||color==0xffc7a6ef||color==0xffd8c3ec)t.setShadowLayer(dp(6),0,0,0xaa7b4be8);return t;''')

# Make the Focus ring's purple halo visible even on hardware-accelerated canvases.
activity = activity.replace(
'''paint.setColor(Color.rgb(167,139,250));paint.setShadowLayer(16f*d,0,0,0x997b4be8);canvas.drawArc(arc,-90,360f*progress,false,paint);paint.clearShadowLayer();''',
'''if(progress>0f){paint.setStrokeWidth(stroke+8f*d);paint.setColor(0x557b4be8);canvas.drawArc(arc,-90,360f*progress,false,paint);paint.setStrokeWidth(stroke);paint.setColor(Color.rgb(167,139,250));paint.setShadowLayer(12f*d,0,0,0x997b4be8);canvas.drawArc(arc,-90,360f*progress,false,paint);paint.clearShadowLayer();}''')
activity = activity.replace(
'''if(color==0xff55b7ff)t.setShadowLayer(dp(5),0,0,0x9955b7ff);else if(color==0xffff526f||color==0xffff7189||color==0xffff667f)t.setShadowLayer(dp(6),0,0,0xaaff526f);else if(color==0xffa78bfa||color==0xffc99bff||color==0xffe2d1f0||color==0xffc7a6ef)t.setShadowLayer(dp(6),0,0,0x997b4be8);return t;''',
'''if(color==0xff55b7ff||color==0xff75aaff)t.setShadowLayer(dp(6),0,0,0xaa238fff);else if(color==0xffff526f||color==0xffff7189||color==0xffff667f)t.setShadowLayer(dp(6),0,0,0xaaff345f);else if(color==0xffa78bfa||color==0xffc99bff||color==0xffe2d1f0||color==0xffc7a6ef||color==0xffd8c3ec)t.setShadowLayer(dp(6),0,0,0xaa7b4be8);return t;''')
activity = activity.replace('''if(!"active_focus".equals(target))CadenceDevicePolicy.leaveFocusRestrictions(this);''',
'''if(!"active_focus".equals(target)&&!(CadenceStore.sessionRunning(this)&&"focus_environment".equals(target)))CadenceDevicePolicy.leaveFocusRestrictions(this);''')

activity = activity.replace(
'''addAdvancedProtectionTile("Block distracting apps in split screen","Use managed single-app Focus mode.","advanced_block_split",managed);''',
'''addAdvancedProtectionTile("Block distracting apps in split screen","Blocks selected distracting apps during Focus, including split-screen windows.","advanced_block_split",managed);''')

activity_path.write_text(activity,encoding="utf-8")

# Replace the enforcement policy with event-based daily accounting and one shared decision path.
enforcement_path = PKG / "CadenceEnforcement.java"
enforcement = enforcement_path.read_text(encoding="utf-8")
enforcement = enforcement.replace(
'''static void setBlockingEnabled(Context c, boolean enabled) {
        prefs(c).edit().putBoolean("blocking_enabled", enabled).apply();
    }''',
'''static void setBlockingEnabled(Context c, boolean enabled) {
        prefs(c).edit().putBoolean("blocking_enabled", enabled).apply();
        CadenceDevicePolicy.reconcileSuspensions(c);
    }''')
enforcement = enforcement.replace(
'''static void saveSelectedPackages(Context c, Set<String> packages) {
        prefs(c).edit().putStringSet("blocked_packages", new HashSet<>(packages)).apply();
    }''',
'''static void saveSelectedPackages(Context c, Set<String> packages) {
        prefs(c).edit().putStringSet("blocked_packages", new HashSet<>(packages)).apply();
        CadenceDevicePolicy.reconcileSuspensions(c);
    }''')
start = enforcement.find("    static int dailyLimitMinutes(")
end = enforcement.rfind("}")
if start < 0 or end < start:
    raise RuntimeError("CadenceEnforcement allowance block not found")
policy = r'''    static int dailyLimitMinutes(Context c,String pkg){
        return Math.max(5,Math.min(720,prefs(c).getInt("daily_limit_"+pkg,60)));
    }
    static void setDailyLimitMinutes(Context c,String pkg,int mins){
        prefs(c).edit().putInt("daily_limit_"+pkg,Math.max(5,Math.min(720,mins))).apply(); CadenceDevicePolicy.reconcileSuspensions(c);
    }
    static String formatLimit(int m){
        return m<60?m+"m":(m/60)+"h"+(m%60==0?"":" "+(m%60)+"m");
    }
    static long usageTodayMs(Context c,String pkg){
        if(!hasUsageAccess(c)||pkg==null)return 0L;
        Calendar day=Calendar.getInstance();
        day.set(Calendar.HOUR_OF_DAY,0);day.set(Calendar.MINUTE,0);
        day.set(Calendar.SECOND,0);day.set(Calendar.MILLISECOND,0);
        long from=day.getTimeInMillis(),to=System.currentTimeMillis(),total=0L;
        java.util.HashMap<String,Long> starts=new java.util.HashMap<>();
        try{
            UsageStatsManager manager=(UsageStatsManager)c.getSystemService(Context.USAGE_STATS_SERVICE);
            android.app.usage.UsageEvents events=manager.queryEvents(Math.max(0L,from-86400000L),to);
            if(events==null)return 0L;
            android.app.usage.UsageEvents.Event event=new android.app.usage.UsageEvents.Event();
            while(events.hasNextEvent()){
                events.getNextEvent(event);
                if(!pkg.equals(event.getPackageName()))continue;
                int type=event.getEventType();long stamp=event.getTimeStamp();
                if(type==android.app.usage.UsageEvents.Event.MOVE_TO_FOREGROUND||
                   type==android.app.usage.UsageEvents.Event.ACTIVITY_RESUMED){
                    if(!starts.containsKey(pkg))starts.put(pkg,Math.max(from,stamp));
                }else if(type==android.app.usage.UsageEvents.Event.MOVE_TO_BACKGROUND||
                         type==android.app.usage.UsageEvents.Event.ACTIVITY_PAUSED){
                    Long began=starts.remove(pkg);
                    if(began!=null&&stamp>began)total+=stamp-began;
                }
            }
            Long active=starts.get(pkg);
            if(active!=null&&to>active)total+=to-active;
        }catch(Exception ignored){}
        return Math.max(0L,total);
    }
    static boolean allowanceExceeded(Context c,String pkg){
        return selectedPackages(c).contains(pkg)&&usageTodayMs(c,pkg)>=dailyLimitMinutes(c,pkg)*60000L;
    }
    static boolean shouldBlock(Context c,String packageName){
        if(packageName==null||packageName.equals(c.getPackageName()))return false;
        if(CadenceStore.blockHomeScreen(c)&&isHomeScreenPackage(c,packageName))return true;
        boolean selected=selectedPackages(c).contains(packageName);
        boolean focusRule=selected&&CadenceStore.focusActive(c)&&
            (isBlockingEnabled(c)||prefs(c).getBoolean("advanced_block_split",false));
        boolean allowanceRule=selected&&isBlockingEnabled(c)&&allowanceExceeded(c,packageName);
        if(!focusRule&&!allowanceRule){
            if(CadenceDevicePolicy.isDeviceOwner(c))CadenceDevicePolicy.unsuspendIfManaged(c,packageName);
            return false;
        }
        if(CadenceDevicePolicy.isDeviceOwner(c)){
            boolean suspended=CadenceDevicePolicy.suspendIfManaged(c,packageName);
            return !suspended;
        }
        return true;
    }
'''
enforcement = enforcement[:start] + policy + "\n}\n"
enforcement_path.write_text(enforcement,encoding="utf-8")

# Managed backend: floating-window policy, split-screen app suspension, and timed uninstall protection.
device_policy = r'''package com.jeedaily.v3;

import android.app.admin.DevicePolicyManager;
import android.content.ComponentName;
import android.content.Context;
import android.os.Build;
import android.os.UserManager;
import java.util.Set;

final class CadenceDevicePolicy {
    private CadenceDevicePolicy(){}
    static ComponentName admin(Context c){return new ComponentName(c,CadenceDeviceAdminReceiver.class);}
    static DevicePolicyManager dpm(Context c){return (DevicePolicyManager)c.getSystemService(Context.DEVICE_POLICY_SERVICE);}
    static boolean isDeviceOwner(Context c){
        try{return dpm(c)!=null&&dpm(c).isDeviceOwnerApp(c.getPackageName());}
        catch(Exception e){return false;}
    }
    private static boolean enabled(Context c,String key){
        return c.getSharedPreferences("cadence_v4",Context.MODE_PRIVATE).getBoolean(key,false);
    }
    static void enterFocusRestrictions(android.app.Activity activity){
        applyFocusRestrictions(activity.getApplicationContext());
    }
    static void leaveFocusRestrictions(android.app.Activity activity){
        release(activity.getApplicationContext());
    }
    static void applyFocusRestrictions(Context c){
        if(!isDeviceOwner(c))return;
        DevicePolicyManager manager=dpm(c);ComponentName receiver=admin(c);
        boolean active=CadenceStore.focusActive(c);
        try{
            if(active&&enabled(c,"advanced_block_windows")&&Build.VERSION.SDK_INT>=29)
                manager.addUserRestriction(receiver,UserManager.DISALLOW_CREATE_WINDOWS);
            else if(Build.VERSION.SDK_INT>=29)
                manager.clearUserRestriction(receiver,UserManager.DISALLOW_CREATE_WINDOWS);
        }catch(Exception ignored){}
        try{
            manager.setUninstallBlocked(receiver,c.getPackageName(),
                active&&enabled(c,"advanced_protect_uninstall"));
        }catch(Exception ignored){}
        reconcileSuspensions(c);
    }
    static void release(Context c){
        if(!isDeviceOwner(c))return;
        try{
            DevicePolicyManager manager=dpm(c);ComponentName receiver=admin(c);
            if(Build.VERSION.SDK_INT>=29)manager.clearUserRestriction(receiver,UserManager.DISALLOW_CREATE_WINDOWS);
            manager.setUninstallBlocked(receiver,c.getPackageName(),false);
        }catch(Exception ignored){}
        reconcileSuspensions(c);
    }
    static void reconcileAfterBoot(Context c){
        if(!isDeviceOwner(c))return;
        if(CadenceStore.focusActive(c))applyFocusRestrictions(c);else release(c);
    }
    static void reconcileSuspensions(Context c){
        if(!isDeviceOwner(c)||Build.VERSION.SDK_INT<24)return;
        boolean focusBlock=CadenceStore.focusActive(c)&&enabled(c,"advanced_block_split");
        boolean allowanceBlock=CadenceEnforcement.isBlockingEnabled(c);
        Set<String> selected=CadenceEnforcement.selectedPackages(c);
        for(String pkg:selected){
            if(pkg==null||pkg.equals(c.getPackageName()))continue;
            boolean shouldSuspend=focusBlock||(allowanceBlock&&CadenceEnforcement.allowanceExceeded(c,pkg));
            try{dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},shouldSuspend);}
            catch(Exception ignored){}
        }
    }
    static boolean suspendIfManaged(Context c,String pkg){
        if(Build.VERSION.SDK_INT<24||!isDeviceOwner(c))return false;
        try{return dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},true).length==0;}
        catch(Exception e){return false;}
    }
    static void unsuspendIfManaged(Context c,String pkg){
        if(Build.VERSION.SDK_INT<24||!isDeviceOwner(c))return;
        try{
            boolean stillSelected=CadenceEnforcement.selectedPackages(c).contains(pkg);
            boolean stillBlocked=stillSelected&&CadenceStore.focusActive(c)&&enabled(c,"advanced_block_split");
            boolean limitBlocked=stillSelected&&CadenceEnforcement.isBlockingEnabled(c)&&CadenceEnforcement.allowanceExceeded(c,pkg);
            if(!stillBlocked&&!limitBlocked)dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},false);
        }catch(Exception ignored){}
    }
}
'''
(PKG / "CadenceDevicePolicy.java").write_text(device_policy,encoding="utf-8")

admin_receiver = r'''package com.jeedaily.v3;
import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;
public final class CadenceDeviceAdminReceiver extends DeviceAdminReceiver {
    @Override public void onDisabled(Context context,Intent intent){
        super.onDisabled(context,intent);
        CadenceDevicePolicy.release(context);
    }
}
'''
(PKG / "CadenceDeviceAdminReceiver.java").write_text(admin_receiver,encoding="utf-8")


# Rebuild the managed policy backend with a timer-expiry safety release.
policy_recovery = r'''package com.jeedaily.v3;
import android.app.AlarmManager;
import android.app.PendingIntent;
import android.app.admin.DevicePolicyManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.UserManager;
import java.util.Set;
final class CadenceDevicePolicy {
 private CadenceDevicePolicy(){}
 static ComponentName admin(Context c){return new ComponentName(c,CadenceDeviceAdminReceiver.class);}
 static DevicePolicyManager dpm(Context c){return (DevicePolicyManager)c.getSystemService(Context.DEVICE_POLICY_SERVICE);}
 static boolean isDeviceOwner(Context c){try{return dpm(c)!=null&&dpm(c).isDeviceOwnerApp(c.getPackageName());}catch(Exception e){return false;}}
 private static boolean enabled(Context c,String k){return c.getSharedPreferences("cadence_v4",Context.MODE_PRIVATE).getBoolean(k,false);}
 private static PendingIntent expiryIntent(Context c,int flags){return PendingIntent.getBroadcast(c,7102,new Intent(c,CadenceRestrictionExpiryReceiver.class),flags|PendingIntent.FLAG_IMMUTABLE);}
 private static void scheduleExpiry(Context c){
  long end=CadenceStore.focusEnd(c),now=System.currentTimeMillis();if(end<=now||end==Long.MAX_VALUE)return;
  AlarmManager alarm=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);if(alarm==null)return;
  alarm.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,end,expiryIntent(c,PendingIntent.FLAG_UPDATE_CURRENT));
 }
 private static void cancelExpiry(Context c){
  AlarmManager alarm=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);if(alarm==null)return;
  PendingIntent pi=expiryIntent(c,PendingIntent.FLAG_NO_CREATE);if(pi!=null){alarm.cancel(pi);pi.cancel();}
 }
 static void enterFocusRestrictions(android.app.Activity a){applyFocusRestrictions(a.getApplicationContext());}
 static void leaveFocusRestrictions(android.app.Activity a){release(a.getApplicationContext());}
 static void applyFocusRestrictions(Context c){
  boolean active=CadenceStore.focusActive(c)&&!"stopwatch".equals(CadenceStore.sessionMode(c));
  if(!isDeviceOwner(c)){cancelExpiry(c);return;}if(!active){release(c);return;}
  scheduleExpiry(c);DevicePolicyManager d=dpm(c);ComponentName n=admin(c);
  try{if(enabled(c,"advanced_block_windows")&&Build.VERSION.SDK_INT>=29)d.addUserRestriction(n,UserManager.DISALLOW_CREATE_WINDOWS);else if(Build.VERSION.SDK_INT>=29)d.clearUserRestriction(n,UserManager.DISALLOW_CREATE_WINDOWS);}catch(Exception ignored){}
  try{d.setUninstallBlocked(n,c.getPackageName(),enabled(c,"advanced_protect_uninstall"));}catch(Exception ignored){}
  reconcileSuspensions(c);
 }
 static void release(Context c){
  cancelExpiry(c);if(!isDeviceOwner(c))return;
  try{DevicePolicyManager d=dpm(c);ComponentName n=admin(c);if(Build.VERSION.SDK_INT>=29)d.clearUserRestriction(n,UserManager.DISALLOW_CREATE_WINDOWS);d.setUninstallBlocked(n,c.getPackageName(),false);}catch(Exception ignored){}
  reconcileSuspensions(c);
 }
 static void reconcileAfterBoot(Context c){if(CadenceStore.focusActive(c)&&!"stopwatch".equals(CadenceStore.sessionMode(c)))applyFocusRestrictions(c);else release(c);}
 static void reconcileSuspensions(Context c){
  if(!isDeviceOwner(c)||Build.VERSION.SDK_INT<24)return;
  boolean focusBlock=CadenceStore.focusActive(c)&&!"stopwatch".equals(CadenceStore.sessionMode(c))&&enabled(c,"advanced_block_split");
  boolean allowanceBlock=CadenceEnforcement.isBlockingEnabled(c);
  Set<String> selected=CadenceEnforcement.selectedPackages(c);
  for(String pkg:selected){if(pkg==null||pkg.equals(c.getPackageName()))continue;
   boolean suspend=focusBlock||(allowanceBlock&&CadenceEnforcement.allowanceExceeded(c,pkg));
   try{dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},suspend);}catch(Exception ignored){}
  }
 }
 static boolean suspendIfManaged(Context c,String pkg){if(Build.VERSION.SDK_INT<24||!isDeviceOwner(c))return false;try{return dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},true).length==0;}catch(Exception e){return false;}}
 static void unsuspendIfManaged(Context c,String pkg){
  if(Build.VERSION.SDK_INT<24||!isDeviceOwner(c))return;
  try{boolean selected=CadenceEnforcement.selectedPackages(c).contains(pkg);
   boolean focus=selected&&CadenceStore.focusActive(c)&&!"stopwatch".equals(CadenceStore.sessionMode(c))&&enabled(c,"advanced_block_split");
   boolean limit=selected&&CadenceEnforcement.isBlockingEnabled(c)&&CadenceEnforcement.allowanceExceeded(c,pkg);
   if(!focus&&!limit)dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},false);
  }catch(Exception ignored){}
 }
}
'''
(PKG/"CadenceDevicePolicy.java").write_text(policy_recovery,encoding="utf-8")

expiry_receiver = r'''package com.jeedaily.v3;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
public final class CadenceRestrictionExpiryReceiver extends BroadcastReceiver {
 @Override public void onReceive(Context context,Intent intent){
  if(CadenceStore.focusActive(context)&&!"stopwatch".equals(CadenceStore.sessionMode(context)))
   CadenceDevicePolicy.applyFocusRestrictions(context);
  else CadenceDevicePolicy.release(context);
 }
}
'''
(PKG/"CadenceRestrictionExpiryReceiver.java").write_text(expiry_receiver,encoding="utf-8")

manifest_path=Path("app/src/main/AndroidManifest.xml")
manifest=manifest_path.read_text(encoding="utf-8")
if ".CadenceRestrictionExpiryReceiver" not in manifest:
 manifest=manifest.replace('''        <receiver android:name=".MidnightResetReceiver"''',
 '''        <receiver android:name=".CadenceRestrictionExpiryReceiver" android:exported="false" />
        <receiver android:name=".MidnightResetReceiver"''',1)
manifest_path.write_text(manifest,encoding="utf-8")


# Apply and release managed restrictions when Focus is paused, resumed, put on break, ended, or rebooted.
store_path=PKG/"CadenceStore.java"
store=store_path.read_text(encoding="utf-8")
store=store.replace(
'''p(c).edit().putBoolean("session_paused",true).putLong("paused_remaining",remaining).putLong("focus_end",0L).apply();''',
'''p(c).edit().putBoolean("session_paused",true).putLong("paused_remaining",remaining).putLong("focus_end",0L).apply(); CadenceDevicePolicy.release(c);''',1)
store=store.replace(
'''else p(c).edit().putLong("focus_end",now+remaining).putBoolean("session_paused",false).remove("paused_remaining").apply();''',
'''else p(c).edit().putLong("focus_end",now+remaining).putBoolean("session_paused",false).remove("paused_remaining").apply(); CadenceDevicePolicy.applyFocusRestrictions(c);''',1)
store=store.replace(
'''p(c).edit().putLong("focus_end",now+rest*60000L).putLong("session_started",now).putString("session_phase","break").apply();''',
'''p(c).edit().putLong("focus_end",now+rest*60000L).putLong("session_started",now).putString("session_phase","break").apply(); CadenceDevicePolicy.release(c);''',1)
if "CadenceDevicePolicy.release(c);" not in store[store.find("static void stopFocus"):]:
    store=store.replace(
'''putString("session_phase","focus").apply(); }''',
'''putString("session_phase","focus").apply(); CadenceDevicePolicy.release(c); }''',1)
store_path.write_text(store,encoding="utf-8")

boot_path=PKG/"BootReceiver.java"
boot=boot_path.read_text(encoding="utf-8")
boot=boot.replace("DailyData.ensureToday(context);","CadenceDevicePolicy.reconcileAfterBoot(context);\n            DailyData.ensureToday(context);",1)
boot=boot.replace("CadenceDevicePolicy.release(context);\n            CadenceDevicePolicy.reconcileAfterBoot(context);","CadenceDevicePolicy.reconcileAfterBoot(context);",1)
boot_path.write_text(boot,encoding="utf-8")

midnight_path=PKG/"MidnightResetReceiver.java"
midnight=midnight_path.read_text(encoding="utf-8")
if "CadenceDevicePolicy.reconcileSuspensions(context);" not in midnight:
    midnight=midnight.replace("DailyData.ensureToday(context);","CadenceDevicePolicy.reconcileSuspensions(context);\n        DailyData.ensureToday(context);",1)
midnight_path.write_text(midnight,encoding="utf-8")


# Keep the fixed purple ambience visibly present behind every scrollable page.
glass_path=PKG/"CadenceGlassBackground.java"
glass=glass_path.read_text(encoding="utf-8")
glass=glass.replace("0x9b9a55d4,0x668c4cc6,0x326b3a9c","0xb58b55f5,0x806b43d8,0x4c5d36a8")
glass=glass.replace("0x806f4ac0,0x526e43aa,0x285b358d","0x9b704bdf,0x6a5c3baf,0x3c4a2b8a")
glass=glass.replace("0x4e7443a7,0x315b368c","0x775d39b7,0x3e5b368c")
glass_path.write_text(glass,encoding="utf-8")

print("Cadence enforcement v2: per-app event usage, Focus/split-screen enforcement, managed restrictions, chooser UI and glow repair applied.")

# Build trigger: execute this repair before final verification.

# Rebuild trigger: align verification and split-screen copy.

# Rebuild trigger after APK version-check repair.

# Trigger build using the corrected version regex.

# Reconcile managed app suspensions whenever the user changes a block rule.

# Ensure allowance edits immediately reconcile device-owner suspension state.

# Correct split-screen label for the actual enforcement backend.

# Avoid a transient unlock during active Focus after reboot.

# Ensure timed uninstall and app-suspension policies always expire and recover.

# Trigger final build with expiry-receiver verification.
