from pathlib import Path

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text(encoding="utf-8")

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

# Remove all voice output and voice input, including story, guide, and assistant paths.
for call in (
    "speakShreya(dialogue[scene[0]]);",
    "speakShreya(shreyaPageDescription(target));",
    "speakShreya(a);",
):
    s = s.replace(call, "")
if "    private void speakShreya(String text){" in s:
    s = replace_method(s, "    private void speakShreya(String text){", "")
if "private void startShreyaListening(" in s:
    s = replace_method(s, "private void startShreyaListening(", "")
for line in (
    '    private android.media.MediaPlayer shreyaPlayer;\n',
    '    private String lastShreyaSpeech="";\n',
    '    private TextView shreyaVoiceStatusView;\n',
    '    private volatile boolean shreyaVoiceBusy=false;\n',
    '    private static final String SHREYA_VOICE_ENDPOINT = "https://shreya-voice-service.onrender.com/v1/speak";\n',
    '    private static final int SHREYA_AUDIO_PERMISSION=7314;\n',
):
    s = s.replace(line, "")
s = s.replace(
    '    @Override protected void onDestroy(){stopCinematicScore();super.onDestroy();if(shreyaPlayer!=null){try{shreyaPlayer.release();}catch(Exception ignored){}shreyaPlayer=null;}}',
    '    @Override protected void onDestroy(){stopCinematicScore();super.onDestroy();}'
)
speech_result = """        if(requestCode==SHREYA_AUDIO_PERMISSION){
            if(resultCode==RESULT_OK && data!=null){
                java.util.ArrayList<String> spoken=data.getStringArrayListExtra(android.speech.RecognizerIntent.EXTRA_RESULTS);
                if(spoken!=null && !spoken.isEmpty()){
                    android.widget.Toast.makeText(this,"Speech captured. You can review and send it.",android.widget.Toast.LENGTH_SHORT).show();
                    // The conversation input remains editable; recognition is intentionally user-initiated.
                    android.view.View focused=getCurrentFocus();
                    if(focused instanceof EditText){EditText field=(EditText)focused;field.setText(spoken.get(0));field.setSelection(field.length());}
                }
            }
            return;
        }
"""
s = s.replace(speech_result, "")
s = s.replace(
    '        TextView voice=txt("▶  PLAY SHREYA\'S INTRO",9,0xffc7b5d9,true);voice.setOnClickListener(v->speakShreya("Hi, I\'m Shreya. What would you like to work through?"));intro.addView(voice);',
    ""
)
s = s.replace(
    '        LinearLayout actions=new LinearLayout(this);Button send=button("Send message"),mic=button("Speak");actions.addView(send,new LinearLayout.LayoutParams(0,dp(45),1));actions.addView(mic,new LinearLayout.LayoutParams(0,dp(45),1));page.addView(actions,m(-1,-2,0,0,0,12));',
    '        LinearLayout actions=new LinearLayout(this);Button send=button("Send message");actions.addView(send,new LinearLayout.LayoutParams(-1,dp(45)));page.addView(actions,m(-1,-2,0,0,0,12));'
)
s = s.replace(
    '        send.setOnClickListener(v->{String q=input.getText().toString().trim();if(q.isEmpty())return;String a=shreyaLocalReply(q);shreyaSaveTurn(q,a);show("shreya_assistant");});\n        mic.setOnClickListener(v->startShreyaListening(input,new TextView(this),mic));',
    '        send.setOnClickListener(v->{String q=input.getText().toString().trim();if(q.isEmpty())return;String a=shreyaLocalReply(q);shreyaSaveTurn(q,a);show("shreya_assistant");});'
)

# Schedule editor: real columns for label/value; never align with literal spaces.
old = """        TextView from=optionRow("START",displayClock(draftStartMinutes)),to=optionRow("END",displayClock(draftEndMinutes));
        from.setOnClickListener(v->new TimePickerDialog(this,(view,h,mn)->{draftStartMinutes=h*60+mn;from.setText("START                         "+displayClock(draftStartMinutes)+"   ›");},draftStartMinutes/60,draftStartMinutes%60,false).show());
        to.setOnClickListener(v->new TimePickerDialog(this,(view,h,mn)->{draftEndMinutes=h*60+mn;to.setText("END                         "+displayClock(draftEndMinutes)+"   ›");},draftEndMinutes/60,draftEndMinutes%60,false).show());
        content.addView(from,m(-1,dp(54),0,0,0,7));content.addView(to,m(-1,dp(54),0,0,0,15));"""
