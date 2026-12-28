from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a); depth=0; quote=False; esc=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quote:
            if esc: esc=False
            elif ch=="\\": esc=True
            elif ch=='"': quote=False
            continue
        if ch=='"': quote=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return a,i+1
    raise RuntimeError("Unclosed method: "+signature)

def replace_method(src, signature, replacement):
    a,b=span(src,signature)
    return src[:a]+replacement+src[b:]

# Keep the user's existing session-only app chooser and Blocks page separate.
# Make Android 11+ expose all installed packages to that existing chooser.
manifest=Path("app/src/main/AndroidManifest.xml")
m=manifest.read_text(encoding="utf-8")
if "android.permission.QUERY_ALL_PACKAGES" not in m:
    m=m.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\\n    <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES" />',1)
manifest.write_text(m,encoding="utf-8")

# Fix mode persistence at the source of truth. The old sheet recreated mode={0}
# each time it reopened, so Timer/Stopwatch visually selected but reset to Pomodoro.
a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
sheet=sheet.replace("final int[] mode={0},focus={25},rest={5},duration={60};",
'''final int[] mode={Math.max(0,Math.min(2,getSharedPreferences("cadence_v4",MODE_PRIVATE).getInt("session_setup_mode",0)))},focus={25},rest={5},duration={60};''')
sheet=sheet.replace("mode[0]=selectedMode;getSharedPreferences(\"cadence_v4\",MODE_PRIVATE).edit().putInt(\"session_setup_mode\",selectedMode).apply();",
                    "mode[0]=selectedMode;getSharedPreferences(\"cadence_v4\",MODE_PRIVATE).edit().putInt(\"session_setup_mode\",selectedMode).apply();")
if "session_setup_mode" not in sheet:
    raise RuntimeError("Session mode selection does not persist the selected mode")
for token in ('if(mode[0]==0)CadenceStore.startPomodoro(this,focus[0],shortBreak[0],longBreak[0],cycles[0]);',
              'else if(mode[0]==1)CadenceStore.startFocus(this,duration[0]);',
              'else CadenceStore.startStopwatch(this);'):
    if token not in sheet: raise RuntimeError("Missing start branch: "+token)
s=s[:a]+sheet+s[b:]

# Anchor the control cluster to the bottom of the usable viewport. ScrollView already
# uses fillViewport=true; a weighted spacer therefore expands only the empty gap.
a,b=span(s,"    private void renderActiveFocus()")
focus=s[a:b]
anchor='''        LinearLayout tools=new LinearLayout(this);tools.setOrientation(LinearLayout.HORIZONTAL);tools.setGravity(Gravity.CENTER);'''
if anchor not in focus: raise RuntimeError("Active Focus toolbar anchor missing")
if "focusBottomSpacer" not in focus:
    focus=focus.replace(anchor,'''        View focusBottomSpacer=new View(this);
        focusBottomSpacer.setMinimumHeight(dp(12));
        content.addView(focusBottomSpacer,new LinearLayout.LayoutParams(1,0,1f));
''' + anchor,1)
# Keep the three icons directly above the two bottom action tiles.
tools_pos=focus.index(anchor)
actions_pos=focus.index("LinearLayout actions=new LinearLayout(this)")
if not tools_pos < actions_pos: raise RuntimeError("Focus toolbar/actions order invalid")
s=s[:a]+focus+s[b:]

# Apply Cadence styling to NumberPicker wheels used by duration, cycle and break selectors.
helper=r'''
    private void styleCadenceNumberPicker(android.widget.NumberPicker picker){
        picker.setBackgroundColor(android.graphics.Color.TRANSPARENT);
        picker.setWrapSelectorWheel(false);
        try{
            java.lang.reflect.Field divider=android.widget.NumberPicker.class.getDeclaredField("mSelectionDivider");
            divider.setAccessible(true);
            android.graphics.drawable.GradientDrawable line=new android.graphics.drawable.GradientDrawable();
            line.setColor(0xff765b91);line.setCornerRadius(dp(2));
            divider.set(picker,line);
            java.lang.reflect.Field height=android.widget.NumberPicker.class.getDeclaredField("mSelectionDividerHeight");
            height.setAccessible(true);height.setInt(picker,dp(1));
        }catch(Exception ignored){}
        for(int i=0;i<picker.getChildCount();i++){
            View child=picker.getChildAt(i);
            if(child instanceof android.widget.EditText){
                android.widget.EditText value=(android.widget.EditText)child;
                value.setTextColor(0xfff3eaff);value.setTextSize(20);
                value.setGravity(Gravity.CENTER);value.setBackgroundColor(android.graphics.Color.TRANSPARENT);
                value.setPadding(dp(4),0,dp(4),0);
            }
        }
    }
'''
if "private void styleCadenceNumberPicker(" not in s:
    pos=s.rfind("}")
    s=s[:pos]+helper+s[pos:]
s=s.replace("android.widget.NumberPicker hp=new android.widget.NumberPicker(this);",
            "android.widget.NumberPicker hp=new android.widget.NumberPicker(this);styleCadenceNumberPicker(hp);")
s=s.replace("android.widget.NumberPicker mp=new android.widget.NumberPicker(this);",
            "android.widget.NumberPicker mp=new android.widget.NumberPicker(this);styleCadenceNumberPicker(mp);")
# Apply the same wheel styling to any additional Pomodoro long-break/cycle pickers introduced
# by the preceding feature patch. Avoid touching already styled declarations.
s=re.sub(r"android\.widget\.NumberPicker (\\w+) = new android\.widget\.NumberPicker\\(this\\);",
         r"android.widget.NumberPicker \\1 = new android.widget.NumberPicker(this);styleCadenceNumberPicker(\\1);",s)

# Give the custom minute selector the same dark-glass surface and purple accents.
pick_a,pick_b=span(s,"    private void pickMinutes(")
pick=s[pick_a:pick_b]
if "styleCadenceNumberPicker(hp)" not in pick or "styleCadenceNumberPicker(mp)" not in pick:
    raise RuntimeError("Cadence wheel styling was not applied to the duration selector")
s=s[:pick_a]+pick+s[pick_b:]

# Version bump is performed here, after all earlier legacy version setters.
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g=re.sub(r"versionCode\\s+\\d+","versionCode 86",g,count=1)
g=re.sub(r"""versionName\s+['"][^'"]+['"]""","versionName '1.86'",g,count=1)
gradle.write_text(g,encoding="utf-8")

# Structural checks: mode state persists, all three branches remain distinct, and
# session-only chooser is separate from the general Blocks renderer.
a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
assert 'getInt("session_setup_mode",0)' in sheet
assert 'putInt("session_setup_mode",selectedMode)' in sheet
assert 'CadenceStore.startStopwatch(this)' in sheet
a,b=span(s,"    private void renderActiveFocus()")
focus=s[a:b]
assert focus.index("focusBottomSpacer") < focus.index("LinearLayout tools=") < focus.index("LinearLayout actions=")
assert 'focusIconOnly("◈","Scene")' in focus and 'focusIconOnly("♫","Sound")' in focus
assert "private void renderFocusApps()" in s
assert "private void renderApps()" in s
assert "QUERY_ALL_PACKAGES" in m
assert "private void styleCadenceNumberPicker(" in s
assert "versionCode 86" in g and "versionName '1.86'" in g
activity.write_text(s,encoding="utf-8")
print("PASS v86: bottom-anchored Active Focus controls; full installed-package visibility for session-only chooser; persistent Timer/Stopwatch mode; Cadence-styled number wheels")
