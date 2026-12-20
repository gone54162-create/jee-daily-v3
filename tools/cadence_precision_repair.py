from pathlib import Path
import math, random, struct, wave

ROOT=Path(".")
PKG=ROOT/"app/src/main/java/com/jeedaily/v3"
RAW=ROOT/"app/src/main/res/raw"
RAW.mkdir(parents=True,exist_ok=True)
activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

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

# One shared duration sheet: fixed-width H/M wheels, matched labels, clear selection feedback.
picker=r'''    private void pickMinutes(String title,int current,MinutePicked picked) {
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(18),dp(18),dp(18));panel.setBackground(bg(0xff17151d,24));
        TextView heading=txt(title,19,WHITE,true);heading.setGravity(Gravity.CENTER_VERTICAL);
        panel.addView(heading,m(-1,dp(28),0,0,0,3));
        TextView subtitle=txt("Choose hours and minutes",10,MUTED,false);
        panel.addView(subtitle,m(-1,dp(20),0,0,0,13));
        int hours=Math.max(0,Math.min(12,current/60));
        int mins=Math.max(0,Math.min(55,((current%60+2)/5)*5));
        if(mins==60){hours=Math.min(12,hours+1);mins=0;}
        LinearLayout wheels=new LinearLayout(this);wheels.setGravity(Gravity.CENTER);wheels.setOrientation(LinearLayout.HORIZONTAL);
        android.widget.NumberPicker hp=new android.widget.NumberPicker(this);
        hp.setMinValue(0);hp.setMaxValue(12);hp.setValue(hours);hp.setWrapSelectorWheel(false);
        android.widget.NumberPicker mp=new android.widget.NumberPicker(this);
        mp.setMinValue(0);mp.setMaxValue(11);
        mp.setDisplayedValues(new String[]{"00","05","10","15","20","25","30","35","40","45","50","55"});
        mp.setValue(mins/5);mp.setWrapSelectorWheel(true);
        hp.setDescendantFocusability(android.widget.NumberPicker.FOCUS_BLOCK_DESCENDANTS);
        mp.setDescendantFocusability(android.widget.NumberPicker.FOCUS_BLOCK_DESCENDANTS);
        for(android.widget.NumberPicker wheel:new android.widget.NumberPicker[]{hp,mp}){
            wheel.setBackgroundColor(android.graphics.Color.TRANSPARENT);
            wheel.setFadingEdgeEnabled(true);
            for(int child=0;child<wheel.getChildCount();child++){
                View item=wheel.getChildAt(child);
                if(item instanceof EditText){
                    EditText field=(EditText)item;field.setTextColor(WHITE);field.setTextSize(25);
                    field.setTypeface(android.graphics.Typeface.DEFAULT,android.graphics.Typeface.BOLD);
                    field.setGravity(Gravity.CENTER);field.setIncludeFontPadding(false);
                    field.setSingleLine(true);field.setBackgroundColor(android.graphics.Color.TRANSPARENT);
                }
            }
        }
        LinearLayout hourColumn=new LinearLayout(this);hourColumn.setOrientation(LinearLayout.VERTICAL);hourColumn.setGravity(Gravity.CENTER);
        TextView hLabel=txt("H",9,0xffcdb9e2,true);hLabel.setGravity(Gravity.CENTER);
        hourColumn.addView(hLabel,new LinearLayout.LayoutParams(-1,dp(22)));
        hourColumn.addView(hp,new LinearLayout.LayoutParams(-1,dp(142)));
        LinearLayout minuteColumn=new LinearLayout(this);minuteColumn.setOrientation(LinearLayout.VERTICAL);minuteColumn.setGravity(Gravity.CENTER);
        TextView mLabel=txt("M",9,0xffcdb9e2,true);mLabel.setGravity(Gravity.CENTER);
        minuteColumn.addView(mLabel,new LinearLayout.LayoutParams(-1,dp(22)));
        minuteColumn.addView(mp,new LinearLayout.LayoutParams(-1,dp(142)));
        wheels.addView(hourColumn,new LinearLayout.LayoutParams(0,dp(164),1));
        wheels.addView(new View(this),new LinearLayout.LayoutParams(dp(10),1));
        wheels.addView(minuteColumn,new LinearLayout.LayoutParams(0,dp(164),1));
        panel.addView(wheels,m(-1,dp(164),0,0,0,7));
        TextView selected=txt(durationLabel(hours*60+mins),23,WHITE,true);
        selected.setGravity(Gravity.CENTER);selected.setSingleLine(true);
        panel.addView(selected,m(-1,dp(42),0,0,0,13));
        android.widget.NumberPicker.OnValueChangeListener changed=(p,oldValue,newValue)->{
            int total=hp.getValue()*60+mp.getValue()*5;
            selected.animate().cancel();selected.setScaleX(.94f);selected.setScaleY(.94f);selected.setAlpha(.65f);
            selected.setText(durationLabel(total));
            selected.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(190)
                .setInterpolator(new android.view.animation.OvershootInterpolator(.55f)).start();
        };
        hp.setOnValueChangedListener(changed);mp.setOnValueChangedListener(changed);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=txt("CANCEL",10,MUTED,true);cancel.setGravity(Gravity.CENTER);
        TextView apply=txt("APPLY  ↗",10,WHITE,true);apply.setGravity(Gravity.CENTER);
        apply.setBackground(bg(0xff624b78,14));
        actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(48),1));
        actions.addView(apply,new LinearLayout.LayoutParams(0,dp(48),1));
        panel.addView(actions);
        cancel.setOnClickListener(v->dialog.dismiss());
        apply.setOnClickListener(v->{int value=hp.getValue()*60+mp.getValue()*5;if(value<5)value=5;dialog.dismiss();picked.picked(value);});
        dialog.setContentView(panel);
        android.view.Window window=dialog.getWindow();
        if(window!=null){window.setBackgroundDrawableResource(android.R.color.transparent);window.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);window.setGravity(Gravity.CENTER);window.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=window.getAttributes();lp.dimAmount=.76f;window.setAttributes(lp);}
        dialog.show();if(window!=null)window.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);
        panel.setAlpha(0f);panel.setScaleX(.965f);panel.setScaleY(.965f);panel.setTranslationY(dp(10));
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(240)
            .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
replace_method(s,"    private void pickMinutes(String title,int current,MinutePicked picked) {",picker)

# Fixed geometry for the two Pomodoro tiles. Both captions and values share identical boxes.
session=r'''    private void showSessionSheet() {
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(16),dp(18),dp(18));panel.setBackground(bg(0xff17151d,26));
        TextView handle=txt("━━━━",11,0xff93869e,true);handle.setGravity(Gravity.CENTER);
        panel.addView(handle,m(-1,dp(18),0,0,0,9));
        panel.addView(txt("Choose your rhythm",22,WHITE,true),m(-1,-2,0,0,0,4));
        panel.addView(txt("Set a session that fits the work.",11,MUTED,false),m(-1,-2,0,0,0,13));
        final int[] mode={0},focus={25},rest={5},duration={60};
        String[] names={"Pomodoro","Timer","Stopwatch"};
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xff302a38,15));
        TextView[] tabViews=new TextView[3];Runnable[] refresh={null};
        for(int i=0;i<3;i++){
            final int index=i;TextView tab=txt(names[i],11,WHITE,true);tab.setGravity(Gravity.CENTER);
            tabs.addView(tab,new LinearLayout.LayoutParams(0,dp(43),1));tabViews[i]=tab;
            tab.setOnClickListener(v->{mode[0]=index;refresh[0].run();});
        }
        panel.addView(tabs,m(-1,-2,0,0,0,13));
        LinearLayout options=new LinearLayout(this);options.setOrientation(LinearLayout.VERTICAL);
        panel.addView(options,m(-1,-2,0,0,0,13));
        refresh[0]=()->{
            for(int i=0;i<3;i++){
                boolean selected=i==mode[0];tabViews[i].setTextColor(selected?0xfff0e5fa:0xffb9afc2);
                tabViews[i].setBackground(bg(selected?0xff655078:0x00302a38,12));
            }
            options.removeAllViews();
            if(mode[0]==0){
                LinearLayout pair=new LinearLayout(this);pair.setOrientation(LinearLayout.HORIZONTAL);
                LinearLayout f=new LinearLayout(this);f.setOrientation(LinearLayout.VERTICAL);f.setGravity(Gravity.CENTER);
                f.setPadding(dp(9),dp(10),dp(9),dp(10));f.setBackground(bg(0xff33283f,16));
                LinearLayout b=new LinearLayout(this);b.setOrientation(LinearLayout.VERTICAL);b.setGravity(Gravity.CENTER);
                b.setPadding(dp(9),dp(10),dp(9),dp(10));b.setBackground(bg(0xff292630,16));
                TextView fc=txt("FOCUS",9,0xffd8c5e8,true);fc.setGravity(Gravity.CENTER);
                TextView bc=txt("BREAK",9,0xffc9bfd3,true);bc.setGravity(Gravity.CENTER);
                TextView fv=txt(durationLabel(focus[0]),22,WHITE,true);fv.setGravity(Gravity.CENTER);fv.setSingleLine(true);fv.setAutoSizeTextTypeUniformWithConfiguration(12,22,1,android.util.TypedValue.COMPLEX_UNIT_SP);
                TextView bv=txt(durationLabel(rest[0]),22,WHITE,true);bv.setGravity(Gravity.CENTER);bv.setSingleLine(true);bv.setAutoSizeTextTypeUniformWithConfiguration(12,22,1,android.util.TypedValue.COMPLEX_UNIT_SP);
                f.addView(fc,new LinearLayout.LayoutParams(-1,dp(18)));
                f.addView(fv,new LinearLayout.LayoutParams(-1,dp(34)));
                b.addView(bc,new LinearLayout.LayoutParams(-1,dp(18)));
                b.addView(bv,new LinearLayout.LayoutParams(-1,dp(34)));
                pair.addView(f,new LinearLayout.LayoutParams(0,dp(88),1));
                pair.addView(new View(this),new LinearLayout.LayoutParams(dp(10),1));
                pair.addView(b,new LinearLayout.LayoutParams(0,dp(88),1));
                f.setOnClickListener(v->pickMinutes("Focus duration",focus[0],n->{focus[0]=n;refresh[0].run();}));
                b.setOnClickListener(v->pickMinutes("Break duration",rest[0],n->{rest[0]=n;refresh[0].run();}));
                options.addView(pair,m(-1,dp(88),0,0,0,0));
                TextView hint=txt("Tap either tile to change its duration.",9,MUTED,false);hint.setGravity(Gravity.CENTER);
                options.addView(hint,m(-1,-2,0,8,0,0));
            } else if(mode[0]==1) {
                LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);tile.setGravity(Gravity.CENTER);
                tile.setPadding(dp(12),dp(12),dp(12),dp(12));tile.setBackground(bg(0xff33283f,16));
                TextView cap=txt("SESSION LENGTH",9,0xffd8c5e8,true);cap.setGravity(Gravity.CENTER);
                TextView value=txt(durationLabel(duration[0]),23,WHITE,true);value.setGravity(Gravity.CENTER);value.setSingleLine(true);
                value.setAutoSizeTextTypeUniformWithConfiguration(12,23,1,android.util.TypedValue.COMPLEX_UNIT_SP);
                tile.addView(cap,new LinearLayout.LayoutParams(-1,dp(18)));
                tile.addView(value,new LinearLayout.LayoutParams(-1,dp(34)));
                tile.setOnClickListener(v->pickMinutes("Timer duration",duration[0],n->{duration[0]=n;refresh[0].run();}));
                options.addView(tile,m(-1,dp(88),0,0,0,0));
            } else {
                LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER);tile.setOrientation(LinearLayout.VERTICAL);
                tile.setPadding(dp(12),dp(12),dp(12),dp(12));tile.setBackground(bg(0xff292630,16));
                TextView cap=txt("STOPWATCH",10,0xffd8c5e8,true);cap.setGravity(Gravity.CENTER);
                TextView desc=txt("Count up without a set end time.",11,WHITE,false);desc.setGravity(Gravity.CENTER);
                tile.addView(cap,new LinearLayout.LayoutParams(-1,dp(18)));
                tile.addView(desc,new LinearLayout.LayoutParams(-1,dp(34)));
                options.addView(tile,m(-1,dp(88),0,0,0,0));
            }
        };
        Button start=button("Begin focus  ↗");panel.addView(start,m(-1,dp(50),0,dp(15),0,0));
        start.setOnClickListener(v->{dialog.dismiss();if(mode[0]==0)CadenceStore.startPomodoro(this,focus[0],rest[0]);else if(mode[0]==1)CadenceStore.startFocus(this,duration[0]);else CadenceStore.startStopwatch(this);show("active_focus");});
        refresh[0].run();dialog.setContentView(panel);
        android.view.Window window=dialog.getWindow();
        if(window!=null){window.setBackgroundDrawableResource(android.R.color.transparent);window.setLayout(-1,-2);window.setGravity(Gravity.BOTTOM);window.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=window.getAttributes();lp.dimAmount=.72f;window.setAttributes(lp);}
        dialog.show();if(window!=null)window.setLayout(-1,-2);
        panel.setAlpha(0f);panel.setTranslationY(dp(20));
        panel.animate().alpha(1f).translationY(0f).setDuration(250).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
