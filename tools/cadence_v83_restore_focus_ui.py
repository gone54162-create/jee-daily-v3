from pathlib import Path
import re

ROOT = Path("app/src/main/java/com/jeedaily/v3")
activity_path = ROOT / "CadenceActivity.java"
s = activity_path.read_text(encoding="utf-8")

def replace_method(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise RuntimeError("Missing method: " + signature)
    brace = src.find("{", start)
    depth = 0
    quoted = False
    escaped = False
    for i in range(brace, len(src)):
        ch = src[i]
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
            continue
        if ch == '"':
            quoted = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return src[:start] + replacement + src[i + 1:]
    raise RuntimeError("Unclosed method: " + signature)

# Restore the complete, approved Active Focus renderer. v81's broad text-removal
# routine could mistake a click-listener reference for the containing content view
# and remove the timer/dial along with the settings control.
active = r'''    private void renderActiveFocus() {
        CadenceDevicePolicy.enterFocusRestrictions(this);
        content.setPadding(dp(18),dp(12),dp(18),dp(22));
        String mode=CadenceStore.sessionMode(this);

        android.widget.FrameLayout header=new android.widget.FrameLayout(this);
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);
        heading.setGravity(Gravity.CENTER);heading.setPadding(0,0,dp(58),0);
        TextView brand=txt("CADENCE  ·  FOCUS ACTIVE",9,0xffd8c3ec,true);brand.setGravity(Gravity.CENTER);
        heading.addView(brand,m(-1,dp(20),0,0,0,5));
        TextView title=txt("Stay with the task.",22,WHITE,true);title.setGravity(Gravity.CENTER);
        heading.addView(title,m(-1,dp(34),0,0,0,3));
        TextView modeLabel=txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true);modeLabel.setGravity(Gravity.CENTER);
        heading.addView(modeLabel,m(-1,dp(17),0,0,0,0));
        header.addView(heading,new android.widget.FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));

        LinearLayout stack=new LinearLayout(this);stack.setOrientation(LinearLayout.VERTICAL);
        stack.setGravity(Gravity.CENTER);
        LinearLayout sceneControl=focusControl("◈","SCENE");
        LinearLayout musicControl=focusControl("♫","MUSIC");
        LinearLayout settingsControl=focusControl("⋮","SETTINGS");
        stack.addView(sceneControl,m(dp(48),dp(39),0,0,0,3));
        stack.addView(musicControl,m(dp(48),dp(39),0,0,0,3));
        stack.addView(settingsControl,m(dp(48),dp(39),0,0,0,0));
        android.widget.FrameLayout.LayoutParams stackLp=new android.widget.FrameLayout.LayoutParams(dp(50),dp(126),Gravity.RIGHT|Gravity.CENTER_VERTICAL);
        header.addView(stack,stackLp);
        content.addView(header,m(-1,dp(132),0,0,0,8));
        animateFocusControl(sceneControl,35);animateFocusControl(musicControl,85);animateFocusControl(settingsControl,135);
        sceneControl.setOnClickListener(v->{wobbleFocusControl(sceneControl);CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        musicControl.setOnClickListener(v->{wobbleFocusControl(musicControl);CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        settingsControl.setOnClickListener(v->{wobbleFocusControl(settingsControl);showActiveFocusSettings(settingsControl);});

        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        float fraction=.18f;
        if(!"stopwatch".equals(mode)){
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));
        }else{
            fraction=Math.max(0f,Math.min(1f,(System.currentTimeMillis()-CadenceStore.sessionStarted(this))/(6f*60f*60f*1000f)));
        }
        PenroseProgressView penrose=new PenroseProgressView(this,fraction);activeSessionPenrose=penrose;
        dial.setClipChildren(false);dial.setClipToPadding(false);
        dial.addView(penrose,new android.widget.FrameLayout.LayoutParams(dp(260),dp(218),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.setPadding(dp(3),dp(2),dp(3),dp(2));
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),29,WHITE,true);
        clock.setGravity(Gravity.CENTER);clock.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);clock.setSingleLine(true);
        clock.setMaxLines(1);clock.setIncludeFontPadding(false);
        clock.setAutoSizeTextTypeUniformWithConfiguration(13,29,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(clock,new LinearLayout.LayoutParams(-1,dp(39)));
        TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);
        caption.setGravity(Gravity.CENTER);caption.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);caption.setSingleLine(true);
        caption.setMaxLines(1);caption.setIncludeFontPadding(false);
        centre.addView(caption,new LinearLayout.LayoutParams(-1,dp(16)));
        dial.addView(centre,new android.widget.FrameLayout.LayoutParams(dp(142),dp(86),Gravity.CENTER));
        content.addView(dial,m(-1,dp(226),0,0,0,8));
        dial.setAlpha(0f);dial.setScaleX(.95f);dial.setScaleY(.95f);dial.setTranslationY(dp(9));
        dial.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setStartDelay(70).setDuration(390)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.48f)).start();

        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"One task. One session.",10,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,dp(20),0,0,0,10));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);

        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");
        content.addView(pause,m(-1,dp(52),0,dp(8),0,8));
        pause.setOnClickListener(v->{if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}CadenceDevicePolicy.leaveFocusRestrictions(this);show("active_focus");});
        Button end=button("End session");content.addView(end,m(-1,dp(48),0,dp(4),0,0));
        end.setOnClickListener(v->showEndFocusDialog());
        if(CadenceStore.strictMode(this)){
            end.setVisibility(View.GONE);
            content.addView(note("STRICT MODE IS ON · Normal exit is locked until the timer completes. Emergency override remains available."),m(-1,-2,0,dp(5),0,0));
            Button emergency=button("Emergency override");emergency.setBackground(bg(0xff49313b,16));emergency.setTextColor(0xffffdbe2);
            content.addView(emergency,m(-1,dp(46),0,dp(7),0,0));emergency.setOnClickListener(v->showEndFocusDialog());
        }
    }'''
s = replace_method(s, "    private void renderActiveFocus() {", active)

# Re-apply the exact branded category dialog from v82. This guards against any
# earlier legacy polish pass restoring the native Android AlertDialog afterwards.
import ast
v82_tree = ast.parse(Path("../tools/cadence_v82_focus_prestart_repair.py").read_text(encoding="utf-8"))
category_method = None
for node in ast.walk(v82_tree):
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "category_method" for t in node.targets):
        category_method = ast.literal_eval(node.value)
        break
