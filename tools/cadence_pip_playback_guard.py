from pathlib import Path
import re

p = Path("app/src/main/java/com/jeedaily/v3/CadenceAccessibilityService.java")
s = p.read_text(encoding="utf-8")

old = '''    private void inspectAdvancedWindows(){
        if(!CadenceStore.focusActive(this)||"stopwatch".equals(CadenceStore.sessionMode(this))){removeProtectionOverlay();return;}
        android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean split=p.getBoolean("advanced_block_split",false),floating=p.getBoolean("advanced_block_windows",false);
        if(!split&&!floating){removeProtectionOverlay();return;}
        Set<String> selected=CadenceEnforcement.selectedPackages(this);if(selected.isEmpty()){removeProtectionOverlay();return;}
'''
new = '''    private void inspectAdvancedWindows(){
        boolean focus=CadenceStore.focusActive(this)&&!"stopwatch".equals(CadenceStore.sessionMode(this));
        android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean split=focus&&p.getBoolean("advanced_block_split",false),floating=focus&&p.getBoolean("advanced_block_windows",false);
        Set<String> selected=CadenceEnforcement.selectedPackages(this);
        if(selected.isEmpty()){removeProtectionOverlay();return;}
'''
if old not in s:
    raise SystemExit("window inspection entry anchor missing")
s = s.replace(old, new, 1)

old = '''            boolean splitHit=split&&isSplit;
            boolean floatHit=floating&&!isSplit&&isFloating(r);
            if(splitHit||floatHit){showProtection(pkg,r,splitHit?"Split-screen restriction":"Floating-window restriction");return;}
'''
new = '''            boolean splitHit=split&&isSplit;
            boolean floatHit=floating&&!isSplit&&isFloating(r);
            // A blocked app can keep its media session alive in Android PiP after
            // Cadence has opened the blocked screen. Cover that app window too.
            boolean policyBlocked=CadenceEnforcement.blockingReason(this,pkg,
                YOUTUBE.equals(pkg)&&isShortsPlayerVisible())!=null;
            if(policyBlocked||splitHit||floatHit){
                String reason=policyBlocked?"Playback blocked during Focus":
                    (splitHit?"Split-screen restriction":"Floating-window restriction");
                showProtection(pkg,r,reason);return;
            }
'''
if old not in s:
    raise SystemExit("window policy anchor missing")
s = s.replace(old, new, 1)

if "boolean policyBlocked=CadenceEnforcement.blockingReason(this,pkg," not in s:
    raise SystemExit("PiP policy verification failed")
if "if(!split&&!floating){removeProtectionOverlay();return;}" in s:
    raise SystemExit("Old early-return still disables PiP guard")
p.write_text(s, encoding="utf-8")

g = Path("app/build.gradle")
t = g.read_text(encoding="utf-8")
t, a = re.subn(r"versionCode\\s+\\d+", "versionCode 27", t, count=1)
t, b = re.subn(r"versionName\\s+'[^']+'", "versionName '1.26'", t, count=1)
if a != 1 or b != 1:
    raise SystemExit("Could not advance Cadence version to 1.26")
g.write_text(t, encoding="utf-8")
print("Added blocked-app playback-window guard and advanced Cadence to 1.26.")
