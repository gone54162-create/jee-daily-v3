from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a)
    depth=0
    quoted=False
    escaped=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quoted:
            if escaped: escaped=False
            elif ch=="\\": escaped=True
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

# Android 11+ package visibility: app selection is a core app-blocking feature.
manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8").replace("\\n","\n")
root='<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
if "android.permission.QUERY_ALL_PACKAGES" not in m:
    if root not in m: raise RuntimeError("Manifest root tag not found")
    m=m.replace(root,root+'\n    <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES" />',1)
if "<queries>" not in m:
    m=m.replace("<application",'<queries><intent><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent></queries>\n    <application',1)
ET.fromstring(m)
manifest.write_text(m,encoding="utf-8")

# Enumerate launcher activities (not package-index guesses), deduplicate by stable
# package name, and use installed ApplicationInfo only as a fallback.
helper=r'''
    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps(android.content.pm.PackageManager pm){
        java.util.LinkedHashMap<String,android.content.pm.ApplicationInfo> found=new java.util.LinkedHashMap<>();
        android.content.Intent launcher=new android.content.Intent(android.content.Intent.ACTION_MAIN);
        launcher.addCategory(android.content.Intent.CATEGORY_LAUNCHER);
        try{
            for(android.content.pm.ResolveInfo ri:pm.queryIntentActivities(launcher,android.content.pm.PackageManager.MATCH_ALL)){
                if(ri==null||ri.activityInfo==null||ri.activityInfo.applicationInfo==null)continue;
                android.content.pm.ApplicationInfo info=ri.activityInfo.applicationInfo;
                if(info.packageName==null||info.packageName.equals(getPackageName()))continue;
                found.putIfAbsent(info.packageName,info);
            }
        }catch(Exception ignored){}
        try{
            for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(android.content.pm.PackageManager.MATCH_ALL)){
                if(info==null||info.packageName==null||info.packageName.equals(getPackageName()))continue;
                if((info.flags&android.content.pm.ApplicationInfo.FLAG_INSTALLED)==0)continue;
                if(pm.getLaunchIntentForPackage(info.packageName)!=null)found.putIfAbsent(info.packageName,info);
            }
        }catch(Exception ignored){}
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>(found.values());
        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        return apps;
    }
'''
sig="    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps("
if sig in s:
    s=replace_method(s,sig,helper)
else:
    s=s[:s.rfind("}")]+helper+s[s.rfind("}"):]

# Both pickers must use the same complete app list, while retaining separate stores.
for sig in ("    private void renderFocusApps()","    private void renderAllowanceApps()"):
    a,b=span(s,sig)
    body=s[a:b]
    if "cadenceSelectableApps(pm)" not in body:
        raise RuntimeError("Picker is not wired to launcher discovery: "+sig)
    if "check.setTag(pkg)" not in body:
        raise RuntimeError("Checkbox package identity tag missing: "+sig)
    if "cb.getTag() instanceof String" not in body:
        raise RuntimeError("Picker does not save the selected checkbox package: "+sig)
    s=s[:a]+body+s[b:]

# Rebuild the Active Focus dial around the full available width. The previous
# 284x246 view was wider than its padded parent and therefore clipped/off-centre.
a,b=span(s,"    private void renderActiveFocus()")
focus=s[a:b]
# Remove any previous horizontal inset that made the Penrose viewport wider than its parent.
focus,n=re.subn(r"content\\.setPadding\\([^;]+\\);", "content.setPadding(0,dp(14),0,dp(20));", focus, count=1)
if n==0:
    focus=focus.replace("{", "{\\n        content.setPadding(0,dp(14),0,dp(20));", 1)
if "content.setGravity(Gravity.CENTER_HORIZONTAL)" not in focus:
    focus=focus.replace("content.setPadding(0,dp(14),0,dp(20));",
                        "content.setPadding(0,dp(14),0,dp(20));content.setGravity(Gravity.CENTER_HORIZONTAL);",1)
focus=focus.replace("new android.widget.FrameLayout.LayoutParams(dp(284),dp(246),Gravity.CENTER)",
                    "new android.widget.FrameLayout.LayoutParams(-1,dp(286),Gravity.CENTER)")
focus=focus.replace("content.addView(dial,m(-1,dp(258),0,0,0,4));",
                    "content.addView(dial,m(-1,dp(296),0,0,0,6));")
focus=focus.replace("new android.widget.FrameLayout.LayoutParams(dp(158),dp(88),Gravity.CENTER)",
                    "new android.widget.FrameLayout.LayoutParams(dp(176),dp(96),Gravity.CENTER)")
if "new android.widget.FrameLayout.LayoutParams(-1,dp(286),Gravity.CENTER)" not in focus:
    raise RuntimeError("Responsive Penrose viewport dimensions were not applied")
if "content.setPadding(0,dp(14),0,dp(20))" not in focus:
    raise RuntimeError("Active Focus horizontal clipping was not removed")
if "activeSessionPenrose=penrose" not in focus or "PenroseProgressView" not in focus:
    raise RuntimeError("Live Penrose renderer binding missing")
s=s[:a]+focus+s[b:]

# Confirm the timer and stopwatch still update the same session state.
a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
for token in ("CadenceStore.startStopwatch(this)","CadenceStore.startFocus(this,duration[0])"):
    if token not in sheet: raise RuntimeError("Timer/Stopwatch start path missing: "+token)
for token in ("CadenceEnforcement.focusSelectedPackages(this)","CadenceEnforcement.allowancePackages(this)"):
    if token not in s: raise RuntimeError("Independent picker storage missing: "+token)

gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g,n1=re.subn(r"versionCode\s+\d+","versionCode 91",g,count=1)
g,n2=re.subn(r"versionName\s+(['\"])[^'\"]+\1","versionName '1.91'",g,count=1)
if n1!=1 or n2!=1: raise RuntimeError("Could not bump app version to 1.91")
gradle.write_text(g,encoding="utf-8")
activity.write_text(s,encoding="utf-8")
print("PASS v91: QUERY_ALL_PACKAGES manifest visibility; launcher-query enumeration; package-bound checkbox persistence; independent Focus/Allowance stores; full-width centred live Penrose viewport; Timer/Stopwatch paths preserved")
