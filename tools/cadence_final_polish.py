from pathlib import Path
import re

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text(encoding="utf-8")

def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

focus=r'''    private void renderFocus() {
        content.setPadding(dp(20),dp(18),dp(20),dp(24));
        LinearLayout mast=new LinearLayout(this);mast.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout brand=new LinearLayout(this);brand.setOrientation(LinearLayout.VERTICAL);
        brand.addView(txt("CADENCE",11,0xffd8c3ec,true));
        brand.addView(txt("YOUR DAILY RHYTHM",9,MUTED,true),m(-1,-2,0,3,0,0));
        mast.addView(brand,new LinearLayout.LayoutParams(0,-2,1));
        mast.addView(txt(new java.text.SimpleDateFormat("EEE  ·  d MMM",java.util.Locale.getDefault()).format(new java.util.Date()).toUpperCase(java.util.Locale.ROOT),10,MUTED,true));
        content.addView(mast,m(-1,-2,0,0,0,16));
        content.addView(txt("Focus",29,WHITE,true));
        content.addView(txt("One task. One session. Your pace.",12,MUTED,false),m(-1,-2,0,4,0,10));

        long done=CadenceStore.currentFocusMs(this),goal=6L*60L*60L*1000L;
        float progress=Math.max(0f,Math.min(1f,done/(float)goal));
        android.widget.FrameLayout gauge=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);ring.setProgress(progress);
        gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(190),dp(190),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.addView(txt("FOCUS TODAY",9,MUTED,true));
        TextView value=txt(formatDuration(done),27,WHITE,true);value.setGravity(Gravity.CENTER);
        centre.addView(value,m(-1,-2,0,5,0,3));
        centre.addView(txt(Math.round(progress*100)+"% OF 6H GOAL",9,0xffd7c3ed,true));
        gauge.addView(centre,new android.widget.FrameLayout.LayoutParams(-1,-1));
        content.addView(gauge,m(-1,dp(202),0,1,0,8));
        TextView remaining=txt(done>=goal?"Daily focus target reached.":formatDuration(goal-done)+" remaining to your daily target.",10,MUTED,false);
        remaining.setGravity(Gravity.CENTER);content.addView(remaining,m(-1,-2,0,0,0,15));

        LinearLayout screen=card();screen.setOrientation(LinearLayout.VERTICAL);
        screen.setPadding(dp(15),dp(14),dp(15),dp(14));
        android.graphics.drawable.GradientDrawable sb=bg(0xff22212a,18);sb.setStroke(dp(1),0xff423b4b);
        screen.setBackground(sb);screen.setElevation(dp(3));
        LinearLayout heading=new LinearLayout(this);heading.setGravity(Gravity.CENTER_VERTICAL);
        heading.addView(txt("▥  SCREEN TIME",10,0xffd9c9e8,true),new LinearLayout.LayoutParams(0,-2,1));
        heading.addView(txt(hasUsageAccess()?compactUsage(todayUsageTotal()):"CONNECT ACCESS",11,WHITE,true));
        screen.addView(heading);
        long from=java.util.Calendar.getInstance().getTimeInMillis();
        java.util.Calendar midnight=java.util.Calendar.getInstance();
        midnight.set(java.util.Calendar.HOUR_OF_DAY,0);midnight.set(java.util.Calendar.MINUTE,0);
        midnight.set(java.util.Calendar.SECOND,0);midnight.set(java.util.Calendar.MILLISECOND,0);
        java.util.Map<String,Long> usage=hasUsageAccess()?readForegroundUsage(midnight.getTimeInMillis(),System.currentTimeMillis()):new java.util.HashMap<>();
        long productiveMs=0,distractingMs=0,neutralMs=0;
        for(java.util.Map.Entry<String,Long> e:usage.entrySet()){
            long ms=e.getValue()==null?0:e.getValue();String cat=appCategory(e.getKey());
            if("Productive".equals(cat))productiveMs+=ms;else if("Distracting".equals(cat))distractingMs+=ms;else neutralMs+=ms;
        }
        long categorized=productiveMs+distractingMs+neutralMs;
        LinearLayout bar=new LinearLayout(this);bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setBackground(bg(0xff39343f,12));bar.setClipToOutline(true);
        if(categorized>0){
            if(productiveMs>0){View blue=new View(this);blue.setBackground(bg(0xff568fe8,10));bar.addView(blue,new LinearLayout.LayoutParams(0,dp(9),productiveMs));}
            if(distractingMs>0){View red=new View(this);red.setBackground(bg(0xffe16d76,10));bar.addView(red,new LinearLayout.LayoutParams(0,dp(9),distractingMs));}
            if(neutralMs>0){View neutral=new View(this);neutral.setBackground(bg(0xff77717e,10));bar.addView(neutral,new LinearLayout.LayoutParams(0,dp(9),neutralMs));}
        } else {View empty=new View(this);empty.setBackground(bg(0xff39343f,10));bar.addView(empty,new LinearLayout.LayoutParams(-1,dp(9)));}
        screen.addView(bar,m(-1,dp(9),0,12,0,9));
        LinearLayout legend=new LinearLayout(this);legend.setGravity(Gravity.CENTER_VERTICAL);
        legend.addView(txt("● Productive  "+compactUsage(productiveMs),9,0xff76aaff,true),new LinearLayout.LayoutParams(0,-2,1));
        legend.addView(txt("● Distracting  "+compactUsage(distractingMs),9,0xffef7b82,true));
        screen.addView(legend);
        screen.addView(txt("Today · categorized foreground time · tap for full breakdown",9,MUTED,false),m(-1,-2,0,7,0,0));
        screen.setOnClickListener(v->{CadenceUiSounds.play(this,"page");show("screen_time");});
        content.addView(screen,m(-1,-2,0,0,0,14));

        LinearLayout startPanel=card();startPanel.setPadding(dp(15),dp(14),dp(15),dp(14));
        android.graphics.drawable.GradientDrawable startBg=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            new int[]{0xff655078,0xff3d334a,0xff25222c});
        startBg.setCornerRadius(dp(21));startBg.setStroke(dp(1),0xff8d76a5);
        startPanel.setBackground(startBg);startPanel.setElevation(dp(12));startPanel.setTranslationZ(dp(4));
        LinearLayout startTop=new LinearLayout(this);startTop.setGravity(Gravity.CENTER_VERTICAL);
        startTop.addView(txt("✧  FOCUS MODE",9,0xffeadcf4,true),new LinearLayout.LayoutParams(0,-2,1));
        startTop.addView(txt("READY",8,0xffdfcde9,true));startPanel.addView(startTop);
        startPanel.addView(txt(CadenceStore.sessionRunning(this)?"Your session is in progress.":"Make the next hour count.",17,WHITE,true),m(-1,-2,0,6,0,3));
        startPanel.addView(txt("Pomodoro  ·  Timer  ·  Stopwatch",9,0xffd1c5d9,false),m(-1,-2,0,0,0,10));
        Button start=button(CadenceStore.sessionRunning(this)?"Return to active Focus":"Start Focus  ↗");
        start.setTextSize(14);startPanel.addView(start,m(-1,dp(48),0,0,0,0));
        start.setOnClickListener(v->{CadenceUiSounds.play(this,"start");if(CadenceStore.sessionRunning(this))show("active_focus");else showSessionSheet();});
        content.addView(startPanel,m(-1,-2,0,0,0,12));
        startPanel.setAlpha(0f);startPanel.setTranslationY(dp(14));startPanel.setScaleX(.985f);startPanel.setScaleY(.985f);
        startPanel.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setDuration(380)
            .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
s=replace_method(s,"    private void renderFocus() {",focus)

active=r'''    private void renderActiveFocus() {
        content.setPadding(dp(22),dp(22),dp(22),dp(24));
        content.setGravity(Gravity.CENTER_HORIZONTAL);
        content.addView(txt("CADENCE  ·  FOCUS ACTIVE",10,0xffd6c1eb,true),m(-1,-2,0,dp(12),0,8));
        content.addView(txt("Stay with the task.",24,WHITE,true),m(-1,-2,0,0,0,5));
        String mode=CadenceStore.sessionMode(this);
        content.addView(txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true),m(-1,-2,0,0,0,15));
        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);
        float fraction=0.18f;
        if(!"stopwatch".equals(mode)){
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));
        }
        ring.setProgress(fraction);
        dial.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(242),dp(242),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),37,WHITE,true);clock.setGravity(Gravity.CENTER);
        centre.addView(clock,m(-1,-2,0,0,0,4));
        centre.addView(txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",9,MUTED,true));
        dial.addView(centre,new android.widget.FrameLayout.LayoutParams(-1,-1));
        content.addView(dial,m(-1,dp(258),0,dp(8),0,10));
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"Keep your attention on one task.",11,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,-2,0,0,0,13));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);

        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);
        TextView theme=txt("◈",22,0xffe2d1f0,true);theme.setGravity(Gravity.CENTER);
        theme.setBackground(bg(0xff45384f,40));theme.setElevation(dp(7));
        TextView sound=txt("♫",22,0xffd2c2e7,true);sound.setGravity(Gravity.CENTER);
        sound.setBackground(bg(0xff39364a,40));sound.setElevation(dp(7));
        LinearLayout themeWrap=new LinearLayout(this);themeWrap.setGravity(Gravity.CENTER);themeWrap.setOrientation(LinearLayout.VERTICAL);
        themeWrap.addView(theme,m(dp(58),dp(58),0,0,0,4));themeWrap.addView(txt("SCENE",8,MUTED,true));
        LinearLayout soundWrap=new LinearLayout(this);soundWrap.setGravity(Gravity.CENTER);soundWrap.setOrientation(LinearLayout.VERTICAL);
        soundWrap.addView(sound,m(dp(58),dp(58),0,0,0,4));soundWrap.addView(txt("SOUND",8,MUTED,true));
        actions.addView(themeWrap,m(dp(82),-2,0,0,dp(6),0));actions.addView(soundWrap,m(dp(82),-2,dp(6),0,0,0));
        content.addView(actions,m(-1,-2,0,dp(4),0,12));
        theme.setOnClickListener(v->{CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        sound.setOnClickListener(v->{CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});

        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");
        content.addView(pause,m(-1,dp(54),0,dp(12),0,8));
        pause.setOnClickListener(v->{if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}show("active_focus");});
        Button end=button("End session");content.addView(end,m(-1,dp(50),0,dp(5),0,0));
        end.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("End focus session?").setMessage("Your recorded focus time will be saved.").setNegativeButton("Keep focusing",null).setPositiveButton("End session",(d,w)->{if(focusTicker!=null)focusTicker.cancel();CadenceStore.stopFocus(this);show("focus");}).show());
    }'''
s=replace_method(s,"    private void renderActiveFocus() {",active)

picker=r'''    private void pickMinutes(String title,int current,MinutePicked picked) {
        android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(18),dp(18),dp(18));panel.setBackground(bg(0xff25212d,24));
        TextView heading=txt(title,19,WHITE,true);panel.addView(heading,m(-1,-2,0,0,0,5));
        panel.addView(txt("Set a duration",10,MUTED,false),m(-1,-2,0,0,0,10));
        int hours=Math.max(0,Math.min(12,current/60));
        int mins=Math.max(0,Math.min(55,((current%60+2)/5)*5));
        if(mins==60){hours=Math.min(12,hours+1);mins=0;}
        LinearLayout wheels=new LinearLayout(this);wheels.setGravity(Gravity.CENTER);
        android.widget.NumberPicker hp=new android.widget.NumberPicker(this);hp.setMinValue(0);hp.setMaxValue(12);hp.setValue(hours);hp.setWrapSelectorWheel(false);
        android.widget.NumberPicker mp=new android.widget.NumberPicker(this);mp.setMinValue(0);mp.setMaxValue(11);mp.setDisplayedValues(new String[]{"00","05","10","15","20","25","30","35","40","45","50","55"});mp.setValue(mins/5);mp.setWrapSelectorWheel(true);
        wheels.addView(hp,new LinearLayout.LayoutParams(dp(105),dp(150)));
        wheels.addView(txt("H",11,MUTED,true),m(dp(22),dp(150),0,0,dp(3),0));
        wheels.addView(mp,new LinearLayout.LayoutParams(dp(105),dp(150)));
        wheels.addView(txt("MIN",9,MUTED,true),m(dp(30),dp(150),dp(3),0,0,0));
        panel.addView(wheels,m(-1,dp(150),0,0,0,12));
        LinearLayout buttons=new LinearLayout(this);buttons.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=txt("CANCEL",10,MUTED,true);cancel.setGravity(Gravity.CENTER);
        TextView apply=txt("APPLY  ↗",11,WHITE,true);apply.setGravity(Gravity.CENTER);apply.setBackground(bg(0xff665276,14));
        buttons.addView(cancel,new LinearLayout.LayoutParams(0,dp(48),1));buttons.addView(apply,new LinearLayout.LayoutParams(0,dp(48),1));
        panel.addView(buttons);
        cancel.setOnClickListener(v->dialog.dismiss());
        apply.setOnClickListener(v->{int value=hp.getValue()*60+mp.getValue()*5;if(value<5)value=5;dialog.dismiss();picked.picked(value);});
        dialog.setContentView(panel);android.view.Window w=dialog.getWindow();
        if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(32),-2);w.setGravity(Gravity.CENTER);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.72f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(32),-2);
        panel.setAlpha(0f);panel.setScaleX(.96f);panel.setScaleY(.96f);
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(220).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
s=replace_method(s,"    private void pickMinutes(String title,int current,MinutePicked picked) {",picker)

