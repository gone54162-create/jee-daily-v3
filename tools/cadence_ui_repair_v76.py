from pathlib import Path
import re

ROOT = Path("app/src/main/java/com/jeedaily/v3")
activity_path = ROOT / "CadenceActivity.java"
service_path = ROOT / "CadenceAccessibilityService.java"
s = activity_path.read_text(encoding="utf-8")
s=s.replace("    private FocusProgressView focusProgress;","    private FocusProgressView focusProgress;\n    private PenroseProgressView activeSessionPenrose;",1)
s=s.replace("        PenroseProgressView(Context c, float value) {","        void setProgress(float value){progress=Math.max(0f,Math.min(1f,value));invalidate();}\n\n        PenroseProgressView(Context c, float value) {",1)
s=s.replace("    private void startActiveTicker(TextView clock) {","    private void updateActivePenroseProgress(){\n        if(activeSessionPenrose==null)return;\n        String mode=CadenceStore.sessionMode(this);float fraction;\n        if(\"stopwatch\".equals(mode))fraction=Math.max(0f,Math.min(1f,(System.currentTimeMillis()-CadenceStore.sessionStarted(this))/(6f*60f*60f*1000f)));\n        else{long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));}\n        activeSessionPenrose.setProgress(fraction);\n    }\n    private void startActiveTicker(TextView clock) {",1)
s=s.replace("if(!next.equals(last)){last=next;clock.animate()","updateActivePenroseProgress();if(!next.equals(last)){last=next;clock.animate()")


