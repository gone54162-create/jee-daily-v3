from pathlib import Path

pkg = Path("app/src/main/java/com/jeedaily/v3")
activity = pkg / "CadenceActivity.java"
store = pkg / "CadenceStore.java"
assert activity.exists() and store.exists(), "Cadence foundation sources were not generated"

s = store.read_text(encoding="utf-8")
# Persist pause state using wall-clock deadlines so sessions continue across screen-off and process recreation.
needle = '    static boolean sessionRunning(Context c) { return focusEnd(c)>System.currentTimeMillis(); }'
replacement = '''    static boolean sessionPaused(Context c) { return p(c).getBoolean("session_paused",false); }
    static long pausedRemaining(Context c) { return p(c).getLong("paused_remaining",0L); }
    static void pauseFocus(Context c) {
        if(!sessionRunning(c) || sessionPaused(c)) return;
        long remaining="stopwatch".equals(sessionMode(c)) ? Math.max(0L,System.currentTimeMillis()-sessionStarted(c)) : Math.max(0L,focusEnd(c)-System.currentTimeMillis());
        p(c).edit().putBoolean("session_paused",true).putLong("paused_remaining",remaining).putLong("focus_end",0L).apply();
    }
    static void resumeFocus(Context c) {
        if(!sessionPaused(c)) return;
        long now=System.currentTimeMillis(), remaining=pausedRemaining(c);
        if("stopwatch".equals(sessionMode(c))) p(c).edit().putLong("session_started",now-remaining).putLong("focus_end",Long.MAX_VALUE).putBoolean("session_paused",false).remove("paused_remaining").apply();
        else p(c).edit().putLong("focus_end",now+remaining).putBoolean("session_paused",false).remove("paused_remaining").apply();
    }
    static boolean sessionRunning(Context c) { return sessionPaused(c) || focusEnd(c)>System.currentTimeMillis(); }'''
assert needle in s, "sessionRunning insertion point not found"
s=s.replace(needle,replacement,1)
s=s.replace('static void stopFocus(Context c) { recordFocus(c); p(c).edit().remove("focus_end").remove("session_started").putString("session_phase","focus").apply(); }',
'''static void stopFocus(Context c) { if(!sessionPaused(c)) recordFocus(c); p(c).edit().remove("focus_end").remove("session_started").remove("paused_remaining").putBoolean("session_paused",false).putString("session_phase","focus").apply(); }''',1)
store.write_text(s,encoding="utf-8")

s = activity.read_text(encoding="utf-8")
# Dedicated active-session destination; remove bottom navigation while it is open.
needle = '        shell.addView(nav,new LinearLayout.LayoutParams(-1,dp(72)));'
assert needle in s, "navigation insertion point not found"
s=s.replace(needle,'''        if(target.equals("active_focus")) nav.setVisibility(View.GONE);
        shell.addView(nav,new LinearLayout.LayoutParams(-1,dp(72)));''',1)
needle = '        else if(target.equals("focus_environment")) renderFocusEnvironment();'
assert needle in s, "focus environment route not found"
s=s.replace(needle,needle+'\\n        else if(target.equals("active_focus")) renderActiveFocus();\\n        else if(target.equals("session_presets")) renderSessionPresets();',1)

# Add shortcuts to the existing Focus page without removing its current dashboard sections.
needle = '        Button start=button(CadenceStore.sessionRunning(this)?"End focus session":"Start focus timer");'
assert needle in s, "Focus start button not found"
s=s.replace(needle,'''        content.addView(navCard("Session presets","Save and reuse named study sessions",()->show("session_presets")),m(-1,-2,0,0,0,8));
        content.addView(navCard("Focus timer display","Switch circular / digital timer style",()->{
            android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String current=p.getString("focus_timer_style","circular");
            p.edit().putString("focus_timer_style",current.equals("circular")?"digital":"circular").apply();
            android.widget.Toast.makeText(this,"Timer style preference saved",android.widget.Toast.LENGTH_SHORT).show();
        }),m(-1,-2,0,0,0,8));
        Button start=button(CadenceStore.sessionRunning(this)?"Open active session":"Start focus timer");''',1)