# Split the environment chooser into two independently opened destinations.
prefs_line='        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);\n        boolean inSession=CadenceStore.sessionRunning(this);'
if prefs_line not in s: raise RuntimeError("Environment preference anchor missing")
s=s.replace(prefs_line,prefs_line+'\n        String envSection=prefs.getString("focus_environment_section","all");',1)
scene='        content.addView(section("01  ·  SCENES"),m(-1,-2,0,0,0,8));'
special='        content.addView(section("02  ·  SPECIAL SOUNDS"),m(-1,-2,0,0,0,7));'
back='        content.addView(backButton(inSession?"Return to active Focus":"Back to Focus",inSession?"active_focus":"focus"),m(-1,dp(50),0,0,0,0));'
if scene not in s or special not in s or back not in s: raise RuntimeError("Environment section markers missing")
s=s.replace(scene,'        if(!"sound".equals(envSection)) {\n'+scene,1)
s=s.replace(special,'        }\n        if(!"background".equals(envSection)) {\n'+special,1)
s=s.replace(back,'        }\n'+back,1)

# Correct the ambience grid argument order: IDs must be the second array.
wrong='''addCadenceSoundGrid(new String[]{"Rain ambience","Windy weather","Jazz beats","Lo-fi beats"},
            new String[]{"Soft continuous rainfall","Open-air wind and slow gusts","Relaxed jazz instrumental","Mellow study instrumental"},
            new String[]{"rain_ambience","wind_ambience","jazz_beats","lofi_beats"},selected);'''
