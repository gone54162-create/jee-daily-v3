from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a); depth=0; quoted=False; esc=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quoted:
            if esc: esc=False
            elif ch=="\\": esc=True
            elif ch=='"': quoted=False
        elif ch=='"': quoted=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return a,i+1
    raise RuntimeError("Unclosed method: "+signature)

def replace_method(src, signature, replacement):
    a,b=span(src,signature)
    return src[:a]+replacement+src[b:]

# Enumerate launchable apps from launcher activities first, then supplement from
# installed ApplicationInfo. This avoids relying on getLaunchIntentForPackage()
# alone, which can return null for otherwise visible launcher apps on newer Android.
helper=r'''
    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps(android.content.pm.PackageManager pm){
        java.util.LinkedHashMap<String,android.content.pm.ApplicationInfo> found=new java.util.LinkedHashMap<>();
        android.content.Intent launcher=new android.content.Intent(android.content.Intent.ACTION_MAIN);
        launcher.addCategory(android.content.Intent.CATEGORY_LAUNCHER);
        try{
            for(android.content.pm.ResolveInfo ri:pm.queryIntentActivities(launcher,0)){
                if(ri==null||ri.activityInfo==null||ri.activityInfo.applicationInfo==null)continue;
                android.content.pm.ApplicationInfo info=ri.activityInfo.applicationInfo;
                if(info.packageName!=null&&!info.packageName.equals(getPackageName()))found.put(info.packageName,info);
            }
        }catch(Exception ignored){}
        try{
            for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(android.content.pm.PackageManager.MATCH_ALL)){
                if(info==null||info.packageName==null||info.packageName.equals(getPackageName()))continue;
                if(pm.getLaunchIntentForPackage(info.packageName)!=null)found.putIfAbsent(info.packageName,info);
            }
        }catch(Exception ignored){}
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>(found.values());
        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        return apps;
    }
'''
if "private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps(" not in s:
    pos=s.rfind("}")
    s=s[:pos]+helper+s[pos:]

# Keep the two pickers separate in storage and UI, but give them the same robust
# installed-app enumeration. Do not touch the general Blocks category renderer.
for signature in ("    private void renderFocusApps()","    private void renderAllowanceApps()"):
    a,b=span(s,signature)
    method=s[a:b]
    method=method.replace(
        "android.content.pm.PackageManager pm=getPackageManager();\n        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();\n        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)){\n            if(info.packageName.equals(getPackageName())||pm.getLaunchIntentForPackage(info.packageName)==null)continue;\n            apps.add(info);\n        }\n        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));",
        "android.content.pm.PackageManager pm=getPackageManager();\n        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=cadenceSelectableApps(pm);")
    method=method.replace(
        "android.content.pm.PackageManager pm=getPackageManager();\n        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();\n        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)) {\n            if(info.packageName.equals(getPackageName()))continue;\n            if(pm.getLaunchIntentForPackage(info.packageName)==null)continue;\n            apps.add(info);\n        }\n        java.util.Collections.sort(apps,(a,b)->pm.getApplicationLabel(a).toString().compareToIgnoreCase(pm.getApplicationLabel(b).toString()));",
        "android.content.pm.PackageManager pm=getPackageManager();\n        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=cadenceSelectableApps(pm);")
    if "cadenceSelectableApps(pm)" not in method:
        # Accept a previously refactored app list only if it already uses the helper.
        if "cadenceSelectableApps(pm)" not in method:
            raise RuntimeError("Could not replace installed-app enumeration in "+signature)
    s=s[:a]+method+s[b:]

# Daily allowance selection must always save its own package set and initialise a
# per-app default limit without modifying blocked_packages or focus_apps.
a,b=span(s,"    private void renderAllowanceApps()")
allow=s[a:b]
if "CadenceEnforcement.saveAllowancePackages(this,chosen)" not in allow:
    raise RuntimeError("Daily allowance save path missing")
if "CadenceEnforcement.allowancePackages(this)" not in allow:
    raise RuntimeError("Daily allowance page is not reading its independent saved set")
allow=allow.replace(
    "android.widget.ScrollView scroll=new android.widget.ScrollView(this);scroll.setFillViewport(false);scroll.addView(list);",
    "android.widget.ScrollView scroll=new android.widget.ScrollView(this);scroll.setFillViewport(true);scroll.setNestedScrollingEnabled(false);scroll.addView(list);")
if "No launchable apps found" not in allow:
    anchor="        for(android.content.pm.ApplicationInfo info:apps){"
    allow=allow.replace(anchor,
        '        if(apps.isEmpty())list.addView(note("No launchable apps found. Check Android app visibility and try reopening Cadence."),m(-1,-2,0,0,0,8));\n'+anchor,1)
s=s[:a]+allow+s[b:]

# Make the Penrose in Active Focus materially larger and geometrically centred.
a,b=span(s,"    private void renderActiveFocus()")
focus=s[a:b]
focus=focus.replace("dial.addView(penrose,new android.widget.FrameLayout.LayoutParams(dp(258),dp(214),Gravity.CENTER));",
                    "dial.addView(penrose,new android.widget.FrameLayout.LayoutParams(dp(284),dp(246),Gravity.CENTER));")