# Open the dedicated active screen after starting a session.
s=s.replace('            show("focus");\\n        });\\n        refresh[0].run();','            show("active_focus");\\n        });\\n        refresh[0].run();',1)
s=s.replace('        show("focus");\\n    }\\n    private void startFocusTicker()', '        show("active_focus");\\n    }\\n    private void startFocusTicker()',1)

# Make the main CTA reopen the active session rather than ending it from the dashboard.
s=s.replace('if(CadenceStore.sessionRunning(this)) { CadenceStore.stopFocus(this); if(focusTicker!=null)focusTicker.cancel(); show("focus"); } else showSessionSheet();',
            'if(CadenceStore.sessionRunning(this)) { show("active_focus"); } else showSessionSheet();',1)

anchor='    private String elapsedClock(long ms)'
assert anchor in s, "CadenceActivity helper insertion point not found"
methods = r'''    private void renderActiveFocus() {
        content.setPadding(dp(24),dp(26),dp(24),dp(24));
        content.setGravity(Gravity.CENTER_HORIZONTAL);
        content.addView(txt("CADENCE  ·  FOCUS ACTIVE",11,GREEN,true),m(-1,-2,0,dp(18),0,10));
        content.addView(txt("Stay with the task.",25,WHITE,true),m(-1,-2,0,0,0,8));
        content.addView(txt(CadenceStore.sessionMode(this).toUpperCase(java.util.Locale.ROOT)+" SESSION",10,MUTED,true),m(-1,-2,0,0,0,22));
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),42,WHITE,true);
        clock.setGravity(Gravity.CENTER);
        content.addView(clock,m(-1,dp(112),0,0,0,8));
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"Your session continues if the display turns off",12,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,-2,0,0,0,22));
        if(!CadenceStore.sessionPaused(this)) startActiveTicker(clock);
        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");
        content.addView(pause,m(-1,dp(58),0,dp(16),0,9));
        pause.setOnClickListener(v->{
            if(CadenceStore.sessionPaused(this)) CadenceStore.resumeFocus(this);
            else CadenceStore.pauseFocus(this);
            if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}
            show("active_focus");
        });
        content.addView(navCard("Sound & background","Adjust your focus environment",()->show("focus_environment")),m(-1,-2,0,dp(12),0,8));
        Button end=button("End session");
        content.addView(end,m(-1,dp(54),0,dp(12),0,0));
        end.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("End focus session?").setMessage("Your recorded focus time will be saved.").setNegativeButton("Keep focusing",null).setPositiveButton("End session",(d,w)->{if(focusTicker!=null)focusTicker.cancel();CadenceStore.stopFocus(this);show("focus");}).show());
    }
    private void startActiveTicker(TextView clock) {
        if(focusTicker!=null)focusTicker.cancel();
        if("stopwatch".equals(CadenceStore.sessionMode(this))) {
            focusTicker=new android.os.CountDownTimer(31536000000L,1000) {
                @Override public void onTick(long ignored){if(!CadenceStore.sessionPaused(CadenceActivity.this))clock.setText(elapsedClock(System.currentTimeMillis()-CadenceStore.sessionStarted(CadenceActivity.this)));}
                @Override public void onFinish(){}
            }.start();
        } else {
            long left=CadenceStore.focusEnd(this)-System.currentTimeMillis();
            if(left<=0){CadenceStore.stopFocus(this);show("focus");return;}
            focusTicker=new android.os.CountDownTimer(left,1000) {
                @Override public void onTick(long ms){clock.setText(remainingClock(ms));}
                @Override public void onFinish(){CadenceStore.stopFocus(CadenceActivity.this);show("focus");}
            }.start();
        }
    }
    private void renderSessionPresets() {
        header("Session presets","Save durations for the subjects you study.");
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        org.json.JSONArray saved;
        try{saved=new org.json.JSONArray(prefs.getString("session_presets","[]"));}catch(Exception e){saved=new org.json.JSONArray();}
        final org.json.JSONArray list=saved;
        content.addView(section("SAVED SESSIONS  ·  "+list.length()),m(-1,-2,0,0,0,10));
        for(int i=0;i<list.length();i++){
            org.json.JSONObject item=list.optJSONObject(i);if(item==null)continue;
            String name=item.optString("name","Study"),mode=item.optString("mode","timer");int mins=item.optInt("minutes",60);
            LinearLayout row=card();row.addView(txt(name,16,WHITE,true));row.addView(txt((mode.equals("pomodoro")?"Pomodoro · ":"Timer · ")+(mins/60.0)+" h",12,MUTED,false),m(-1,-2,0,5,0,8));
            Button use=button("Start this session");row.addView(use,m(-1,dp(46),0,8,0,0));
            final int duration=mins;final String selectedMode=mode;
            use.setOnClickListener(v->{if(!hasAccessibilityAccess()){show("permissions");return;}if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}if(selectedMode.equals("pomodoro"))CadenceStore.startPomodoro(this,duration,5);else CadenceStore.startFocus(this,duration);show("active_focus");});
            TextView remove=txt("REMOVE PRESET  ×",10,GREEN,true);row.addView(remove,m(-1,-2,0,9,0,0));
            final String removeName=name;remove.setOnClickListener(v->{org.json.JSONArray next=new org.json.JSONArray();for(int j=0;j<list.length();j++){org.json.JSONObject o=list.optJSONObject(j);if(o!=null&&!removeName.equals(o.optString("name")))next.put(o);}prefs.edit().putString("session_presets",next.toString()).apply();show("session_presets");});
            content.addView(row,m(-1,-2,0,0,0,9));
        }
        content.addView(section("CREATE PRESET"),m(-1,-2,0,18,0,10));
        EditText name=edit("e.g. JEE Physics");content.addView(name,m(-1,dp(54),0,0,0,10));
        final int[] duration={120};
        TextView durationRow=optionRow("Session duration","2 h");durationRow.setOnClickListener(v->pickMinutes("Session duration",duration[0],n->{duration[0]=n;durationRow.setText("Session duration                         "+(n/60.0)+" h   ›");}));
        content.addView(durationRow,m(-1,dp(54),0,0,0,10));
        Button save=button("Save preset");content.addView(save,m(-1,dp(54),0,0,0,10));
        save.setOnClickListener(v->{String n=name.getText().toString().trim();if(n.isEmpty()){name.setError("Enter a preset name");return;}org.json.JSONArray next;try{next=new org.json.JSONArray(prefs.getString("session_presets","[]"));}catch(Exception e){next=new org.json.JSONArray();}for(int i=0;i<next.length();i++){org.json.JSONObject o=next.optJSONObject(i);if(o!=null&&n.equalsIgnoreCase(o.optString("name"))){name.setError("A preset with this name already exists");return;}}org.json.JSONObject item=new org.json.JSONObject();try{item.put("name",n);item.put("minutes",duration[0]);item.put("mode","timer");next.put(item);prefs.edit().putString("session_presets",next.toString()).apply();show("session_presets");}catch(Exception ignored){}}});
        content.addView(backButton("Back to Focus","focus"));
    }
    @Override public void onBackPressed() {
        if("active_focus".equals(page)) {
            new android.app.AlertDialog.Builder(this).setTitle("Leave Focus?").setMessage("Your session will continue in the background.").setNegativeButton("Stay here",null).setPositiveButton("Leave screen",(d,w)->show("focus")).show();
        } else if("focus_environment".equals(page)||"session_presets".equals(page)) show("focus");
        else show("focus");
    }
'''
s=s.replace(anchor,methods+anchor,1)
activity.write_text(s,encoding="utf-8")
print("Cadence Focus stage 1 patch applied: dedicated active session screen, persistent pause/resume state, session preset storage and exit confirmation.")