right='''addCadenceSoundGrid(new String[]{"Rain ambience","Windy weather","Jazz beats","Lo-fi beats"},
            new String[]{"rain_ambience","wind_ambience","jazz_beats","lofi_beats"},
            new String[]{"Soft continuous rainfall","Open-air wind and slow gusts","Relaxed jazz instrumental","Mellow study instrumental"},prefs.getString("focus_sound","Off"));'''
if wrong not in s: raise RuntimeError("Ambience argument order anchor missing")
s=s.replace(wrong,right,1)

# Resolve sound selection directly from preferences in both independently scoped sections.
s=s.replace('},selected);','},prefs.getString("focus_sound","Off"));')

# Keep the focus ticker and selected sound lifecycle intact while avoiding layout flashes.
s=s.replace('tile.setBackground(surface);tile.setElevation(active?dp(3):dp(1));',
            'tile.setBackground(surface);tile.setElevation(active?dp(5):dp(2));',1)


# Add depth and a restrained tap response to Focus / Schedule / Blocks navigation.
nav=r'''    private void addNav(String label,String dest) {
        String symbol="focus".equals(dest)?"◉":("schedule".equals(dest)?"▦":"⊘");
        String caption="focus".equals(dest)?"FOCUS":("schedule".equals(dest)?"SCHEDULE":"BLOCKS");
        boolean active=page.equals(dest);
        LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
        tile.setGravity(Gravity.CENTER);tile.setPadding(dp(5),dp(5),dp(5),dp(4));
        android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            active?new int[]{0xff5b496d,0xff292431}:new int[]{0xff38333f,0xff201e26});
        surface.setCornerRadius(dp(15));surface.setStroke(dp(1),active?0xffa68abf:0xff4a4350);
        tile.setBackground(surface);tile.setElevation(active?dp(8):dp(3));tile.setTranslationZ(active?dp(2):0);
        TextView icon=txt(symbol,20,active?0xfff0e3fb:0xffc1b6ca,true);
        icon.setGravity(Gravity.CENTER);icon.setShadowLayer(active?dp(7):dp(2),0,dp(1),active?0xffb18bce:0xff554b60);
        tile.addView(icon,m(-1,dp(25),0,0,0,1));
        TextView title=txt(caption,8,active?0xfff0e3fb:0xffaaa1b1,true);
        title.setGravity(Gravity.CENTER);tile.addView(title,m(-1,dp(13),0,0,0,0));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(54),1);
        lp.setMargins(dp(4),0,dp(4),0);nav.addView(tile,lp);
        tile.setOnClickListener(v->{CadenceUiSounds.play(this,"page");tile.animate().scaleX(.94f).scaleY(.94f).setDuration(75).withEndAction(()->{tile.animate().scaleX(1f).scaleY(1f).setDuration(160).start();show(dest);}).start();});
    }'''