new = """        LinearLayout from=scheduleTimeRow("Start",displayScheduleClock(draftStartMinutes));
        LinearLayout to=scheduleTimeRow("End",displayScheduleClock(draftEndMinutes));
        TextView fromValue=(TextView)from.getChildAt(1),toValue=(TextView)to.getChildAt(1);
        from.setOnClickListener(v->showScheduleTimePicker("Start time",draftStartMinutes,n->{draftStartMinutes=n;fromValue.setText(displayScheduleClock(n));animateScheduleValue(fromValue);}));
        to.setOnClickListener(v->showScheduleTimePicker("End time",draftEndMinutes,n->{draftEndMinutes=n;toValue.setText(displayScheduleClock(n));animateScheduleValue(toValue);}));
        content.addView(from,m(-1,dp(54),0,0,0,7));content.addView(to,m(-1,dp(54),0,0,0,15));"""
if old not in s:
    raise RuntimeError("Schedule time window source block changed")
s = s.replace(old, new, 1)

helpers = r'''
    private String displayScheduleClock(int minutes){
        int h=(minutes/60)%24,mn=minutes%60;String suffix=h<12?"am":"pm";int hour=h%12;if(hour==0)hour=12;
        return String.format(java.util.Locale.getDefault(),"%d:%02d%s",hour,mn,suffix);
    }
    private LinearLayout scheduleTimeRow(String label,String value){
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(dp(16),0,dp(14),0);row.setBackground(bg(PANEL2,14));
        TextView left=txt(label,14,WHITE,true);row.addView(left,new LinearLayout.LayoutParams(0,-1,1));
        TextView right=txt(value,14,0xffe2d0f4,true);right.setGravity(Gravity.CENTER_VERTICAL|Gravity.RIGHT);right.setSingleLine(true);
        row.addView(right,new LinearLayout.LayoutParams(-2,-1));row.addView(txt("  ›",19,0xff9d8bac,true));
        row.setClickable(true);row.setFocusable(true);return row;
    }
    private void animateScheduleValue(View view){
        view.animate().cancel();view.setScaleX(.94f);view.setScaleY(.94f);view.setAlpha(.55f);
        view.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(220)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.65f)).start();
    }
    private void showScheduleTimePicker(String title,int current,MinutePicked picked){
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(19),dp(17),dp(19),dp(16));panel.setBackground(bg(0xff211c29,24));panel.setElevation(dp(18));
        TextView handle=txt("━━━━",10,0xff82768f,true);handle.setGravity(Gravity.CENTER);panel.addView(handle,m(-1,dp(15),0,0,0,8));
        panel.addView(txt(title.toUpperCase(java.util.Locale.ROOT),10,0xffc9b3df,true),m(-1,dp(18),0,0,0,3));
        panel.addView(txt("Set the exact time",19,WHITE,true),m(-1,-2,0,0,0,12));
        int hour24=(current/60)%24,minute=current%60,hour12=hour24%12;if(hour12==0)hour12=12;
        android.widget.NumberPicker hp=new android.widget.NumberPicker(this);hp.setMinValue(1);hp.setMaxValue(12);hp.setValue(hour12);hp.setWrapSelectorWheel(true);
        android.widget.NumberPicker mp=new android.widget.NumberPicker(this);mp.setMinValue(0);mp.setMaxValue(59);mp.setValue(minute);mp.setFormatter(v->String.format(java.util.Locale.US,"%02d",v));mp.setWrapSelectorWheel(true);
        android.widget.NumberPicker ap=new android.widget.NumberPicker(this);ap.setMinValue(0);ap.setMaxValue(1);ap.setDisplayedValues(new String[]{"AM","PM"});ap.setValue(hour24<12?0:1);ap.setWrapSelectorWheel(false);
        for(android.widget.NumberPicker np:new android.widget.NumberPicker[]{hp,mp,ap})np.setDescendantFocusability(android.widget.NumberPicker.FOCUS_BLOCK_DESCENDANTS);
        LinearLayout wheels=new LinearLayout(this);wheels.setGravity(Gravity.CENTER);wheels.setBackground(bg(0xff2a2433,18));wheels.setPadding(dp(6),dp(7),dp(6),dp(7));
        wheels.addView(hp,new LinearLayout.LayoutParams(0,dp(142),1.15f));wheels.addView(mp,new LinearLayout.LayoutParams(0,dp(142),1.15f));wheels.addView(ap,new LinearLayout.LayoutParams(0,dp(142),.9f));
        panel.addView(wheels,m(-1,dp(156),0,0,0,8));
        TextView preview=txt("",23,0xffeadcf8,true);preview.setGravity(Gravity.CENTER);panel.addView(preview,m(-1,dp(42),0,0,0,11));
        Runnable update=()->preview.setText(String.format(java.util.Locale.getDefault(),"%d:%02d%s",hp.getValue(),mp.getValue(),ap.getValue()==0?"am":"pm"));
        android.widget.NumberPicker.OnValueChangeListener changed=(picker,oldV,newV)->{update.run();animateScheduleValue(preview);};
        hp.setOnValueChangedListener(changed);mp.setOnValueChangedListener(changed);ap.setOnValueChangedListener(changed);update.run();
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=txt("CANCEL",10,MUTED,true);cancel.setGravity(Gravity.CENTER);TextView apply=txt("SET TIME  ↗",10,WHITE,true);apply.setGravity(Gravity.CENTER);apply.setBackground(bg(0xff68527d,14));
        actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(46),1));actions.addView(apply,new LinearLayout.LayoutParams(0,dp(46),1));panel.addView(actions);
        cancel.setOnClickListener(v->dialog.dismiss());apply.setOnClickListener(v->{int h=hp.getValue()%12+(ap.getValue()==1?12:0);int value=h*60+mp.getValue();dialog.dismiss();picked.picked(value);});
        dialog.setContentView(panel);android.view.Window w=dialog.getWindow();if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(38),-2);w.setGravity(Gravity.CENTER);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.78f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(38),-2);
        panel.setAlpha(0f);panel.setScaleX(.94f);panel.setScaleY(.94f);panel.setTranslationY(dp(16));
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(360).setInterpolator(new android.view.animation.OvershootInterpolator(.72f)).start();
    }

'''
anchor = "    private void renderCreateSchedule() {"
if anchor not in s: raise RuntimeError("Missing renderCreateSchedule anchor")
s = s.replace(anchor, helpers + anchor, 1)

