from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a); depth=0; quoted=False; escaped=False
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

def method(src, signature):
    a,b=span(src,signature)
    return a,b,src[a:b]

# Normalize the literal backslash-n left by the older manifest patch and ensure
# package visibility is declared before building.
manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8").replace("\\n","\n")
if "android.permission.QUERY_ALL_PACKAGES" not in m:
    m=m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n    <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES" />',1)
if "<queries>" not in m:
    m=m.replace("<application",'<queries><intent><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent></queries>\n    <application',1)
ET.fromstring(m)
manifest.write_text(m,encoding="utf-8")

# A single app-discovery implementation feeds two independent selection stores.
helper_sig="    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps("
helper=r'''
    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps(android.content.pm.PackageManager pm){
        java.util.LinkedHashMap<String,android.content.pm.ApplicationInfo> found=new java.util.LinkedHashMap<>();
        android.content.Intent launcher=new android.content.Intent(android.content.Intent.ACTION_MAIN);
        launcher.addCategory(android.content.Intent.CATEGORY_LAUNCHER);
        try{
            for(android.content.pm.ResolveInfo ri:pm.queryIntentActivities(launcher,android.content.pm.PackageManager.MATCH_ALL)){
                if(ri==null||ri.activityInfo==null||ri.activityInfo.applicationInfo==null)continue;
                android.content.pm.ApplicationInfo info=ri.activityInfo.applicationInfo;
                if(info.packageName!=null&&!info.packageName.equals(getPackageName()))found.put(info.packageName,info);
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
if helper_sig in s:
    a,b=span(s,helper_sig)
    s=s[:a]+helper+s[b:]
else:
    s=s[:s.rfind("}")]+helper+s[s.rfind("}"):]

for signature in ("    private void renderFocusApps()","    private void renderAllowanceApps()"):
    a,b,body=method(s,signature)
    if "cadenceSelectableApps(pm)" not in body:
        body=re.sub(
            r"android\.content\.pm\.PackageManager pm=getPackageManager\(\);\s*java\.util\.ArrayList<android\.content\.pm\.ApplicationInfo> apps=new java\.util\.ArrayList<>\(\);.*?java\.util\.Collections\.sort\(apps,.*?\);",
            "android.content.pm.PackageManager pm=getPackageManager();\n        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=cadenceSelectableApps(pm);",
            body,count=1,flags=re.S)
    if "cadenceSelectableApps(pm)" not in body:
        raise RuntimeError("Installed-app discovery not wired into "+signature)
    s=s[:a]+body+s[b:]

# The page is already inside the app's main ScrollView. Remove the nested fixed-height
# scroller that was clipping Daily Allowance rows on some display sizes.
a,b,allow=method(s,"    private void renderAllowanceApps()")
allow=re.sub(
    r"android\.widget\.ScrollView scroll=new android\.widget\.ScrollView\(this\);scroll\.setFillViewport\((?:true|false)\);(?:scroll\.setNestedScrollingEnabled\(false\);)?scroll\.addView\(list\);\s*content\.addView\(scroll,m\(-1,dp\(430\),0,0,0,8\)\);",
    "content.addView(list,m(-1,-2,0,0,0,8));",
    allow,count=1)
if "scroll.addView(list)" in allow or "content.addView(scroll" in allow:
    raise RuntimeError("Daily Allowance nested scroll container was not removed")
if "CadenceEnforcement.allowancePackages(this)" not in allow:
    raise RuntimeError("Daily Allowance lost its independent saved selection")
if "CadenceEnforcement.saveAllowancePackages(this,chosen)" not in allow:
    raise RuntimeError("Daily Allowance lost its independent save path")
s=s[:a]+allow+s[b:]

# Keep the approved larger Penrose centred; do not alter session-mode selection.
a,b,focus=method(s,"    private void renderActiveFocus()")
focus=focus.replace("new android.widget.FrameLayout.LayoutParams(dp(258),dp(214),Gravity.CENTER)",
                    "new android.widget.FrameLayout.LayoutParams(dp(284),dp(246),Gravity.CENTER)")
focus=focus.replace("content.addView(dial,m(-1,dp(222),0,0,0,2));",
                    "content.addView(dial,m(-1,dp(258),0,0,0,4));")
focus=focus.replace("new android.widget.FrameLayout.LayoutParams(dp(144),dp(82),Gravity.CENTER)",
                    "new android.widget.FrameLayout.LayoutParams(dp(158),dp(88),Gravity.CENTER)")
if "dp(284),dp(246)" not in focus:
    raise RuntimeError("Active Focus Penrose is not using the approved larger geometry")
s=s[:a]+focus+s[b:]

a,b,allow=method(s,"    private void renderAllowanceApps()")
assert "cadenceSelectableApps(pm)" in allow
assert "CadenceEnforcement.allowancePackages(this)" in allow
assert "CadenceEnforcement.saveAllowancePackages(this,chosen)" in allow
assert "scroll.addView(list)" not in allow
a,b,focus_picker=method(s,"    private void renderFocusApps()")
assert "cadenceSelectableApps(pm)" in focus_picker
assert "CadenceEnforcement.focusSelectedPackages(this)" in focus_picker
assert "CadenceEnforcement.saveFocusSelectedPackages(this,chosen)" in focus_picker
a,b,sheet=method(s,"    private void showSessionSheet()")
assert "CadenceStore.startStopwatch(this)" in sheet
assert "CadenceStore.startFocus(this,duration[0])" in sheet
assert "updateActiveSessionPenrose(mode)" in s

gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+\d+","versionCode 89",g,count=1)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.89'",g,count=1)
gradle.write_text(g,encoding="utf-8")
activity.write_text(s,encoding="utf-8")
print("PASS v89: manifest XML validated; launcher app discovery shared by independent pickers; Daily Allowance uses main scroll layout; larger centred Penrose; Timer/Stopwatch paths preserved")