s=replace_method(s,"    private void addNav(String label,String dest) {",nav)

# Animate timer digits on change without disturbing the underlying countdown.
ticker=r'''    private void startActiveTicker(TextView clock) {
        if(focusTicker!=null)focusTicker.cancel();
        final String mode=CadenceStore.sessionMode(this);
        if("stopwatch".equals(mode)) {
            focusTicker=new android.os.CountDownTimer(31536000000L,1000) {
                private String last="";
                @Override public void onTick(long ignored){
                    if(!CadenceStore.sessionPaused(CadenceActivity.this)){
                        String next=elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(CadenceActivity.this));
                        if(!next.equals(last)){last=next;clock.animate().alpha(.55f).scaleX(.97f).scaleY(.97f).setDuration(80).withEndAction(()->{clock.setText(next);clock.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(130).start();}).start();}
                    }
                }
                @Override public void onFinish(){}
            }.start();
        } else {
            long left=CadenceStore.focusEnd(this)-System.currentTimeMillis();
            if(left<=0){CadenceStore.stopFocus(this);show("focus");return;}
            focusTicker=new android.os.CountDownTimer(left,1000) {
                private String last="";
                @Override public void onTick(long ms){
                    String next=remainingClock(ms);
                    if(!next.equals(last)){last=next;clock.animate().alpha(.55f).scaleX(.97f).scaleY(.97f).setDuration(80).withEndAction(()->{clock.setText(next);clock.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(130).start();}).start();}
                }
                @Override public void onFinish(){CadenceStore.stopFocus(CadenceActivity.this);show("focus");}
            }.start();
        }
    }'''
s=replace_method(s,"    private void startActiveTicker(TextView clock) {",ticker)

p.write_text(s,encoding="utf-8")
print("Cadence premium focus UI, timer dial, separated environment panels, duration picker and ambience routing applied.")