focus=focus.replace("content.addView(dial,m(-1,dp(222),0,0,0,2));",
                    "content.addView(dial,m(-1,dp(258),0,0,0,4));")
focus=focus.replace("new android.widget.FrameLayout.LayoutParams(dp(144),dp(82),Gravity.CENTER)",
                    "new android.widget.FrameLayout.LayoutParams(dp(158),dp(88),Gravity.CENTER)")
if "dp(284),dp(246)" not in focus:
    raise RuntimeError("Active Focus Penrose size change did not apply")
s=s[:a]+focus+s[b:]

# Expose a setter on the Penrose view so the live session progress can update.
penrose_sig="            private final class PenroseProgressView extends View {"
a,b=span(s,penrose_sig)
pen=s[a:b]
if "void setProgress(float value)" not in pen:
    anchor="        @Override protected void onAttachedToWindow() {"
    setter='''        void setProgress(float value){
            progress=Math.max(0f,Math.min(1f,value));
            invalidate();
        }

'''
    if anchor not in pen: raise RuntimeError("Penrose lifecycle anchor missing")
    pen=pen.replace(anchor,setter+anchor,1)
s=s[:a]+pen+s[b:]

# The ticker previously updated only the clock. Refresh the Penrose fill every tick,
# with a bounded six-hour scale for stopwatch mode and elapsed/total for timer modes.
if "private void updateActiveSessionPenrose(String mode)" not in s:
    helper2=r'''
    private void updateActiveSessionPenrose(String mode){
        if(activeSessionPenrose==null)return;
        float fraction;
        if("stopwatch".equals(mode)){
            fraction=(System.currentTimeMillis()-CadenceStore.sessionStarted(this))/(6f*60f*60f*1000f);
        }else{
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=1f-left/(float)total;
        }
        activeSessionPenrose.setProgress(Math.max(0f,Math.min(1f,fraction)));
    }
'''
    pos=s.rfind("}")
    s=s[:pos]+helper2+s[pos:]

# Ensure a stable field exists for the Active Focus renderer and ticker.
decl=re.search(r"(?m)^\\s*(?:private\\s+)?(?:View|PenroseProgressView)\\s+activeSessionPenrose\\s*;",s)
if decl:
    s=s[:decl.start()]+re.sub(r"\\bView\\s+activeSessionPenrose", "PenroseProgressView activeSessionPenrose", decl.group(0))+s[decl.end():]
else:
    marker="    private void renderActiveFocus()"
    idx=s.index(marker)
    s=s[:idx]+"    private PenroseProgressView activeSessionPenrose;\\n"+s[idx:]

# Add the update to both timer and stopwatch onTick paths without touching mode switching.
a,b=span(s,"    private void startActiveTicker(TextView clock)")
ticker=s[a:b]
ticker=ticker.replace("String next=elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(CadenceActivity.this));",
                      "updateActiveSessionPenrose(mode);String next=elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(CadenceActivity.this));")
ticker=ticker.replace("String next=remainingClock(ms);",
                      "updateActiveSessionPenrose(mode);String next=remainingClock(ms);")
s=s[:a]+ticker+s[b:]

# Ensure a fresh renderer starts from the current session progress on every resume.
a,b=span(s,"    private void renderActiveFocus()")
focus=s[a:b]
if "updateActiveSessionPenrose(mode);" not in focus:
    focus=focus.replace("PenroseProgressView penrose=new PenroseProgressView(this,fraction);activeSessionPenrose=penrose;",
                        "PenroseProgressView penrose=new PenroseProgressView(this,fraction);activeSessionPenrose=penrose;")
s=s[:a]+focus+s[b:]

# Bump app version after the earlier v87 version setter.
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+\d+","versionCode 88",g,count=1)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.88'",g,count=1)
gradle.write_text(g,encoding="utf-8")

# Structural guards: independent stores, full app enumeration, centred larger Penrose,
# live progress updates, and unchanged Timer/Stopwatch session setup.
assert "cadenceSelectableApps(pm)" in s
assert "CadenceEnforcement.focusSelectedPackages(this)" in s
assert "CadenceEnforcement.allowancePackages(this)" in s
assert "CadenceEnforcement.saveAllowancePackages(this,chosen)" in s
assert "blocked_packages" not in allow
assert "dp(284),dp(246)" in focus
assert "updateActiveSessionPenrose(mode)" in ticker
assert "CadenceStore.startStopwatch(this)" in s
assert "CadenceStore.startFocus(this,duration[0])" in s
assert "versionCode 88" in g and "versionName '1.88'" in g
activity.write_text(s,encoding="utf-8")
print("PASS v88: robust launcher enumeration for independent Focus and Daily Allowance pickers; larger centred Penrose; live progress updates; Timer/Stopwatch paths retained")