# Rhythm sheet: compact paired switches and choreographed motion.
s = s.replace(
    '        TextView[] tabTitles=new TextView[3];final Runnable[] refresh={null};',
    '        TextView[] tabTitles=new TextView[3];final Runnable[] refresh={null};final Runnable[] syncExtraOptions={null};',
    1
)
s = s.replace(
    '            tile.setOnClickListener(v->{mode[0]=index;refresh[0].run();});',
    '            tile.setOnClickListener(v->{mode[0]=index;refresh[0].run();if(syncExtraOptions[0]!=null)syncExtraOptions[0].run();});',
    1
)
s = s.replace(
    '            options.removeAllViews();',
    '            options.animate().cancel();options.setAlpha(0f);options.setTranslationY(dp(7));options.removeAllViews();',
    1
)
needle = '''        final boolean[] strict={false},blockHome={false};
        LinearLayout extraOptions=new LinearLayout(this);extraOptions.setOrientation(LinearLayout.VERTICAL);
        TextView strictToggle=optionRow("Strict mode","OFF   ›");
        TextView homeToggle=optionRow("Block home screen","OFF   ›");
        strictToggle.setOnClickListener(v->{if(mode[0]==2)return;strict[0]=!strict[0];strictToggle.setText("Strict mode                         "+(strict[0]?"ON":"OFF")+"   ›");strictToggle.setTextColor(strict[0]?0xffd9c1ff:WHITE);});
        homeToggle.setOnClickListener(v->{if(mode[0]==2)return;blockHome[0]=!blockHome[0];homeToggle.setText("Block home screen                 "+(blockHome[0]?"ON":"OFF")+"   ›");homeToggle.setTextColor(blockHome[0]?0xffd9c1ff:WHITE);});
        extraOptions.addView(strictToggle,m(-1,dp(52),0,0,0,7));extraOptions.addView(homeToggle,m(-1,dp(52),0,0,0,0));
        panel.addView(extraOptions,m(-1,-2,0,10,0,0));'''
