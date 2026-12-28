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
    raise RuntimeError("Unclosed method "+signature)

def replace_method(src, signature, replacement):
    a,b=span(src,signature)
    return src[:a]+replacement+src[b:]

# Focus-only icon controls: large enough touch targets, no cards, no captions.
helper=r'''
    private android.widget.FrameLayout focusIconOnly(String glyph,String description){
        android.widget.FrameLayout hit=new android.widget.FrameLayout(this);
        hit.setContentDescription(description);
        hit.setClickable(true);hit.setFocusable(true);
        TextView icon=txt(glyph,23,0xffd8c3ec,true);
        icon.setGravity(Gravity.CENTER);
        hit.addView(icon,new android.widget.FrameLayout.LayoutParams(dp(48),dp(44),Gravity.CENTER));
        hit.setAlpha(.82f);
        hit.setOnTouchListener((v,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){v.animate().scaleX(.90f).scaleY(.90f).setDuration(75).start();}
            else if(event.getAction()==android.view.MotionEvent.ACTION_UP||event.getAction()==android.view.MotionEvent.ACTION_CANCEL){v.animate().scaleX(1f).scaleY(1f).setDuration(130).start();}
            return false;
        });
        return hit;
    }
'''
if "private android.widget.FrameLayout focusIconOnly(" not in s:
    pos=s.rfind("}")
    s=s[:pos]+helper+s[pos:]

# Make every part of each mode tile route to the same state-changing click callback.
wire=r'''
    private void wireFocusModeTree(View node,View.OnClickListener listener){
        node.setClickable(true);node.setFocusable(true);node.setOnClickListener(listener);
        if(node instanceof android.view.ViewGroup){
            android.view.ViewGroup group=(android.view.ViewGroup)node;
            for(int i=0;i<group.getChildCount();i++)wireFocusModeTree(group.getChildAt(i),listener);
        }
    }
'''
if "private void wireFocusModeTree(" not in s:
    pos=s.rfind("}")
    s=s[:pos]+wire+s[pos:]

a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
# Remove any incomplete direct-child-only listeners, then install a recursive listener.
pattern=r'(?m)^([ \t]*)tile\.setOnClickListener\(v->\{mode\[0\]=([^;]+);refresh\[0\]\.run\(\);[^}]*\}\);(?:\n\1tile\.setClickable\(true\);tile\.setFocusable\(true\);tile\.setOnClickListener\(pick\);)?(?:\n\1for\(int j=0;j<tile\.getChildCount\(\);j\+\+\)tile\.getChildAt\(j\)\.setOnClickListener\(pick\);)?'
m=re.search(pattern,sheet)
if m:
    indent=m.group(1); value=m.group(2)
    replacement=f'''{indent}final int selectedMode={value};
{indent}View.OnClickListener modeClick=v->{{mode[0]=selectedMode;refresh[0].run();CadenceUiSounds.play(this,"select");}};
{indent}wireFocusModeTree(tile,modeClick);'''
    sheet=sheet[:m.start()]+replacement+sheet[m.end():]
else:
    # Replace the first existing mode callback, retaining the original mode expression.
    m=re.search(r'(?m)^([ \t]*)tile\.setOnClickListener\(v->\{mode\[0\]=([^;]+);refresh\[0\]\.run\(\);[^}]*\}\);',sheet)
    if not m: raise RuntimeError("Could not locate real session-mode callback")
    indent,value=m.group(1),m.group(2)
    replacement=f'''{indent}final int selectedMode={value};
{indent}View.OnClickListener modeClick=v->{{mode[0]=selectedMode;refresh[0].run();CadenceUiSounds.play(this,"select");}};
{indent}wireFocusModeTree(tile,modeClick);'''
    sheet=sheet[:m.start()]+replacement+sheet[m.end():]
s=s[:a]+sheet+s[b:]