if not category_method:
    raise RuntimeError("Could not recover the approved custom category selector from v82")
s = replace_method(s, "    private void showInlineCategoryPicker(String pkg) {", category_method)

# Confirm the category selector is the custom Cadence dialog, not Android's AlertDialog.
start = s.index("    private void showInlineCategoryPicker(String pkg)")
brace = s.index("{", start)
depth = 0
quoted = False
escaped = False
end = None
for i in range(brace, len(s)):
    ch = s[i]
    if quoted:
        if escaped: escaped = False
        elif ch == "\\": escaped = True
        elif ch == '"': quoted = False
        continue
    if ch == '"': quoted = True
    elif ch == "{": depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end is None:
    raise RuntimeError("Could not isolate category selector")
category = s[start:end]
if "new android.app.Dialog(this)" not in category:
    raise RuntimeError("Custom Cadence category selector missing")
if "AlertDialog" in category or "setSingleChoiceItems" in category:
    raise RuntimeError("Native Android category popup still present")

# Guard against regression: Focus renderer must retain its timer, Penrose and actions,
# and must not contain the per-session app chooser.
focus_start = s.index("    private void renderActiveFocus() {")
focus_brace = s.index("{", focus_start)
depth = 0
quoted = False
escaped = False
focus_end = None
for i in range(focus_brace, len(s)):
    ch = s[i]
    if quoted:
        if escaped: escaped = False
        elif ch == "\\": escaped = True
        elif ch == '"': quoted = False
        continue
    if ch == '"': quoted = True
    elif ch == "{": depth += 1
    elif ch == "}":
        depth -= 1
        if depth == 0:
            focus_end = i + 1
            break
focus = s[focus_start:focus_end]
for required in ("TIME REMAINING", "PenroseProgressView", "startActiveTicker(clock)", "Pause session", "End session"):
    if required not in focus:
        raise RuntimeError("Active Focus renderer missing " + required)
for forbidden in ("CHOOSE APPS TO BLOCK", "ACTIVE FOCUS BLOCK LIST", "focusSelectedPackages"):
    if forbidden in focus:
        raise RuntimeError("App chooser/block list leaked into running Focus renderer: " + forbidden)

activity_path.write_text(s, encoding="utf-8")
gradle = Path("app/build.gradle")
g = gradle.read_text(encoding="utf-8")
g = re.sub(r"versionCode\s+\d+", "versionCode 83", g, count=1)
g = re.sub(r"versionName\s+['\"][^'\"]+['\"]", "versionName '1.83'", g, count=1)
gradle.write_text(g, encoding="utf-8")
print("PASS v83: restored complete Penrose Active Focus screen; verified custom category selector; block list remains pre-session only")