replacement = '''        final boolean[] strict={false},blockHome={false};
        LinearLayout extraOptions=new LinearLayout(this);extraOptions.setOrientation(LinearLayout.HORIZONTAL);extraOptions.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout strictToggle=new LinearLayout(this);strictToggle.setOrientation(LinearLayout.VERTICAL);strictToggle.setGravity(Gravity.CENTER_VERTICAL);strictToggle.setPadding(dp(12),dp(8),dp(9),dp(8));strictToggle.setBackground(bg(0xff292431,15));
        LinearLayout homeToggle=new LinearLayout(this);homeToggle.setOrientation(LinearLayout.VERTICAL);homeToggle.setGravity(Gravity.CENTER_VERTICAL);homeToggle.setPadding(dp(12),dp(8),dp(9),dp(8));homeToggle.setBackground(bg(0xff292431,15));
        TextView strictTitle=txt("Strict mode",11,WHITE,true),homeTitle=txt("Block home screen",11,WHITE,true);
        TextView strictState=txt("OFF  ·  OPTIONAL",8,MUTED,true),homeState=txt("OFF  ·  OPTIONAL",8,MUTED,true);
        strictToggle.addView(strictTitle);strictToggle.addView(strictState,m(-1,dp(15),0,3,0,0));homeToggle.addView(homeTitle);homeToggle.addView(homeState,m(-1,dp(15),0,3,0,0));
        LinearLayout.LayoutParams strictLp=new LinearLayout.LayoutParams(0,dp(58),1);strictLp.rightMargin=dp(5);LinearLayout.LayoutParams homeLp=new LinearLayout.LayoutParams(0,dp(58),1);homeLp.leftMargin=dp(5);
        extraOptions.addView(strictToggle,strictLp);extraOptions.addView(homeToggle,homeLp);
        syncExtraOptions[0]=()->{boolean enabled=mode[0]!=2;strictToggle.setAlpha(enabled?1f:.42f);homeToggle.setAlpha(enabled?1f:.42f);strictToggle.setEnabled(enabled);homeToggle.setEnabled(enabled);strictState.setText(!enabled?"UNAVAILABLE FOR STOPWATCH":strict[0]?"ON  ·  ENABLED":"OFF  ·  OPTIONAL");homeState.setText(!enabled?"UNAVAILABLE FOR STOPWATCH":blockHome[0]?"ON  ·  ENABLED":"OFF  ·  OPTIONAL");strictToggle.setBackground(bg(strict[0]?0xff493957:0xff292431,15));homeToggle.setBackground(bg(blockHome[0]?0xff493957:0xff292431,15));};
        strictToggle.setOnClickListener(v->{if(mode[0]==2)return;strict[0]=!strict[0];syncExtraOptions[0].run();strictToggle.animate().scaleX(.97f).scaleY(.97f).setDuration(80).withEndAction(()->strictToggle.animate().scaleX(1f).scaleY(1f).setDuration(160).start()).start();});
        homeToggle.setOnClickListener(v->{if(mode[0]==2)return;blockHome[0]=!blockHome[0];syncExtraOptions[0].run();homeToggle.animate().scaleX(.97f).scaleY(.97f).setDuration(80).withEndAction(()->homeToggle.animate().scaleX(1f).scaleY(1f).setDuration(160).start()).start();});
        panel.addView(extraOptions,m(-1,-2,0,dp(10),0,0));syncExtraOptions[0].run();'''
if needle not in s: raise RuntimeError("Old Focus toggle block not found")
s = s.replace(needle, replacement, 1)
# Animate changing rhythm options as a short, soft crossfade.
s = s.replace(
    '            options.removeAllViews();',
    '            options.removeAllViews();',
    1
)
# The options are populated inside refresh; append their entrance after the mode branch.
branch_end = '''                options.addView(tile,m(-1,dp(84),0,0,0,0));
            }
        };
        refresh[0].run();'''
branch_replacement = '''                options.addView(tile,m(-1,dp(84),0,0,0,0));
            }
            options.animate().alpha(1f).translationY(0f).setStartDelay(35).setDuration(230).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        };
        refresh[0].run();'''
if branch_end not in s: raise RuntimeError("Focus mode refresh end not found")
s = s.replace(branch_end, branch_replacement, 1)
s = s.replace(
    '        panel.setAlpha(0f);panel.setTranslationY(dp(18));panel.animate().alpha(1f).translationY(0f).setDuration(240).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();',
    '''        panel.setAlpha(0f);panel.setScaleX(.965f);panel.setScaleY(.965f);panel.setTranslationY(dp(34));
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(410)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.62f)).start();
        handle.setAlpha(0f);handle.animate().alpha(1f).setStartDelay(90).setDuration(220).start();
        tabs.setAlpha(0f);tabs.setTranslationY(dp(9));tabs.animate().alpha(1f).translationY(0f).setStartDelay(115).setDuration(260).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        extraOptions.setAlpha(0f);extraOptions.setTranslationY(dp(8));extraOptions.animate().alpha(1f).translationY(0f).setStartDelay(190).setDuration(270).start();
        go.setAlpha(0f);go.setTranslationY(dp(8));go.animate().alpha(1f).translationY(0f).setStartDelay(240).setDuration(260).start();''',
    1
)

# Cadenza identity renames the original voice symbols; remove those renamed paths too.
if "private void speakCadenza(" in s:
    s = replace_method(s, "private void speakCadenza(", "")
if "private void startCadenzaListening(" in s:
    s = replace_method(s, "private void startCadenzaListening(", "")
import re
s = re.sub(r"\s*speakCadenza\([^;]*\);", "", s)
for line in (
    '    private String lastCadenzaSpeech="";\n',
    '    private static final String CADENZA_VOICE_ENDPOINT = "https://shreya-voice-service.onrender.com/v1/speak";\n',
    '    private static final int CADENZA_AUDIO_PERMISSION=7314;\n',
):
    s = s.replace(line, "")
s = "\n".join(line for line in s.splitlines() if "PLAY CADENZA'S INTRO" not in line)
# Remove any residual Android speech-recognition helper by its enclosing method boundary.
if "android.speech.SpeechRecognizer" in s:
    speech_at = s.find("android.speech.SpeechRecognizer")
    method_start = s.rfind("    private void ", 0, speech_at)
    method_end = s.find("\n    private ", speech_at)
    if method_start < 0 or method_end < 0:
        raise RuntimeError("Could not isolate residual speech-recognition method")
    s = s[:method_start] + s[method_end + 1:]

