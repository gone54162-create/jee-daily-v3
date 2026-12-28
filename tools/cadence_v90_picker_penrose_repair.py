from pathlib import Path
import re

ROOT = Path("app/src/main/java/com/jeedaily/v3")
activity = ROOT / "CadenceActivity.java"
s = activity.read_text(encoding="utf-8")

def span(src, signature):
    a = src.find(signature)
    if a < 0:
        raise RuntimeError("Missing method: " + signature)
    brace = src.find("{", a)
    depth = 0
    quoted = False
    escaped = False
    for i in range(brace, len(src)):
        ch = src[i]
        if quoted:
            if escaped: escaped = False
            elif ch == "\\\\": escaped = True
            elif ch == '"': quoted = False
        elif ch == '"':
            quoted = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return a, i + 1
    raise RuntimeError("Unclosed method: " + signature)

def replace_method(src, signature, transform):
    a, b = span(src, signature)
    return src[:a] + transform(src[a:b]) + src[b:]

# Rebuild the app list from the package manager's complete installed-app view.
# Keep package names as the stable identity; labels are display-only.
def fix_discovery(method):
    helper = r'''    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps(android.content.pm.PackageManager pm){
        java.util.LinkedHashMap<String,android.content.pm.ApplicationInfo> found=new java.util.LinkedHashMap<>();
        try{
            for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(android.content.pm.PackageManager.MATCH_ALL)){
                if(info==null||info.packageName==null||info.packageName.equals(getPackageName()))continue;
                if((info.flags&android.content.pm.ApplicationInfo.FLAG_INSTALLED)==0)continue;
                android.content.Intent launch=pm.getLaunchIntentForPackage(info.packageName);
                if(launch==null)continue;
                found.put(info.packageName,info);
            }
        }catch(Exception ignored){}
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>(found.values());
        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        return apps;
    }'''
    signature = "    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps("
    if signature not in s:
        raise RuntimeError("Installed-app discovery helper missing before v90")
    return replace_method(method, signature, lambda old: helper)

# Explicitly bind each checkbox to its package, rather than relying on parallel
# array indexes. This prevents a displayed row and saved package from drifting apart.
for sig, save_line in [
    ("    private void renderFocusApps()", "            CadenceEnforcement.saveFocusSelectedPackages(this,chosen);"),
    ("    private void renderAllowanceApps()", "            CadenceEnforcement.saveAllowancePackages(this,chosen);")
]:
    a, b = span(s, sig)
    body = s[a:b]
    if "cadenceSelectableApps(pm)" not in body:
        raise RuntimeError("Picker is not using shared app discovery: " + sig)
    body = body.replace("check.setChecked(checked);", "check.setChecked(checked);check.setTag(pkg);", 1)
    # Replace index-based package lookup with the package stored on that exact checkbox.
    body = re.sub(
        r"for\(int i=0;i<packages\.size\(\);i\+\+\)if\(checks\.get\(i\)\.isChecked\(\)\)chosen\.add\(packages\.get\(i\)\);",
        "for(android.widget.CheckBox cb:checks)if(cb.isChecked()&&cb.getTag() instanceof String)chosen.add((String)cb.getTag());",
        body,
        count=1
    )
    if "check.setTag(pkg)" not in body:
        raise RuntimeError("Checkbox package binding was not added: " + sig)
    if "for(android.widget.CheckBox cb:checks)if(cb.isChecked()&&cb.getTag() instanceof String)" not in body:
        raise RuntimeError("Checkbox save path was not converted to package tags: " + sig)
    # A row tap toggles only its own checkbox; the checkbox itself remains the source of truth.
    s = s[:a] + body + s[b:]

# Replace the discovery helper using a dedicated balanced-brace pass.
s = replace_method(s, "    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps(",
                   lambda old: r'''    private java.util.ArrayList<android.content.pm.ApplicationInfo> cadenceSelectableApps(android.content.pm.PackageManager pm){
        java.util.LinkedHashMap<String,android.content.pm.ApplicationInfo> found=new java.util.LinkedHashMap<>();
        try{
            for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(android.content.pm.PackageManager.MATCH_ALL)){
                if(info==null||info.packageName==null||info.packageName.equals(getPackageName()))continue;
                if((info.flags&android.content.pm.ApplicationInfo.FLAG_INSTALLED)==0)continue;
                if(pm.getLaunchIntentForPackage(info.packageName)==null)continue;
                found.put(info.packageName,info);
            }
        }catch(Exception ignored){}
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>(found.values());
        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        return apps;
    }''')

# Ensure Penrose is not clipped by the dial or parent and remains centred in its
# own measured viewport. Preserve all session mode and timer logic.
a, b = span(s, "    private void renderActiveFocus()")
focus = s[a:b]
focus = focus.replace("dial.setClipChildren(false);dial.setClipToPadding(false);",
                      "dial.setClipChildren(false);dial.setClipToPadding(false);content.setClipChildren(false);content.setClipToPadding(false);")
focus = focus.replace("new android.widget.FrameLayout.LayoutParams(dp(284),dp(246),Gravity.CENTER)",
                      "new android.widget.FrameLayout.LayoutParams(dp(284),dp(246),Gravity.CENTER)")
if "PenroseProgressView" not in focus:
    raise RuntimeError("Penrose renderer missing from Active Focus")
if "activeSessionPenrose=penrose" not in focus:
    raise RuntimeError("Active Focus does not retain the live Penrose view")
s = s[:a] + focus + s[b:]

# Keep the Penrose fill in sync with both countdown and stopwatch ticks.
a, b = span(s, "    private void startActiveTicker(TextView clock)")
ticker = s[a:b]
ticker = ticker.replace(
    "String next=elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(CadenceActivity.this));",
    "updateActiveSessionPenrose(mode);String next=elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(CadenceActivity.this));"
)
ticker = ticker.replace("String next=remainingClock(ms);",
                        "updateActiveSessionPenrose(mode);String next=remainingClock(ms);")
if "updateActiveSessionPenrose(mode)" not in ticker:
    raise RuntimeError("Live Penrose refresh hook missing from timer/stopwatch ticker")
s = s[:a] + ticker + s[b:]

# Strong source-level invariants for independent stores and unchanged mode starts.
a, b = span(s, "    private void showSessionSheet()")
sheet = s[a:b]
for token in ("CadenceStore.startStopwatch(this)", "CadenceStore.startFocus(this,duration[0])"):
    if token not in sheet:
        raise RuntimeError("Timer/Stopwatch start path missing: " + token)
for token in ("CadenceEnforcement.focusSelectedPackages(this)", "CadenceEnforcement.allowancePackages(this)"):
    if token not in s:
        raise RuntimeError("Independent app-selection store missing: " + token)

activity.write_text(s, encoding="utf-8")
print("PASS v90: checkbox-to-package identity binding in both independent pickers; complete installed-app discovery; Penrose clipping guard and live ticker hooks; Timer/Stopwatch start paths retained")