replace_method(s,"    private void showSessionSheet() {",session)

# Keep every clock/caption inside the active-focus ring with measured, single-line text.
active=r'''    private void renderActiveFocus() {
        content.setPadding(dp(20),dp(16),dp(20),dp(20));content.setGravity(Gravity.CENTER_HORIZONTAL);
        TextView brand=txt("CADENCE  ·  FOCUS ACTIVE",9,0xffd8c3ec,true);brand.setGravity(Gravity.CENTER);
        content.addView(brand,m(-1,dp(20),0,dp(4),0,6));
        TextView title=txt("Stay with the task.",22,WHITE,true);title.setGravity(Gravity.CENTER);
        content.addView(title,m(-1,dp(32),0,0,0,2));
        String mode=CadenceStore.sessionMode(this);
        TextView modeLabel=txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true);modeLabel.setGravity(Gravity.CENTER);
        content.addView(modeLabel,m(-1,dp(18),0,0,0,5));
        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);float fraction=.18f;
        if(!"stopwatch".equals(mode)){
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));
        }
        ring.setProgress(fraction);
        dial.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(236),dp(236),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.setPadding(dp(5),dp(4),dp(5),dp(4));
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),31,WHITE,true);
        clock.setGravity(Gravity.CENTER);clock.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);clock.setSingleLine(true);
        clock.setIncludeFontPadding(false);clock.setAutoSizeTextTypeUniformWithConfiguration(16,31,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(clock,new LinearLayout.LayoutParams(-1,dp(42)));
        TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);
        caption.setGravity(Gravity.CENTER);caption.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);caption.setSingleLine(true);
        caption.setIncludeFontPadding(false);caption.setMaxLines(1);
        centre.addView(caption,new LinearLayout.LayoutParams(-1,dp(18)));
        android.widget.FrameLayout.LayoutParams centreLp=new android.widget.FrameLayout.LayoutParams(dp(194),dp(72),Gravity.CENTER);
        dial.addView(centre,centreLp);
        content.addView(dial,m(-1,dp(246),0,0,0,6));
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"One task. One session.",10,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,dp(20),0,0,0,7));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);
        TextView theme=txt("◈",21,0xffe2d1f0,true);theme.setGravity(Gravity.CENTER);theme.setBackground(bg(0xff45384f,40));theme.setElevation(dp(5));
        TextView sound=txt("♫",21,0xffd2c2e7,true);sound.setGravity(Gravity.CENTER);sound.setBackground(bg(0xff39364a,40));sound.setElevation(dp(5));
        LinearLayout tw=new LinearLayout(this);tw.setGravity(Gravity.CENTER);tw.setOrientation(LinearLayout.VERTICAL);
        tw.addView(theme,m(dp(52),dp(52),0,0,0,4));TextView tl=txt("SCENE",8,MUTED,true);tl.setGravity(Gravity.CENTER);tw.addView(tl,new LinearLayout.LayoutParams(-1,dp(14)));
        LinearLayout sw=new LinearLayout(this);sw.setGravity(Gravity.CENTER);sw.setOrientation(LinearLayout.VERTICAL);
        sw.addView(sound,m(dp(52),dp(52),0,0,0,4));TextView sl=txt("SOUND",8,MUTED,true);sl.setGravity(Gravity.CENTER);sw.addView(sl,new LinearLayout.LayoutParams(-1,dp(14)));
        actions.addView(tw,m(dp(78),-2,0,0,dp(8),0));actions.addView(sw,m(dp(78),-2,dp(8),0,0,0));
        content.addView(actions,m(-1,-2,0,0,0,8));
        theme.setOnClickListener(v->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        sound.setOnClickListener(v->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");content.addView(pause,m(-1,dp(48),0,dp(5),0,6));
        pause.setOnClickListener(v->{if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}show("active_focus");});
        Button end=button("End session");content.addView(end,m(-1,dp(46),0,0,0,0));
        end.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("End focus session?").setMessage("Your recorded focus time will be saved.").setNegativeButton("Keep focusing",null).setPositiveButton("End session",(d,w)->{if(focusTicker!=null)focusTicker.cancel();CadenceStore.stopFocus(this);show("focus");}).show());
    }'''