# Remove the obsolete speech-recognition result branch from Activity callbacks.
for audio_permission in ("SHREYA_AUDIO_PERMISSION", "CADENZA_AUDIO_PERMISSION"):
    activity_result = s.find("protected void onActivityResult")
    audio_index = s.find(audio_permission, activity_result if activity_result >= 0 else 0)
    if audio_index >= 0:
        speech_branch = s.rfind("if", 0, audio_index)
        open_brace = s.find("{", audio_index)
        depth = 0
        branch_end = -1
        for pos in range(open_brace, len(s)):
            if s[pos] == "{":
                depth += 1
            elif s[pos] == "}":
                depth -= 1
                if depth == 0:
                    branch_end = pos + 1
                    break
        if speech_branch < 0 or branch_end < 0:
            raise RuntimeError("Could not isolate obsolete speech result branch")
        s = s[:speech_branch] + s[branch_end:]

# Remove any orphaned microphone click listener after the assistant UI is made text-only.
s = "\n".join(line for line in s.splitlines() if "startCadenzaListening(" not in line and "startShreyaListening(" not in line)


# Fine vertical alignment: remove font padding and place both baselines on the same visual centre.
s=s.replace(
'''        row.setPadding(dp(16),0,dp(14),0);row.setBackground(bg(PANEL2,14));
        TextView left=txt(label,14,WHITE,true);row.addView(left,new LinearLayout.LayoutParams(0,-1,1));
        TextView right=txt(value,14,0xffe2d0f4,true);right.setGravity(Gravity.CENTER_VERTICAL|Gravity.RIGHT);right.setSingleLine(true);
        row.addView(right,new LinearLayout.LayoutParams(-2,-1));row.addView(txt("  ›",19,0xff9d8bac,true));''',
'''        row.setPadding(dp(16),0,dp(14),0);row.setBackground(bg(PANEL2,14));row.setBaselineAligned(false);
        TextView left=txt(label,14,WHITE,true);left.setIncludeFontPadding(false);left.setGravity(Gravity.CENTER_VERTICAL|Gravity.LEFT);left.setTranslationY(dp(1));row.addView(left,new LinearLayout.LayoutParams(0,-1,1));
        TextView right=txt(value,14,0xffe2d0f4,true);right.setIncludeFontPadding(false);right.setGravity(Gravity.CENTER_VERTICAL|Gravity.RIGHT);right.setSingleLine(true);right.setTranslationY(dp(1));
        row.addView(right,new LinearLayout.LayoutParams(-2,-1));TextView arrow=txt("  ›",19,0xff9d8bac,true);arrow.setIncludeFontPadding(false);arrow.setGravity(Gravity.CENTER_VERTICAL);arrow.setTranslationY(dp(1));row.addView(arrow);''',1)

# Active Focus: put scene, music and protection controls in a compact top-right toolbar.
active_start=s.find("    private void renderActiveFocus() {")
active_end=s.find("\n    private ",active_start+20)
if active_start<0 or active_end<0: raise RuntimeError("Active Focus method boundaries missing")
active=r'''    private void renderActiveFocus() {
        content.setPadding(dp(22),dp(16),dp(22),dp(24));content.setGravity(Gravity.CENTER_HORIZONTAL);
        String mode=CadenceStore.sessionMode(this);
        LinearLayout tools=new LinearLayout(this);tools.setGravity(Gravity.RIGHT|Gravity.CENTER_VERTICAL);
        LinearLayout sceneControl=focusControl("◈","SCENE"),musicControl=focusControl("♫","MUSIC"),settingsControl=focusControl("⋮","SETTINGS");
        tools.addView(sceneControl,m(dp(53),dp(54),0,0,dp(4),0));
        tools.addView(musicControl,m(dp(53),dp(54),0,0,dp(4),0));
        tools.addView(settingsControl,m(dp(53),dp(54),0,0,0,0));
        content.addView(tools,m(-1,dp(56),0,0,0,10));
        animateFocusControl(sceneControl,40);animateFocusControl(musicControl,85);animateFocusControl(settingsControl,130);
        sceneControl.setOnClickListener(v->{wobbleFocusControl(sceneControl);CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        musicControl.setOnClickListener(v->{wobbleFocusControl(musicControl);CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        settingsControl.setOnClickListener(v->{wobbleFocusControl(settingsControl);showActiveFocusSettings(settingsControl);});

        content.addView(txt("CADENCE  ·  FOCUS ACTIVE",10,0xffd6c1eb,true),m(-1,-2,0,0,0,8));
        content.addView(txt("Stay with the task.",24,WHITE,true),m(-1,-2,0,0,0,5));
        content.addView(txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true),m(-1,-2,0,0,0,12));
        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);float fraction=.18f;
        if(!"stopwatch".equals(mode)){long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));}
        ring.setProgress(fraction);dial.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(242),dp(242),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),37,WHITE,true);clock.setGravity(Gravity.CENTER);
        centre.addView(clock,m(-1,-2,0,0,0,4));centre.addView(txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",9,MUTED,true));
        dial.addView(centre,new android.widget.FrameLayout.LayoutParams(-1,-1));content.addView(dial,m(-1,dp(258),0,dp(3),0,8));
        dial.setAlpha(0f);dial.setScaleX(.94f);dial.setScaleY(.94f);dial.setTranslationY(dp(10));
        dial.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setStartDelay(90).setDuration(430).setInterpolator(new android.view.animation.OvershootInterpolator(.55f)).start();
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"Keep your attention on one task.",11,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,-2,0,0,0,13));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);

        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");content.addView(pause,m(-1,dp(54),0,dp(10),0,8));
        pause.setOnClickListener(v->{if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}show("active_focus");});
        Button end=button("End session");content.addView(end,m(-1,dp(50),0,dp(5),0,0));
        end.setOnClickListener(v->showEndFocusDialog());
    }'''