def replace_method(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise RuntimeError("Missing method: " + signature)
    brace = src.find("{", start)
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[:start] + replacement + src[i + 1:]
    raise RuntimeError("Unclosed method: " + signature)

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
s=replace_method(s,"    private void renderActiveFocus() {",active)

control = r'''    private LinearLayout focusControl(String symbol,String caption){
        LinearLayout wrap=new LinearLayout(this);wrap.setOrientation(LinearLayout.VERTICAL);wrap.setGravity(Gravity.CENTER);
        android.graphics.drawable.GradientDrawable surface=bg(0xff292431,13);surface.setStroke(dp(1),0xff51445f);
        TextView glyph=txt(symbol,18,0xffe4d4f4,true);glyph.setGravity(Gravity.CENTER);glyph.setIncludeFontPadding(false);
        wrap.addView(glyph,m(-1,dp(25),0,0,0,0));
        TextView note=txt(caption,6,0xffbcb0ca,true);note.setGravity(Gravity.CENTER);note.setIncludeFontPadding(false);
        wrap.addView(note,m(-1,dp(10),0,0,0,0));
        wrap.setBackground(surface);wrap.setElevation(dp(4));wrap.setContentDescription(caption.toLowerCase(java.util.Locale.ROOT));
        return wrap;
    }'''
s=replace_method(s,"    private LinearLayout focusControl(String symbol,String caption){",control)

settings = r'''    private void showActiveFocusSettings(View anchor){
        boolean timed=!"stopwatch".equals(CadenceStore.sessionMode(this));
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(16),dp(18),dp(16));panel.setBackground(bg(0xff1c1923,22));panel.setElevation(dp(20));
        TextView kicker=txt("SESSION SETTINGS",9,0xffc7a6ef,true);kicker.setGravity(Gravity.CENTER);
        panel.addView(kicker,m(-1,dp(18),0,0,0,4));
        TextView title=txt("Focus protections",19,WHITE,true);title.setGravity(Gravity.CENTER);
        panel.addView(title,m(-1,-2,0,0,0,4));
        TextView hint=txt(timed?"Enable either protection for this session.":"Protections are available in timed sessions only.",9,MUTED,false);hint.setGravity(Gravity.CENTER);
        panel.addView(hint,m(-1,-2,0,0,0,13));

        boolean strict=CadenceStore.strictMode(this),home=CadenceStore.blockHomeScreen(this);
        LinearLayout strictRow=new LinearLayout(this);strictRow.setGravity(Gravity.CENTER_VERTICAL);
        strictRow.setPadding(dp(12),dp(9),dp(10),dp(9));strictRow.setBackground(bg(0xff292431,14));
        LinearLayout strictCopy=new LinearLayout(this);strictCopy.setOrientation(LinearLayout.VERTICAL);
        strictCopy.addView(txt("Strict Mode",12,WHITE,true));
        strictCopy.addView(txt("Locks normal session exit until the timer ends.",8,MUTED,false),m(-1,-2,0,3,0,0));
        strictRow.addView(strictCopy,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch strictSwitch=new android.widget.Switch(this);strictSwitch.setChecked(strict);
        strictSwitch.setEnabled(timed&&!strict);strictRow.addView(strictSwitch);
        panel.addView(strictRow,m(-1,-2,0,0,0,7));

        LinearLayout homeRow=new LinearLayout(this);homeRow.setGravity(Gravity.CENTER_VERTICAL);
        homeRow.setPadding(dp(12),dp(9),dp(10),dp(9));homeRow.setBackground(bg(0xff292431,14));
        LinearLayout homeCopy=new LinearLayout(this);homeCopy.setOrientation(LinearLayout.VERTICAL);
        homeCopy.addView(txt("Block Home Screen",12,WHITE,true));
        homeCopy.addView(txt("Return to Focus if you leave to the launcher. Needs Accessibility.",8,MUTED,false),m(-1,-2,0,3,0,0));
        homeRow.addView(homeCopy,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch homeSwitch=new android.widget.Switch(this);homeSwitch.setChecked(home);
        homeSwitch.setEnabled(timed&&!home);homeRow.addView(homeSwitch);
        panel.addView(homeRow,m(-1,-2,0,0,0,8));

        TextView status=txt("",8,MUTED,false);status.setGravity(Gravity.CENTER);
        Runnable updateStatus=()->{
            String a=CadenceStore.strictMode(this)?"STRICT MODE · LOCKED":"STRICT MODE · OFF";
            String b=!hasAccessibilityAccess()?"HOME SCREEN · ACCESSIBILITY REQUIRED":(CadenceStore.blockHomeScreen(this)?"HOME SCREEN · BLOCKED":"HOME SCREEN · OFF");
            status.setText(a+"     ·     "+b);
            strictSwitch.setChecked(CadenceStore.strictMode(this));strictSwitch.setEnabled(timed&&!CadenceStore.strictMode(this));
            homeSwitch.setChecked(CadenceStore.blockHomeScreen(this));homeSwitch.setEnabled(timed&&!CadenceStore.blockHomeScreen(this)&&hasAccessibilityAccess());
        };
        strictSwitch.setOnCheckedChangeListener((button,on)->{
            if(!on||!timed)return;
            CadenceStore.configureSessionOptions(this,true,CadenceStore.blockHomeScreen(this));
            CadenceUiSounds.play(this,"save");updateStatus.run();
        });
        homeSwitch.setOnCheckedChangeListener((button,on)->{
            if(!on||!timed)return;
            if(!hasAccessibilityAccess()){button.setChecked(false);dialog.dismiss();show("permissions");return;}
            CadenceStore.configureSessionOptions(this,CadenceStore.strictMode(this),true);
            CadenceUiSounds.play(this,"save");updateStatus.run();
        });
        panel.addView(status,m(-1,dp(25),0,dp(6),0,4));
        panel.addView(txt("Once enabled, a protection stays on until this session ends.",8,MUTED,false),m(-1,-2,0,0,0,12));
        TextView done=txt("DONE",10,WHITE,true);done.setGravity(Gravity.CENTER);done.setBackground(bg(0xff57436b,13));
        panel.addView(done,m(-1,dp(42),0,0,0,0));done.setOnClickListener(v->dialog.dismiss());
        updateStatus.run();
        dialog.setContentView(panel);android.view.Window w=dialog.getWindow();
        if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(42),-2);w.setGravity(Gravity.CENTER);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.76f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(42),-2);
        panel.setAlpha(0f);panel.setScaleX(.94f);panel.setScaleY(.94f);panel.setTranslationY(dp(14));
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(330).setInterpolator(new android.view.animation.OvershootInterpolator(.58f)).start();
    }'''
s=replace_method(s,"    private void showActiveFocusSettings(View anchor){",settings)

block_helper = r'''    private View blockActionCard(String title,String detail,String symbol,String eyebrow,Runnable action,long delay){
        LinearLayout card=new LinearLayout(this);card.setOrientation(LinearLayout.HORIZONTAL);card.setGravity(Gravity.CENTER_VERTICAL);
        card.setPadding(dp(13),dp(12),dp(12),dp(12));
        android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            new int[]{0xff30263a,0xff211e2a,0xff1b1922});
        surface.setCornerRadius(dp(19));surface.setStroke(dp(1),0xff574568);card.setBackground(surface);card.setElevation(dp(5));
        FrameLayout iconPlate=new FrameLayout(this);android.graphics.drawable.GradientDrawable plate=bg(0xff49365b,15);plate.setStroke(dp(1),0xff80639a);iconPlate.setBackground(plate);
        TextView glyph=txt(symbol,23,0xffead9ff,true);glyph.setGravity(Gravity.CENTER);iconPlate.addView(glyph,new FrameLayout.LayoutParams(-1,-1));
        card.addView(iconPlate,m(dp(49),dp(49),0,0,dp(12),0));
        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);
        TextView tag=txt(eyebrow,7,0xffc7a6ef,true);tag.setLetterSpacing(.09f);copy.addView(tag,m(-1,dp(12),0,0,0,2));
        TextView heading=txt(title,14,WHITE,true);heading.setSingleLine(true);heading.setIncludeFontPadding(false);copy.addView(heading,m(-1,dp(19),0,0,0,3));
        TextView sub=txt(detail,9,0xffb6adbf,false);sub.setMaxLines(2);copy.addView(sub,m(-1,-2,0,0,0,0));
        card.addView(copy,new LinearLayout.LayoutParams(0,-2,1));
        TextView arrow=txt("›",24,0xffd7b9f3,true);arrow.setGravity(Gravity.CENTER);arrow.setBackground(bg(0xff342b40,22));
        card.addView(arrow,m(dp(30),dp(30),dp(8),0,0,0));
        card.setAlpha(0f);card.setTranslationY(dp(15));card.setScaleX(.96f);card.setScaleY(.96f);
        card.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(delay).setDuration(470)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.64f)).start();
        iconPlate.setScaleX(.78f);iconPlate.setScaleY(.78f);iconPlate.animate().scaleX(1f).scaleY(1f).setStartDelay(delay+80).setDuration(360).setInterpolator(new android.view.animation.OvershootInterpolator(1.0f)).start();
        arrow.setTranslationX(dp(-4));arrow.animate().translationX(0f).setStartDelay(delay+120).setDuration(260).start();
        card.setOnTouchListener((v,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){v.animate().cancel();v.animate().scaleX(.985f).scaleY(.985f).setDuration(80).start();}
            else if(event.getAction()==android.view.MotionEvent.ACTION_UP||event.getAction()==android.view.MotionEvent.ACTION_CANCEL)
                v.animate().scaleX(1f).scaleY(1f).setDuration(210).setInterpolator(new android.view.animation.OvershootInterpolator(1.0f)).start();
            return false;
        });
        card.setOnClickListener(v->{v.animate().cancel();v.animate().scaleX(.975f).scaleY(.975f).setDuration(75).withEndAction(()->{v.animate().scaleX(1f).scaleY(1f).setDuration(145).start();action.run();}).start();CadenceUiSounds.play(this,"select");});
        return card;
    }'''
if "private View blockActionCard(" not in s:
    anchor="    private View animateBlockCard("
    pos=s.find(anchor)
    if pos<0: raise RuntimeError("animateBlockCard helper missing")
    s=s[:pos]+block_helper+"\n"+s[pos:]

choose_old='content.addView(animateBlockCard(navCard("Choose apps","Browse every installed app and mark the ones you want tracked as Distracting",()->show("apps")),70),m(-1,-2,0,0,0,12));'
choose_new='content.addView(blockActionCard("Choose apps","Pick the apps Cadence should restrict during Focus.","▦","PERSONALISE YOUR BLOCK LIST",()->show("apps"),80),m(-1,dp(82),0,0,0,12));'
if choose_old not in s: raise RuntimeError("Choose Apps card wrapper not found")
s=s.replace(choose_old,choose_new,1)
protection_old='content.addView(animateBlockCard(navCard("Protection setup","Two essential access steps and live status checks",()->show("permissions")),145),m(-1,-2,0,12,0,0));'
protection_new='content.addView(blockActionCard("Protection setup","Usage Access + Accessibility · live permission status.","⌑","2 ACCESS STEPS",()->show("permissions"),150),m(-1,dp(82),0,12,0,0));'
if protection_old not in s: raise RuntimeError("Protection Setup card wrapper not found")
s=s.replace(protection_old,protection_new,1)

permission_method = r'''    private void addPermissionStep(String title,String detail,boolean granted,String grantedLabel,Runnable action){
        LinearLayout card=new LinearLayout(this);card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(14),dp(13),dp(14),dp(13));
        android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            granted?new int[]{0xff252a2b,0xff1c2025}:new int[]{0xff30263a,0xff201d28});
        surface.setCornerRadius(dp(18));surface.setStroke(dp(1),granted?0xff49665a:0xff5d496e);card.setBackground(surface);card.setElevation(dp(4));
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
        String step=title.startsWith("1")?"01":"02";
        TextView number=txt(step,11,0xffe3d1f4,true);number.setGravity(Gravity.CENTER);
        number.setBackground(bg(granted?0xff304239:0xff49365b,12));top.addView(number,m(dp(36),dp(36),0,0,dp(10),0));
        TextView name=txt(title.replace("1 · ","").replace("2 · ",""),14,WHITE,true);
        top.addView(name,new LinearLayout.LayoutParams(0,-2,1));
        TextView state=txt(granted?"✓ "+grantedLabel:"NEEDS ACCESS",8,granted?0xff9bd9b5:0xffffc17e,true);
        state.setPadding(dp(8),dp(6),dp(8),dp(6));state.setBackground(bg(granted?0xff263a30:0xff443326,18));top.addView(state);
        card.addView(top);
        TextView description=txt(detail,10,0xffb9b1c1,false);description.setLineSpacing(dp(1),1f);
        card.addView(description,m(-1,-2,0,dp(10),0,11));
        Button enable=button(granted?"Review access":"Enable access");enable.setOnClickListener(v->{CadenceUiSounds.play(this,"select");action.run();});
        card.addView(enable,m(-1,dp(43),0,0,0,0));
        card.setAlpha(0f);card.setTranslationY(dp(12));card.setScaleX(.97f);card.setScaleY(.97f);
        card.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(granted?70:145).setDuration(420)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.58f)).start();
        content.addView(card,m(-1,-2,0,0,0,9));
    }'''
s=replace_method(s,"    private void addPermissionStep(String title,String detail,boolean granted,String grantedLabel,Runnable action){",permission_method)

advanced_method = r'''    private void addAdvancedProtectionTile(String title,String detail,String key,boolean managed){
        boolean ready=hasAccessibilityAccess();
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean enabled=ready&&prefs.getBoolean(key,false);
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(13),dp(10),dp(11),dp(10));row.setBackground(bg(0xff211e29,15));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt(title,12,WHITE,true));
        if(detail!=null&&!detail.trim().isEmpty())labels.addView(txt(detail,9,MUTED,false),m(-1,-2,0,3,0,3));
        String status=ready?(enabled?"READY · ON":"READY · OFF"):"ACCESSIBILITY REQUIRED";
        labels.addView(txt(status,8,ready?0xff8bd49a:0xffffb36b,true),m(-1,-2,0,3,0,0));
        row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch toggle=new android.widget.Switch(this);toggle.setChecked(enabled);toggle.setEnabled(ready);
        toggle.setOnCheckedChangeListener((button,on)->{
            if(on&&!hasAccessibilityAccess()){button.setChecked(false);show("permissions");return;}
            prefs.edit().putBoolean(key,on).apply();CadenceUiSounds.play(this,"save");
            android.widget.Toast.makeText(this,on?"Protection enabled for the next active Focus session":"Protection disabled",android.widget.Toast.LENGTH_SHORT).show();
        });
        row.addView(toggle,m(dp(54),dp(42),4,0,0,0));
        row.setOnClickListener(v->{if(!hasAccessibilityAccess()){show("permissions");return;}toggle.setChecked(!toggle.isChecked());});
        content.addView(animateBlockCard(row,90),m(-1,-2,0,0,0,7));
    }'''
s=replace_method(s,"    private void addAdvancedProtectionTile(",advanced_method)

# Make the home-screen setting real: redirect to the active session when the launcher is opened.
service=service_path.read_text(encoding="utf-8")
if "private long lastHomeRedirectAt" not in service:
    service=service.replace("    private long lastLaunchAt=0L;","    private long lastLaunchAt=0L,lastHomeRedirectAt=0L;",1)
old='''            String pkg=e.getPackageName().toString();foregroundPackage=pkg;
            getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("last_foreground_package",pkg).putLong("last_foreground_seen_at",System.currentTimeMillis()).apply();'''
new='''            String pkg=e.getPackageName().toString();foregroundPackage=pkg;
            if(CadenceStore.blockHomeScreen(this)&&CadenceStore.focusActive(this)&&!"stopwatch".equals(CadenceStore.sessionMode(this))&&isHomeLauncher(pkg)){
                long now=System.currentTimeMillis();
                if(now-lastHomeRedirectAt>1800L){lastHomeRedirectAt=now;try{Intent back=new Intent(this,CadenceActivity.class);back.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);startActivity(back);}catch(Exception ignored){}}
                return;
            }
            getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("last_foreground_package",pkg).putLong("last_foreground_seen_at",System.currentTimeMillis()).apply();'''
if old not in service: raise RuntimeError("Accessibility event insertion point missing")
service=service.replace(old,new,1)
if "private boolean isHomeLauncher(" not in service:
    anchor="    private void evaluate(String pkg){"
    helper='''    private boolean isHomeLauncher(String pkg){
        try{Intent home=new Intent(Intent.ACTION_MAIN);home.addCategory(Intent.CATEGORY_HOME);
            android.content.pm.ResolveInfo r=getPackageManager().resolveActivity(home,android.content.pm.PackageManager.MATCH_DEFAULT_ONLY);
            return r!=null&&r.activityInfo!=null&&pkg.equals(r.activityInfo.packageName);
        }catch(Exception e){return false;}
    }
'''
    if anchor not in service: raise RuntimeError("Accessibility helper anchor missing")
    service=service.replace(anchor,helper+anchor,1)

# If Cadence is relaunched by the accessibility guard after Home is pressed, skip the splash.
old='''        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(Color.BLACK);
        showCadenceSplash();'''
new='''        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(Color.BLACK);
        if(CadenceStore.sessionRunning(this))show("active_focus");else showCadenceSplash();'''
if old not in s: raise RuntimeError("Activity onCreate startup block missing")
s=s.replace(old,new,1)

# Verify the regression is gone and all new UI hooks are present.
for required in ("blockActionCard(","Block Home Screen","isHomeLauncher(","READY · ON","SESSION SETTINGS","Gravity.RIGHT|Gravity.CENTER_VERTICAL","PenroseProgressView(this,fraction)"):
    if required not in s and required not in service:
        raise RuntimeError("Missing expected repair marker: "+required)
if "CadenceDevicePolicy.isDeviceOwner(this)" in s[s.find("private void addAdvancedProtectionTile"):s.find("private void addShortAppToggle")]:
    raise RuntimeError("Advanced accessibility protections are still Device Owner gated")

activity_path.write_text(s,encoding="utf-8")
service_path.write_text(service,encoding="utf-8")
print("Cadence v1.76 UI repair applied: vertical top-right Focus stack, custom settings dialog, contained timer text, redesigned Blocks cards, redesigned permission setup, accessibility-based advanced protections, and best-effort Home-screen redirect.")