# Rebuild the live session screen with icon-only controls and compact bottom actions.
active=r'''    private void renderActiveFocus() {
        CadenceDevicePolicy.enterFocusRestrictions(this);
        content.setPadding(dp(18),dp(10),dp(18),dp(16));
        String mode=CadenceStore.sessionMode(this);
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);heading.setGravity(Gravity.CENTER);
        TextView brand=txt("CADENCE  ·  FOCUS ACTIVE",9,0xffd8c3ec,true);brand.setGravity(Gravity.CENTER);
        heading.addView(brand,m(-1,dp(19),0,0,0,4));
        TextView title=txt("Stay with the task.",21,WHITE,true);title.setGravity(Gravity.CENTER);
        heading.addView(title,m(-1,dp(32),0,0,0,3));
        TextView modeLabel=txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true);modeLabel.setGravity(Gravity.CENTER);
        heading.addView(modeLabel,m(-1,dp(16),0,0,0,0));
        content.addView(heading,m(-1,dp(76),0,0,0,3));

        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        float fraction=.18f;
        if(!"stopwatch".equals(mode)){
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));
        }else fraction=Math.max(0f,Math.min(1f,(System.currentTimeMillis()-CadenceStore.sessionStarted(this))/(6f*60f*60f*1000f)));
        PenroseProgressView penrose=new PenroseProgressView(this,fraction);activeSessionPenrose=penrose;
        dial.setClipChildren(false);dial.setClipToPadding(false);
        dial.addView(penrose,new android.widget.FrameLayout.LayoutParams(dp(258),dp(214),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),28,WHITE,true);
        clock.setGravity(Gravity.CENTER);clock.setSingleLine(true);clock.setMaxLines(1);clock.setIncludeFontPadding(false);
        clock.setAutoSizeTextTypeUniformWithConfiguration(13,28,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(clock,new LinearLayout.LayoutParams(-1,dp(38)));
        TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);
        caption.setGravity(Gravity.CENTER);caption.setSingleLine(true);caption.setMaxLines(1);caption.setIncludeFontPadding(false);
        centre.addView(caption,new LinearLayout.LayoutParams(-1,dp(16)));
        dial.addView(centre,new android.widget.FrameLayout.LayoutParams(dp(144),dp(82),Gravity.CENTER));
        content.addView(dial,m(-1,dp(222),0,0,0,2));
        dial.setAlpha(0f);dial.setScaleX(.97f);dial.setScaleY(.97f);dial.setTranslationY(dp(6));
        dial.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(300)
            .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"One task. One session.",10,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,dp(19),0,0,0,5));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);

        LinearLayout tools=new LinearLayout(this);tools.setOrientation(LinearLayout.HORIZONTAL);tools.setGravity(Gravity.CENTER);
        android.widget.FrameLayout scene=focusIconOnly("◈","Scene");
        android.widget.FrameLayout sound=focusIconOnly("♫","Sound");
        android.widget.FrameLayout settings=focusIconOnly("⚙","Settings");
        android.widget.FrameLayout[] icons={scene,sound,settings};
        for(int i=0;i<icons.length;i++){
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(54),dp(46));
            if(i>0)lp.leftMargin=dp(17);
            tools.addView(icons[i],lp);
            icons[i].setAlpha(.80f);
        }
        content.addView(tools,m(-1,dp(46),0,0,0,7));
        scene.setOnClickListener(v->{CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        sound.setOnClickListener(v->{CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        settings.setOnClickListener(v->showActiveFocusSettings(settings));

        LinearLayout actions=new LinearLayout(this);actions.setOrientation(LinearLayout.HORIZONTAL);actions.setGravity(Gravity.CENTER);
        Button pause=button(CadenceStore.sessionPaused(this)?"Resume":"Pause");
        pause.setTextSize(12);pause.setAllCaps(false);pause.setAlpha(.74f);
        pause.setTextColor(0xfff4edfb);pause.setBackground(bg(0x997d6498,16));
        LinearLayout.LayoutParams pp=new LinearLayout.LayoutParams(dp(116),dp(36));
        actions.addView(pause,pp);
        Button end=button("End session");
        end.setTextSize(11);end.setAllCaps(false);end.setAlpha(.66f);
        end.setTextColor(0xffeee8f4);end.setBackground(bg(0x77766d80,16));
        LinearLayout.LayoutParams ep=new LinearLayout.LayoutParams(dp(116),dp(36));ep.leftMargin=dp(10);
        actions.addView(end,ep);
        content.addView(actions,m(-1,dp(40),0,0,0,0));
        pause.setOnClickListener(v->{
            if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);
            if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}
            CadenceDevicePolicy.leaveFocusRestrictions(this);show("active_focus");
        });
        end.setOnClickListener(v->showEndFocusDialog());
        if(CadenceStore.strictMode(this)){
            end.setVisibility(View.GONE);
            TextView lock=note("STRICT MODE IS ON · Normal exit is locked until the timer completes.");
            content.addView(lock,m(-1,-2,0,dp(6),0,0));
            Button emergency=button("Emergency override");emergency.setTextSize(11);emergency.setAlpha(.72f);
            content.addView(emergency,m(-1,dp(36),0,dp(6),0,0));emergency.setOnClickListener(v->showEndFocusDialog());
        }
    }'''
s=replace_method(s,"    private void renderActiveFocus() {",active)

# Verify page separation and mode callback wiring in the compiled source tree.
a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
assert "wireFocusModeTree(tile,modeClick)" in sheet
assert "mode[0]=selectedMode" in sheet and "refresh[0].run()" in sheet
a,b=span(s,"    private void renderActiveFocus()")
focus=s[a:b]
for token in ("PenroseProgressView","startActiveTicker(clock)","focusIconOnly(\"◈\",\"Scene\")","focusIconOnly(\"♫\",\"Sound\")","Pause","End session"):
    assert token in focus,token
assert "focusControl(" not in focus
assert "new LinearLayout.LayoutParams(dp(116),dp(36))" in focus
assert 'else if(target.equals("focus_apps")) renderFocusApps();' in s
assert "CadenceEnforcement.focusSelectedPackages(this)" in s
assert "CadenceEnforcement.saveFocusSelectedPackages(this,chosen)" in s
# General Block page and allowance/category methods are deliberately not rewritten.
assert "private void renderApps()" in s
assert "private void showInlineCategoryPicker(String pkg)" in s
activity.write_text(s,encoding="utf-8")

gpath=Path("app/build.gradle")
g=gpath.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+\d+","versionCode 85",g,count=1)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.85'",g,count=1)
gpath.write_text(g,encoding="utf-8")
print("PASS v85: recursive real mode hit-targets; Focus-only app preferences; icon-only Scene/Sound/Settings; compact bottom Pause/End controls")