s=s[:active_start]+active+s[active_end:]

helpers=r'''
    private LinearLayout focusControl(String symbol,String caption){
        LinearLayout wrap=new LinearLayout(this);wrap.setOrientation(LinearLayout.VERTICAL);wrap.setGravity(Gravity.CENTER);
        android.graphics.drawable.GradientDrawable surface=bg(0xff292431,14);surface.setStroke(dp(1),0xff51445f);
        TextView glyph=txt(symbol,19,0xffe4d4f4,true);glyph.setGravity(Gravity.CENTER);
        wrap.addView(glyph,m(-1,dp(31),0,0,0,0));
        TextView note=txt(caption,7,0xffbcb0ca,true);note.setGravity(Gravity.CENTER);wrap.addView(note,m(-1,dp(12),0,0,0,0));
        wrap.setBackground(surface);wrap.setElevation(dp(4));wrap.setContentDescription(caption.toLowerCase(java.util.Locale.ROOT));
        return wrap;
    }
    private void animateFocusControl(View view,long delay){
        view.setAlpha(0f);view.setTranslationY(dp(-7));view.setScaleX(.9f);view.setScaleY(.9f);
        view.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(delay).setDuration(330)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.8f)).start();
    }
    private void wobbleFocusControl(View view){
        view.animate().cancel();view.setRotation(0f);view.animate().rotation(-5f).scaleX(.96f).scaleY(.96f).setDuration(75)
            .withEndAction(()->view.animate().rotation(4f).scaleX(1.02f).scaleY(1.02f).setDuration(90)
            .withEndAction(()->view.animate().rotation(0f).scaleX(1f).scaleY(1f).setDuration(170).setInterpolator(new android.view.animation.OvershootInterpolator(1.1f)).start()).start()).start();
    }
    private void showActiveFocusSettings(View anchor){
        android.widget.PopupMenu popup=new android.widget.PopupMenu(this,anchor);
        boolean timed=!"stopwatch".equals(CadenceStore.sessionMode(this));
        boolean strict=CadenceStore.strictMode(this),home=CadenceStore.blockHomeScreen(this);
        android.view.MenuItem strictItem=popup.getMenu().add(0,1,0,timed?"Strict mode":"Strict mode · timed sessions only");
        strictItem.setCheckable(true);strictItem.setChecked(strict);strictItem.setEnabled(timed&&!strict);
        android.view.MenuItem homeItem=popup.getMenu().add(0,2,1,timed?"Block Home Screen":"Block Home Screen · timed sessions only");
        homeItem.setCheckable(true);homeItem.setChecked(home);homeItem.setEnabled(timed&&!home);
        popup.setOnMenuItemClickListener(item->{
            if(item.getItemId()==1&&!CadenceStore.strictMode(this)){CadenceStore.configureSessionOptions(this,true,CadenceStore.blockHomeScreen(this));CadenceUiSounds.play(this,"save");show("active_focus");return true;}
            if(item.getItemId()==2&&!CadenceStore.blockHomeScreen(this)){CadenceStore.configureSessionOptions(this,CadenceStore.strictMode(this),true);CadenceUiSounds.play(this,"save");show("active_focus");return true;}
            return false;
        });
        popup.show();
    }
'''
anchor="    private void showScheduleTimePicker("
if anchor not in s: raise RuntimeError("Helper insertion anchor missing")
if "private void focusControl(String symbol,String caption)" not in s:
    s=s.replace(anchor,helpers+"\n"+anchor,1)

