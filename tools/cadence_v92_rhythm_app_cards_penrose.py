from pathlib import Path
import re

activity=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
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

def method(src,signature):
    a,b=span(src,signature)
    return a,b,src[a:b]

# The Blocks page remains responsible for usage summaries, allowance rows/editing,
# and feed switches. Move only the two app-selection entry cards into session setup.
a,b,blocks=method(s,"    private void renderBlocks()")
lines=blocks.splitlines()
kept=[]
removed_focus=False
removed_allowance=False
for line in lines:
    low=line.lower()
    if "choose apps for daily allowances" in low:
        removed_allowance=True
        continue
    if "choose distracting apps" in low:
        removed_focus=True
        continue
    if ('navcard("choose apps"' in low or 'navcard("choose apps to block"' in low):
        removed_focus=True
        continue
    kept.append(line)
blocks="\n".join(kept)
if not removed_allowance:
    raise RuntimeError("Daily allowance picker card not found on Blocks page")
if not removed_focus:
    raise RuntimeError("Distracting/Focus picker card not found on Blocks page")
s=s[:a]+blocks+s[b:]

# Put both animated setup cards inside the Choose Your Rhythm dialog, after the
# mode-specific duration controls and before strict/home-screen protections.
a,b,sheet=method(s,"    private void showSessionSheet()")
focus_row='''        TextView focusApps=optionRow("Apps to block for this session","CHOOSE APPS  ›");
        focusApps.setOnClickListener(v->{dialog.dismiss();show("focus_apps");});
        panel.addView(focusApps,m(-1,dp(48),0,dp(10),0,0));
'''
if focus_row not in sheet: raise RuntimeError("Existing Focus app row not found in rhythm dialog")
cards=r'''
        TextView appRulesLabel=section("APP RULES");
        panel.addView(appRulesLabel,m(-1,-2,0,dp(10),0,7));
        View focusAppsCard=animateBlockCard(navCard(
            "Choose apps to block",
            "Pick the apps Cadence should restrict during Focus sessions.",
            ()->{dialog.dismiss();CadenceUiSounds.play(this,"select");show("focus_apps");}
        ),80);
        panel.addView(focusAppsCard,m(-1,-2,0,0,0,7));
        View allowanceAppsCard=animateBlockCard(navCard(
            "Choose daily allowance apps",
            "Set independent daily time limits without changing app categories or Focus selections.",
            ()->{dialog.dismiss();CadenceUiSounds.play(this,"select");show("allowance_apps");}
        ),155);
        panel.addView(allowanceAppsCard,m(-1,-2,0,0,0,2));
'''
sheet=sheet.replace(focus_row,cards,1)
s=s[:a]+sheet+s[b:]

# Correct the Penrose's visual balance: reduce the drawn triangle slightly and
# lower its frame within the available central area; timer text remains centred
# in the triangle's own frame and live progress callbacks remain untouched.
a,b,focus=method(s,"    private void renderActiveFocus()")
focus=focus.replace(
    "new android.widget.FrameLayout.LayoutParams(-1,dp(286),Gravity.CENTER)",
    "new android.widget.FrameLayout.LayoutParams(dp(270),dp(234),Gravity.CENTER)",1)
# Fallback for source variants that still carry the pre-v91 dimensions.
focus=focus.replace(
    "new android.widget.FrameLayout.LayoutParams(dp(284),dp(246),Gravity.CENTER)",
    "new android.widget.FrameLayout.LayoutParams(dp(270),dp(234),Gravity.CENTER)",1)
focus=focus.replace(
    "content.addView(dial,m(-1,dp(296),0,0,0,6));",
    "content.addView(dial,m(-1,dp(278),0,dp(8),0,6));",1)
if "new android.widget.FrameLayout.LayoutParams(dp(270),dp(234),Gravity.CENTER)" not in focus:
    raise RuntimeError("Penrose inner geometry was not resized")
if "content.addView(dial,m(-1,dp(278),0,dp(8),0,6));" not in focus:
    raise RuntimeError("Penrose vertical alignment was not adjusted")
if "PenroseProgressView" not in focus or "activeSessionPenrose=penrose" not in focus:
    raise RuntimeError("Live Penrose view binding missing")
s=s[:a]+focus+s[b:]

# Bump the next APK revision.
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g,n1=re.subn(r"versionCode\s+\d+","versionCode 92",g,count=1)
g,n2=re.subn(r"versionName\s+(['\"])[^'\"]+\1","versionName '1.92'",g,count=1)
if n1!=1 or n2!=1: raise RuntimeError("Could not set v1.92 metadata")
gradle.write_text(g,encoding="utf-8")
activity.write_text(s,encoding="utf-8")

# Structural invariants: cards occur only in the session sheet, while Blocks
# retains the allowance editor and short-form controls.
_,_,blocks=method(s,"    private void renderBlocks()")
_,_,sheet=method(s,"    private void showSessionSheet()")
assert "Choose apps to block" not in blocks
assert "Choose daily allowance apps" not in blocks
assert "INDIVIDUAL DAILY ALLOWANCES" in blocks
assert "showAppAllowanceDialog" in blocks
assert "Choose apps to block" in sheet and "show(\"focus_apps\")" in sheet
assert "Choose daily allowance apps" in sheet and "show(\"allowance_apps\")" in sheet
assert "animateBlockCard(navCard(" in sheet
assert "CadenceStore.startStopwatch(this)" in sheet
assert "CadenceStore.startFocus(this,duration[0])" in sheet
print("PASS v92: both app selection cards relocated to Choose Your Rhythm with matching entrance/touch animation; Blocks retains allowance list/edit and feed controls; Penrose resized and lowered; timer modes preserved")