replace_method(s,"    private void renderActiveFocus() {",active)

# Keep the app's permanent shell on the animated black-glass background.
if "shell.setBackground(new CadenceGlassBackground());" not in s:
    if "shell.setBackgroundColor(BG);" in s:s=s.replace("shell.setBackgroundColor(BG);","shell.setBackground(new CadenceGlassBackground());",1)
    elif "shell.setBackgroundColor(Color.BLACK);" in s:s=s.replace("shell.setBackgroundColor(Color.BLACK);","shell.setBackground(new CadenceGlassBackground());",1)

activity.write_text(s,encoding="utf-8")

# Generate smoother, lower-edge audio with reduced high-frequency grit and gentle loudness.
RATE=22050
def write_white():
    rng=random.Random(20261221);a=b=0.0;data=bytearray();n=RATE*60;fade=RATE*2
    for i in range(n):
        raw=rng.uniform(-1,1)
        a+=.19*(raw-a);b+=.19*(a-b)
        env=min(1.0,i/fade,(n-1-i)/fade)
        sample=(.82*b+.08*raw)*.52*max(0.0,env)
        data.extend(struct.pack("<h",int(max(-1,min(1,sample))*32767)))
    with wave.open(str(RAW/"cadence_white.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(data)
def write_wind():
    rng=random.Random(20261222);low=mid=upper=0.0;data=bytearray();n=RATE*72;fade=RATE*3
    for i in range(n):
        t=i/RATE;raw=rng.uniform(-1,1)
        low+=.018*(raw-low);mid+=.065*(raw-mid);upper+=.16*(raw-upper)
        body=(mid-low)*.85+(upper-mid)*.20
        gust=.78+.11*math.sin(2*math.pi*t/29.0)+.06*math.sin(2*math.pi*t/43.0+.7)
        env=min(1.0,i/fade,(n-1-i)/fade)
        sample=body*1.9*gust*max(0.0,env)
        data.extend(struct.pack("<h",int(max(-1,min(1,sample))*32767)))
    with wave.open(str(RAW/"cadence_wind_ambience.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(data)
write_white();write_wind()
for stem in ("cadence_white","cadence_wind_ambience"):
    for ext in (".mp3",".m4a",".ogg"):
        stale=RAW/(stem+ext)
        if stale.exists():stale.unlink()
print("Cadence precision pass: fixed Focus dial, aligned Pomodoro controls, animated H/M duration picker, smoother white noise and wind.")