# A restrained entrance and tactile wobble for only the Block setup cards.
block_helpers=r'''
    private View animateBlockCard(View view,long delay){
        view.setAlpha(0f);view.setTranslationY(dp(13));view.setScaleX(.965f);view.setScaleY(.965f);
        view.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(delay).setDuration(420)
            .setInterpolator(new android.view.animation.OvershootInterpolator(.62f)).start();
        view.setOnTouchListener((v,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){
                v.animate().cancel();v.animate().scaleX(.985f).scaleY(.985f).rotation(-.35f).setDuration(85).start();
            }else if(event.getAction()==android.view.MotionEvent.ACTION_UP||event.getAction()==android.view.MotionEvent.ACTION_CANCEL){
                v.animate().scaleX(1f).scaleY(1f).rotation(0f).setDuration(230).setInterpolator(new android.view.animation.OvershootInterpolator(1.05f)).start();
            }
            return false;
        });
        return view;
    }
'''
anchor="    private LinearLayout scheduleTimeRow("
if anchor not in s: raise RuntimeError("Block animation helper anchor missing")
if "private View animateBlockCard(View view,long delay)" not in s:
    s=s.replace(anchor,block_helpers+"\n"+anchor,1)

# Wrap the Choose Apps and Protection Setup cards on Blocks without animating the entire page.
def animate_named_cards(method_name,next_name):
    global s
    a=s.find(method_name);b=s.find(next_name,a+len(method_name))
    if a<0 or b<0:return
    chunk=s[a:b];out=[]
    for line in chunk.splitlines():
        if "content.addView(navCard(" in line and any(k in line.lower() for k in ("choose","protection setup","permissions & special access","permission setup")):
            line=line.replace("content.addView(navCard(","content.addView(animateBlockCard(navCard(",1)
            pos=line.rfind("),m(")
            if pos>=0:
                delay=70 if "choose" in line.lower() else 145
                line=line[:pos+1]+","+str(delay)+")"+line[pos+1:]
        out.append(line)
    s=s[:a]+"\n".join(out)+s[b:]
animate_named_cards("    private void renderBlocks() {","    private void renderApps() {")

# Give the actual Permission Setup cards the same contained entrance treatment.
pa=s.find("    private void renderPermissions() {");pb=s.find("\n    private ",pa+20)
if pa>=0 and pb>pa:
    chunk=s[pa:pb];lines=chunk.splitlines();count=0;out=[]
    for line in lines:
        if "content.addView(settingInfo(" in line and count<2:
            line=line.replace("content.addView(settingInfo(","content.addView(animateBlockCard(settingInfo(",1)
            pos=line.rfind("));")
            if pos>=0:
                line=line[:pos]+"),"+str(70+count*90)+")"+line[pos+1:];count+=1
        out.append(line)
    s=s[:pa]+"\n".join(out)+s[pb:]

# Shorten Advanced Protection to clear one-line actions; keep the existing saved switches.
s=s.replace('''if(!managed)content.addView(note("Advanced system restrictions require Cadence to be provisioned as Android device owner. A normal APK install cannot grant these powers. Standard blocking remains available; do not reset your everyday phone just to enable managed mode."),m(-1,-2,0,0,0,8));
        else content.addView(note("These restrictions apply only during a timed Focus session and are released when the session ends."),m(-1,-2,0,0,0,8));
        addAdvancedProtectionTile("Block floating windows","Suppress supported overlay windows during Focus.","advanced_block_windows",managed);
        addAdvancedProtectionTile("Block distracting apps in split screen","Use managed single-app Focus mode.","advanced_block_split",managed);''',
'''addAdvancedProtectionTile("Block floating windows for blocked apps","","advanced_block_windows",managed);
        addAdvancedProtectionTile("Block split screen for blocked apps","","advanced_block_split",managed);''')

# Make advanced protection rows compact, spring-animated, and retain their original settings keys.
if "private void addAdvancedProtectionTile(" in s:
    tile=r'''    private void addAdvancedProtectionTile(String title,String detail,String key,boolean managed){
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(13),dp(7),dp(12),dp(7));
        row.setBackground(bg(0xff211e29,15));row.setElevation(dp(2));
        TextView glyph=txt("◈",16,0xffc7a6ef,true);glyph.setGravity(Gravity.CENTER);row.addView(glyph,m(dp(28),dp(34),0,0,dp(9),0));
        TextView label=txt(title,12,WHITE,true);label.setGravity(Gravity.CENTER_VERTICAL);row.addView(label,new LinearLayout.LayoutParams(0,-1,1));
        android.widget.Switch toggle=new android.widget.Switch(this);android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        toggle.setChecked(prefs.getBoolean(key,false));toggle.setEnabled(managed);
        toggle.setOnCheckedChangeListener((button,on)->prefs.edit().putBoolean(key,on).apply());row.addView(toggle);
        row.setOnClickListener(v->{if(!managed)new android.app.AlertDialog.Builder(this).setTitle("Protection unavailable").setMessage("This Android restriction needs managed-device access. Standard app blocking remains available.").setPositiveButton("OK",null).show();else toggle.setChecked(!toggle.isChecked());});
        content.addView(animateBlockCard(row,80),m(-1,dp(54),0,0,0,7));
    }'''
    s=replace_method(s,"    private void addAdvancedProtectionTile(",tile)



# Keep the two Advanced Protection controls concise and visible in every source revision.
s=re.sub(r'"Block [^"]*floating windows[^"]*"','"Block floating windows for blocked apps"',s,flags=re.I)
s=re.sub(r'"Block [^"]*split screen[^"]*"','"Block split screen for blocked apps"',s,flags=re.I)
s="\n".join(line for line in s.splitlines() if "Advanced system restrictions require Cadence" not in line and "These restrictions apply only during a timed Focus session" not in line)
if "Block split screen for blocked apps" not in s:
    block_start=s.find("    private void renderBlocks() {")
    block_end=s.find("    private void renderApps() {",block_start)
    if block_start<0 or block_end<0: raise RuntimeError("Blocks page boundaries missing for Advanced Protection")
    chunk=s[block_start:block_end]
    insert='''        content.addView(section("ADVANCED PROTECTION"),m(-1,-2,0,14,0,7));
        boolean managed=CadenceDevicePolicy.isDeviceOwner(this);
        addAdvancedProtectionTile("Block floating windows for blocked apps","","advanced_block_windows",managed);
        addAdvancedProtectionTile("Block split screen for blocked apps","","advanced_block_split",managed);
'''
    anchor='        content.addView(navCard("Permissions'
    pos=chunk.find(anchor)
    if pos<0: pos=chunk.rfind("    }")
    if pos<0: raise RuntimeError("Advanced Protection insertion point missing")
    chunk=chunk[:pos]+insert+chunk[pos:]
    s=s[:block_start]+chunk+s[block_end:]
if "private void addAdvancedProtectionTile(" not in s:
    tile=r'''    private void addAdvancedProtectionTile(String title,String detail,String key,boolean managed){
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(13),dp(7),dp(12),dp(7));row.setBackground(bg(0xff211e29,15));
        TextView glyph=txt("◈",16,0xffc7a6ef,true);glyph.setGravity(Gravity.CENTER);row.addView(glyph,m(dp(28),dp(34),0,0,dp(9),0));
        TextView label=txt(title,12,WHITE,true);label.setGravity(Gravity.CENTER_VERTICAL);row.addView(label,new LinearLayout.LayoutParams(0,-1,1));
        android.widget.Switch toggle=new android.widget.Switch(this);android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        toggle.setChecked(prefs.getBoolean(key,false));toggle.setEnabled(managed);toggle.setOnCheckedChangeListener((button,on)->prefs.edit().putBoolean(key,on).apply());row.addView(toggle);
        row.setOnClickListener(v->{if(!managed)new android.app.AlertDialog.Builder(this).setTitle("Protection unavailable").setMessage("This Android restriction needs managed-device access. Standard app blocking remains available.").setPositiveButton("OK",null).show();else toggle.setChecked(!toggle.isChecked());});
        content.addView(animateBlockCard(row,80),m(-1,dp(54),0,0,0,7));
    }'''
    s=s.replace("    private void showScheduleTimePicker(",tile+"\n    private void showScheduleTimePicker(",1)

# Fail closed if a playback/input path or old schedule picker remains.
for forbidden in ("speakShreya(", "speakCadenza(", "SpeechRecognizer", "RecognizerIntent", "SHREYA_AUDIO_PERMISSION", "CADENZA_AUDIO_PERMISSION", "CADENZA_VOICE_ENDPOINT", "shreya-voice-service.onrender.com", 'button("Speak")', "PLAY SHREYA'S INTRO", "PLAY CADENZA'S INTRO"):
    if forbidden in s:
        matches = []
        lines = s.splitlines()
        for i, line in enumerate(lines):
            if forbidden in line:
                matches.append(" / ".join(x.strip() for x in lines[max(0,i-3):min(len(lines),i+2)]))
        raise RuntimeError("Voice path remains: " + forbidden + " :: " + " | ".join(matches[:8]))
if 'new TimePickerDialog(this' in s[s.find("private void renderCreateSchedule"):]:
    raise RuntimeError("Default schedule TimePickerDialog remains")
if "START                         " in s or "END                         " in s:
    raise RuntimeError("Space-padded schedule rows remain")

p.write_text(s, encoding="utf-8")
print("Cadence polish applied: voice removed, schedule picker aligned/custom, Focus sheet compact and animated.")
