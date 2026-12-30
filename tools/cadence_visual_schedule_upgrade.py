from pathlib import Path

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = activity.read_text(encoding="utf-8")

def replace_method(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise RuntimeError("Missing method: " + signature)
    brace = src.find("{", start)
    depth = 0
    end = None
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end is None:
        raise RuntimeError("Unclosed method: " + signature)
    return src[:start] + replacement + src[end:]

# Add state used by the schedule editor and detail screen.
field_anchor = '    private FocusProgressView focusProgress;'
if field_anchor not in s:
    raise RuntimeError("Activity field anchor missing")
s = s.replace(field_anchor, field_anchor + '''
    private String selectedScheduleId = "";
    private String draftScheduleId = "";
    private String draftTemplateName = "";
    private String draftScheduleName = "";
    private int draftStartMinutes = 8 * 60;
    private int draftEndMinutes = 10 * 60;
    private String draftSetupMode = "automatic";
    private String draftExecutionMode = "manual";
    private final java.util.ArrayList<String> draftDays = new java.util.ArrayList<>();
    private final java.util.ArrayList<String> draftSessions = new java.util.ArrayList<>();
''', 1)

# Keep an active session inside its dedicated environment; ordinary navigation is locked.
show_sig = '    private void show(String target) {'
if show_sig not in s:
    raise RuntimeError("show() missing")
s = s.replace(show_sig, show_sig + '''
        if (CadenceStore.sessionRunning(this)
                && !target.equals("active_focus")
                && !target.equals("focus_environment")) {
            target = "active_focus";
        }
''', 1)
nav_anchor = '        shell.addView(nav,new LinearLayout.LayoutParams(-1,dp(72)));'
if nav_anchor not in s:
    raise RuntimeError("navigation anchor missing")
s = s.replace(nav_anchor, '''        if(target.equals("active_focus") || (target.equals("focus_environment") && CadenceStore.sessionRunning(this))) nav.setVisibility(View.GONE);
        shell.addView(nav,new LinearLayout.LayoutParams(-1,dp(72)));''', 1)

# Register the new Schedule destinations.
route_anchor = '        else if(target.equals("session_presets")) renderSessionPresets();'
if route_anchor not in s:
    raise RuntimeError("route anchor missing")
s = s.replace(route_anchor, route_anchor + '''
        else if(target.equals("create_schedule")) renderCreateSchedule();
        else if(target.equals("schedule_detail")) renderScheduleDetail();
''', 1)

focus = r'''    private void renderFocus() {
        content.setPadding(dp(20),dp(16),dp(20),dp(16));
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout brand=new LinearLayout(this);brand.setOrientation(LinearLayout.VERTICAL);
        brand.addView(txt("CADENCE  ✦",11,GREEN,true));
        brand.addView(txt("YOUR DAILY RHYTHM",9,MUTED,true),m(-1,-2,0,3,0,0));
        top.addView(brand,new LinearLayout.LayoutParams(0,-2,1));
        TextView date=txt(new java.text.SimpleDateFormat("EEE, d MMM",java.util.Locale.getDefault()).format(new java.util.Date()).toUpperCase(java.util.Locale.ROOT),10,MUTED,true);
        top.addView(date);content.addView(top,m(-1,-2,0,0,0,14));
        content.addView(txt("Find your focus.",29,WHITE,true));
        content.addView(txt("A little progress, repeated daily.  ✧",13,MUTED,false),m(-1,-2,0,4,0,12));

        long done=CadenceStore.currentFocusMs(this);
        long goal=6L*60L*60L*1000L;
        float progress=Math.min(1f,done/(float)goal);
        LinearLayout hero=card();
        hero.setPadding(dp(17),dp(18),dp(17),dp(17));
        hero.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
            new int[]{0xff49335d,0xff30243f,0xff211a2b}));
        LinearLayout heroTop=new LinearLayout(this);heroTop.setGravity(Gravity.CENTER_VERTICAL);
        heroTop.addView(txt("✦  DAILY MOMENTUM",10,0xffe2c9fa,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView goalChip=txt("GOAL  ·  6H",10,0xffe9d9f7,true);goalChip.setPadding(dp(10),dp(6),dp(10),dp(6));goalChip.setBackground(bg(0x334d3a60,18));heroTop.addView(goalChip);
        hero.addView(heroTop);
        android.widget.FrameLayout visual=new android.widget.FrameLayout(this);
        visual.setLayoutParams(new LinearLayout.LayoutParams(-1,dp(204)));
        FocusProgressView ringView=new FocusProgressView(this);ringView.setProgress(progress);
        android.widget.FrameLayout.LayoutParams rp=new android.widget.FrameLayout.LayoutParams(dp(174),dp(174),Gravity.CENTER);
        visual.addView(ringView,rp);
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.addView(txt("FOCUS TIME",9,0xffd6c4e6,true));
        TextView big=txt(formatDuration(done),27,WHITE,true);big.setGravity(Gravity.CENTER);centre.addView(big,m(-1,-2,0,5,0,3));
        centre.addView(txt("TODAY",9,0xffd6c4e6,true));
        visual.addView(centre,new android.widget.FrameLayout.LayoutParams(-1,-1));
        hero.addView(visual);
        LinearLayout progressLabels=new LinearLayout(this);progressLabels.setGravity(Gravity.CENTER_VERTICAL);
        progressLabels.addView(txt("DAILY PROGRESS",9,0xffdfcdea,true),new LinearLayout.LayoutParams(0,-2,1));
        progressLabels.addView(txt(Math.round(progress*100)+"%",11,WHITE,true));hero.addView(progressLabels);
        android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        bar.setMax(1000);bar.setProgress((int)(progress*1000));
        if(Build.VERSION.SDK_INT>=21){bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffd2a9ff));bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff594666));}
        hero.addView(bar,m(-1,dp(7),0,8,0,7));
        long remaining=Math.max(0L,goal-done);
        hero.addView(txt(remaining==0?"Daily goal reached. Keep your rhythm.":formatDuration(remaining)+" left to reach your daily goal",11,0xffdfcdea,false));
        Button start=button(CadenceStore.sessionRunning(this)?"Return to active Focus":"▶  Start Focus");
        start.setTextSize(15);hero.addView(start,m(-1,dp(54),0,16,0,0));
        start.setOnClickListener(v->{if(CadenceStore.sessionRunning(this))show("active_focus");else showSessionSheet();});
        content.addView(hero,m(-1,-2,0,0,0,13));

        LinearLayout stats=new LinearLayout(this);stats.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout sessions=card();sessions.setBackground(bg(0xff292033,18));
        sessions.addView(txt("◷  SESSION",9,0xffc7addf,true));
        sessions.addView(txt(CadenceStore.sessionRunning(this)?"IN PROGRESS":"READY WHEN YOU ARE",13,WHITE,true),m(-1,-2,0,7,0,0));
        LinearLayout streak=card();streak.setBackground(bg(0xff30243b,18));
        streak.addView(txt("✧  YOUR RHYTHM",9,0xffd8b9f2,true));
        streak.addView(txt("Build consistency",13,WHITE,true),m(-1,-2,0,7,0,0));
        stats.addView(sessions,new LinearLayout.LayoutParams(0,-2,1));stats.addView(new View(this),new LinearLayout.LayoutParams(dp(8),1));stats.addView(streak,new LinearLayout.LayoutParams(0,-2,1));
        content.addView(stats,m(-1,-2,0,0,0,13));

        LinearLayout environment=card();environment.setBackground(bg(0xff251e30,18));
        environment.addView(txt("YOUR FOCUS ENVIRONMENT  ✦",10,0xffd7b7f4,true));
        LinearLayout envRow=new LinearLayout(this);envRow.setOrientation(LinearLayout.HORIZONTAL);
        TextView backgrounds=txt("▧  Backgrounds   ↗",12,WHITE,true);backgrounds.setGravity(Gravity.CENTER);backgrounds.setBackground(bg(0xff3b2c4c,13));
        TextView sounds=txt("♫  Sounds   ↗",12,WHITE,true);sounds.setGravity(Gravity.CENTER);sounds.setBackground(bg(0xff3b2c4c,13));
        envRow.addView(backgrounds,new LinearLayout.LayoutParams(0,dp(48),1));LinearLayout.LayoutParams ep=m(dp(8),dp(48),0,0,0,0);envRow.addView(sounds,new LinearLayout.LayoutParams(0,dp(48),1));envRow.getChildAt(1).setOnClickListener(v->show("focus_environment"));backgrounds.setOnClickListener(v->show("focus_environment"));environment.addView(envRow,m(-1,-2,0,10,0,0));
        content.addView(environment,m(-1,-2,0,0,0,12));

        LinearLayout screen=card();screen.setBackground(bg(0xff211c29,18));
        screen.setOrientation(LinearLayout.HORIZONTAL);screen.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout screenText=new LinearLayout(this);screenText.setOrientation(LinearLayout.VERTICAL);
        screenText.addView(txt("◉  SCREEN TIME",10,0xffcbb6df,true));
        screenText.addView(txt(hasUsageAccess()?formatDuration(usageMinutes()*60000L):"Usage access needed",18,WHITE,true),m(-1,-2,0,5,0,2));
        screenText.addView(txt("Today's device usage · App breakdown",10,MUTED,false));
        screen.addView(screenText,new LinearLayout.LayoutParams(0,-2,1));
        screen.addView(txt("↗",22,0xffd7b7f4,true));screen.setOnClickListener(v->show("screen_time"));
        content.addView(screen,m(-1,-2,0,0,0,10));
        content.addView(txt("Small steps. Strong rhythm.  ✦",10,0xffa995b8,true),m(-1,-2,0,8,0,0));
    }'''
s = replace_method(s, '    private void renderFocus() {', focus)

schedule = r'''    private void renderSchedule() {
        content.setPadding(dp(20),dp(18),dp(20),dp(18));
        content.addView(txt("CADENCE  /  YOUR ROUTINE",10,GREEN,true),m(-1,-2,0,0,0,8));
        content.addView(txt("Schedules.",29,WHITE,true));
        content.addView(txt("Choose a rhythm, then make it yours.  ✦",13,MUTED,false),m(-1,-2,0,4,0,18));
        content.addView(section("RECOMMENDED FOR YOU"),m(-1,-2,0,0,0,5));
        content.addView(txt("Ready-made routines · customise any detail",11,MUTED,false),m(-1,-2,0,0,0,10));
        String[][] templates={{"Morning","08:00 AM","10:00 AM","Mon,Tue,Wed,Thu,Fri","sunrise"},{"Afternoon","12:00 PM","02:00 PM","Mon,Tue,Wed,Thu,Fri","sun"},{"Evening","04:00 PM","06:00 PM","Mon,Tue,Wed,Thu,Fri","sunset"},{"Night","07:00 PM","09:00 PM","Mon,Tue,Wed,Thu,Fri","moon"}};
        for(int row=0;row<2;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                String[] t=templates[row*2+col];
                LinearLayout tile=card();tile.setPadding(dp(13),dp(14),dp(13),dp(13));
                int shade=(row*2+col)%2==0?0xff382b48:0xff30263f;tile.setBackground(bg(shade,18));
                tile.addView(txt(("sunrise".equals(t[4])?"☼  ":"sun".equals(t[4])?"☀  ":"sunset".equals(t[4])?"◒  ":"☾  ")+t[0].toUpperCase(java.util.Locale.ROOT),10,0xffe0c5f5,true));
                tile.addView(txt(t[1].substring(0,5)+" – "+t[2].substring(0,5),18,WHITE,true),m(-1,-2,0,9,0,4));
                tile.addView(txt("MON – FRI",9,0xffc7b6d6,true),m(-1,-2,0,1,0,9));
                tile.addView(txt("CUSTOMISE  ↗",9,0xffe0c0ff,true));
                final String n=t[0],start=t[1],end=t[2],days=t[3];
                tile.setOnClickListener(v->openScheduleTemplate(n,start,end,days));
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
            }
            content.addView(line,m(-1,-2,0,0,0,9));
        }
        LinearLayout create=card();create.setOrientation(LinearLayout.HORIZONTAL);create.setGravity(Gravity.CENTER_VERTICAL);
        create.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{0xff453254,0xff2b2238}));
        LinearLayout createText=new LinearLayout(this);createText.setOrientation(LinearLayout.VERTICAL);
        createText.addView(txt("＋  CREATE YOUR OWN SCHEDULE",11,0xffead8fa,true));
        createText.addView(txt("Build a routine from scratch.",11,0xffcbbbd8,false),m(-1,-2,0,5,0,0));
        create.addView(createText,new LinearLayout.LayoutParams(0,-2,1));create.addView(txt("↗",23,WHITE,true));
        create.setOnClickListener(v->{resetScheduleDraft();show("create_schedule");});
        content.addView(create,m(-1,-2,0,13,0,18));

        org.json.JSONArray routines=savedSchedules();
        content.addView(section("YOUR SAVED SCHEDULES  ·  "+routines.length()),m(-1,-2,0,0,0,9));
        if(routines.length()==0)content.addView(note("Your custom routines will appear here. Start with a recommendation or create one from scratch."),m(-1,-2,0,0,0,10));
        for(int i=0;i<routines.length();i++){
            org.json.JSONObject item=routines.optJSONObject(i);if(item==null)continue;
            final String id=item.optString("id");
            LinearLayout tile=card();tile.setBackground(bg(0xff292133,16));
            tile.addView(txt("✦  "+item.optString("name","My schedule"),15,WHITE,true));
            tile.addView(txt(item.optString("start_label","")+" – "+item.optString("end_label",""),12,0xffd4bee7,false),m(-1,-2,0,5,0,3));
            tile.addView(txt(item.optString("days_label","")+"  ·  "+item.optString("setup_mode","automatic").toUpperCase(java.util.Locale.ROOT),9,MUTED,true));
            tile.setOnClickListener(v->{selectedScheduleId=id;show("schedule_detail");});
            content.addView(tile,m(-1,-2,0,0,0,8));
        }
        content.addView(section("TOOLS"),m(-1,-2,0,12,0,8));
        content.addView(navCard("Study sessions","Configure reusable focus sessions",()->show("session_presets")),m(-1,-2,0,0,0,7));
    }'''
s = replace_method(s, '    private void renderSchedule() {', schedule)

# Insert complete schedule editor/detail helpers before renderBlocks().
helper = r'''    private void resetScheduleDraft() {
        draftScheduleId="";draftTemplateName="";draftScheduleName="";draftStartMinutes=8*60;draftEndMinutes=10*60;
        draftSetupMode="automatic";draftExecutionMode="manual";draftDays.clear();draftSessions.clear();
        for(String d:new String[]{"Mon","Tue","Wed","Thu","Fri"})draftDays.add(d);
    }
    private void openScheduleTemplate(String name,String start,String end,String days) {
        resetScheduleDraft();draftTemplateName=name;draftScheduleName=name;
        draftStartMinutes=parseClock(start);draftEndMinutes=parseClock(end);
        for(String d:days.split(","))draftDays.add(d);
        show("create_schedule");
    }
    private int parseClock(String value) {
        try {String[] p=value.trim().split(" ");String[] hm=p[0].split(":");int h=Integer.parseInt(hm[0])%12;if(p.length>1&&p[1].equalsIgnoreCase("PM"))h+=12;return h*60+Integer.parseInt(hm[1]);}
        catch(Exception e){return 8*60;}
    }
    private String displayClock(int minutes) {
        int h=(minutes/60)%24,mn=minutes%60;
        return String.format(java.util.Locale.ROOT,"%02d:%02d %s",h%12==0?12:h%12,mn,h<12?"AM":"PM");
    }
    private org.json.JSONArray savedSchedules() {
        try{return new org.json.JSONArray(getSharedPreferences("cadence_v4",MODE_PRIVATE).getString("cadence_schedules_v2","[]"));}
        catch(Exception e){return new org.json.JSONArray();}
    }
    private void saveSchedules(org.json.JSONArray a) {
        getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("cadence_schedules_v2",a.toString()).apply();
    }
    private org.json.JSONObject findSchedule(String id) {
        org.json.JSONArray a=savedSchedules();
        for(int i=0;i<a.length();i++){org.json.JSONObject o=a.optJSONObject(i);if(o!=null&&id.equals(o.optString("id")))return o;}
        return null;
    }
    private void renderCreateSchedule() {
        content.setPadding(dp(20),dp(18),dp(20),dp(18));
        content.addView(txt("SCHEDULE  /  NEW ROUTINE",10,GREEN,true),m(-1,-2,0,0,0,8));
        content.addView(txt(draftScheduleId.isEmpty()?"Build your routine.":"Edit your routine.",27,WHITE,true));
        content.addView(txt("Every detail can be changed later.",12,MUTED,false),m(-1,-2,0,4,0,16));
        EditText name=edit("Name your schedule");
        if(!draftScheduleName.isEmpty())name.setText(draftScheduleName);
        content.addView(section("01  ·  SCHEDULE NAME"),m(-1,-2,0,0,0,7));
        content.addView(name,m(-1,dp(54),0,0,0,15));
        content.addView(section("02  ·  REPEAT ON"),m(-1,-2,0,0,0,8));
        String[] days={"Mon","Tue","Wed","Thu","Fri","Sat","Sun"},letters={"M","T","W","T","F","S","S"};
        LinearLayout chips=new LinearLayout(this);chips.setGravity(Gravity.CENTER);chips.setBackground(bg(0xff292333,15));chips.setPadding(dp(5),dp(5),dp(5),dp(5));
        for(int i=0;i<7;i++){final String day=days[i];TextView chip=txt(letters[i],12,draftDays.contains(day)?0xff21192b:WHITE,true);chip.setGravity(Gravity.CENTER);chip.setBackground(bg(draftDays.contains(day)?0xffc6a0ed:0xff3b3048,24));chips.addView(chip,new LinearLayout.LayoutParams(0,dp(40),1));chip.setOnClickListener(v->{if(draftDays.contains(day))draftDays.remove(day);else draftDays.add(day);chip.setTextColor(draftDays.contains(day)?0xff21192b:WHITE);chip.setBackground(bg(draftDays.contains(day)?0xffc6a0ed:0xff3b3048,24));});}
        content.addView(chips,m(-1,-2,0,0,0,15));
        content.addView(section("03  ·  TIME WINDOW"),m(-1,-2,0,0,0,8));
        TextView from=optionRow("START",displayClock(draftStartMinutes)),to=optionRow("END",displayClock(draftEndMinutes));
        from.setOnClickListener(v->new TimePickerDialog(this,(view,h,mn)->{draftStartMinutes=h*60+mn;from.setText("START                         "+displayClock(draftStartMinutes)+"   ›");},draftStartMinutes/60,draftStartMinutes%60,false).show());
        to.setOnClickListener(v->new TimePickerDialog(this,(view,h,mn)->{draftEndMinutes=h*60+mn;to.setText("END                         "+displayClock(draftEndMinutes)+"   ›");},draftEndMinutes/60,draftEndMinutes%60,false).show());
        content.addView(from,m(-1,dp(54),0,0,0,7));content.addView(to,m(-1,dp(54),0,0,0,15));
        content.addView(section("04  ·  SESSION SETUP"),m(-1,-2,0,0,0,7));
        LinearLayout modes=new LinearLayout(this);modes.setOrientation(LinearLayout.HORIZONTAL);
        TextView automatic=txt("✦  Automatic",13,draftSetupMode.equals("automatic")?0xff21192b:WHITE,true);
        TextView manual=txt("☷  Manual",13,draftSetupMode.equals("manual")?0xff21192b:WHITE,true);
        automatic.setGravity(Gravity.CENTER);manual.setGravity(Gravity.CENTER);
        automatic.setBackground(bg(draftSetupMode.equals("automatic")?0xffc6a0ed:0xff3a3046,14));
        manual.setBackground(bg(draftSetupMode.equals("manual")?0xffc6a0ed:0xff3a3046,14));
        modes.addView(automatic,new LinearLayout.LayoutParams(0,dp(48),1));modes.addView(manual,new LinearLayout.LayoutParams(0,dp(48),1));
        automatic.setOnClickListener(v->{draftScheduleName=name.getText().toString().trim();draftSetupMode="automatic";show("create_schedule");});
        manual.setOnClickListener(v->{draftScheduleName=name.getText().toString().trim();draftSetupMode="manual";show("create_schedule");});
        content.addView(modes,m(-1,-2,0,0,0,9));
        if(draftSetupMode.equals("automatic")){
            content.addView(note("Cadence will use your time window to arrange repeating focus and break blocks. Choose the block lengths below."),m(-1,-2,0,0,0,8));
            content.addView(navCard("Focus block","45 minutes · tap to change",()->pickMinutes("Focus block",45,n->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putInt("draft_focus_minutes",n).apply();draftScheduleName=name.getText().toString().trim();show("create_schedule");})),m(-1,-2,0,0,0,7));
            content.addView(navCard("Break length","10 minutes · tap to change",()->pickMinutes("Break length",10,n->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putInt("draft_break_minutes",n).apply();draftScheduleName=name.getText().toString().trim();show("create_schedule");})),m(-1,-2,0,0,0,7));
        } else {
            content.addView(txt("Add the sessions you want, in the order you want them.",11,MUTED,false),m(-1,-2,0,0,0,8));
            for(int i=0;i<draftSessions.size();i++)content.addView(note("◷  "+draftSessions.get(i)),m(-1,-2,0,0,0,6));
            content.addView(navCard("＋  Add a study session","Name and duration",()->{
                EditText input=new EditText(this);input.setSingleLine(true);input.setHint("e.g. Physics practice");
                new android.app.AlertDialog.Builder(this).setTitle("Add study session").setView(input).setPositiveButton("Add",(d,w)->{String v=input.getText().toString().trim();if(!v.isEmpty())draftSessions.add(v+" · 60m");draftScheduleName=name.getText().toString().trim();show("create_schedule");}).setNegativeButton("Cancel",null).show();
            }),m(-1,-2,0,0,0,8));
        }
        content.addView(section("05  ·  WHEN SHOULD SESSIONS START?"),m(-1,-2,0,10,0,7));
        TextView auto=optionRow("Automatic","Start when the schedule is due");
        TextView manualExec=optionRow("Manual","I'll start each session myself");
        auto.setOnClickListener(v->{draftExecutionMode="automatic";auto.setText("Automatic                         SELECTED");manual.setText("Manual                         ›");});
        manualExec.setOnClickListener(v->{draftExecutionMode="manual";manualExec.setText("Manual                         SELECTED");auto.setText("Automatic                         ›");});
        auto.setText("Automatic                         "+(draftExecutionMode.equals("automatic")?"SELECTED":"›"));
        manualExec.setText("Manual                         "+(draftExecutionMode.equals("manual")?"SELECTED":"›"));
        content.addView(auto,m(-1,dp(52),0,0,0,6));content.addView(manualExec,m(-1,dp(52),0,0,0,12));
        Button save=button(draftScheduleId.isEmpty()?"Save schedule":"Save changes");
        content.addView(save,m(-1,dp(56),0,0,0,8));
        save.setOnClickListener(v->{
            String n=name.getText().toString().trim();draftScheduleName=n;
            if(n.isEmpty()){name.setError("Give your schedule a name");return;}
            if(draftDays.isEmpty()){android.widget.Toast.makeText(this,"Choose at least one day",android.widget.Toast.LENGTH_SHORT).show();return;}
            if(draftEndMinutes<=draftStartMinutes){android.widget.Toast.makeText(this,"End time must be later than start time",android.widget.Toast.LENGTH_SHORT).show();return;}
            org.json.JSONArray all=savedSchedules();org.json.JSONObject item=null;
            if(!draftScheduleId.isEmpty())for(int i=0;i<all.length();i++){org.json.JSONObject o=all.optJSONObject(i);if(o!=null&&draftScheduleId.equals(o.optString("id"))){item=o;break;}}
            if(item==null)item=new org.json.JSONObject();
            try{
                item.put("id",draftScheduleId.isEmpty()?java.util.UUID.randomUUID().toString():draftScheduleId);
                item.put("name",n);item.put("start_minutes",draftStartMinutes);item.put("end_minutes",draftEndMinutes);
                item.put("start_label",displayClock(draftStartMinutes));item.put("end_label",displayClock(draftEndMinutes));
                item.put("days",new org.json.JSONArray(draftDays));item.put("days_label",android.text.TextUtils.join(" · ",draftDays));
                item.put("setup_mode",draftSetupMode);item.put("execution_mode",draftExecutionMode);
                item.put("sessions",new org.json.JSONArray(draftSessions));
                item.put("active",true);
                if(draftScheduleId.isEmpty())all.put(item);
                saveSchedules(all);selectedScheduleId=item.optString("id");resetScheduleDraft();
                new android.app.AlertDialog.Builder(this).setTitle("Schedule saved")
                    .setMessage("Your routine is saved in Cadence.")
                    .setNegativeButton("Back to schedules",(dialog,which)->show("schedule"))
                    .setPositiveButton("View schedule",(dialog,which)->show("schedule_detail")).show();
            }catch(Exception ignored){android.widget.Toast.makeText(this,"Could not save this schedule",android.widget.Toast.LENGTH_SHORT).show();}
        });
        content.addView(backButton("Cancel","schedule"),m(-1,dp(48),0,0,0,0));
    }
    private void renderScheduleDetail() {
        org.json.JSONObject item=findSchedule(selectedScheduleId);
        if(item==null){show("schedule");return;}
        content.setPadding(dp(20),dp(18),dp(20),dp(18));
        content.addView(txt("SCHEDULE  /  DETAILS",10,GREEN,true),m(-1,-2,0,0,0,8));
        content.addView(txt(item.optString("name","My schedule"),28,WHITE,true));
        content.addView(txt(item.optString("start_label","")+" – "+item.optString("end_label",""),17,0xffd9b8f2,true),m(-1,-2,0,7,0,4));
        content.addView(txt(item.optString("days_label",""),11,MUTED,true),m(-1,-2,0,0,0,16));
        LinearLayout summary=card();summary.setBackground(bg(0xff342842,18));
        summary.addView(txt("✦  SESSION CONFIGURATION",10,0xffe0c6f4,true));
        summary.addView(txt(item.optString("setup_mode","automatic").toUpperCase(java.util.Locale.ROOT)+" SETUP",16,WHITE,true),m(-1,-2,0,8,0,3));
        summary.addView(txt("Execution: "+item.optString("execution_mode","manual").toUpperCase(java.util.Locale.ROOT),11,0xffd4c3df,false));
        content.addView(summary,m(-1,-2,0,0,0,14));
        content.addView(section("DAILY TIMELINE"),m(-1,-2,0,0,0,8));
        if(item.optString("setup_mode","automatic").equals("manual")){
            org.json.JSONArray sessions=item.optJSONArray("sessions");
            if(sessions==null||sessions.length()==0)content.addView(note("No manual sessions added yet."),m(-1,-2,0,0,0,8));
            else for(int i=0;i<sessions.length();i++)content.addView(note("◷  "+sessions.optString(i)),m(-1,-2,0,0,0,7));
        } else content.addView(note("Automatic focus and break blocks · "+item.optString("start_label")+" to "+item.optString("end_label")),m(-1,-2,0,0,0,8));
        content.addView(note("Automatic execution is saved as your preference. Starting sessions at exact times while Cadence is closed still requires a background schedule service and device testing."),m(-1,-2,0,8,0,14));
        content.addView(navCard("Edit schedule","Change days, time window or sessions",()->{
            draftScheduleId=item.optString("id");draftTemplateName=item.optString("name");draftScheduleName=item.optString("name");
            draftStartMinutes=item.optInt("start_minutes",480);draftEndMinutes=item.optInt("end_minutes",600);
            draftSetupMode=item.optString("setup_mode","automatic");draftExecutionMode=item.optString("execution_mode","manual");
            draftDays.clear();org.json.JSONArray da=item.optJSONArray("days");if(da!=null)for(int i=0;i<da.length();i++)draftDays.add(da.optString(i));
            draftSessions.clear();org.json.JSONArray sa=item.optJSONArray("sessions");if(sa!=null)for(int i=0;i<sa.length();i++)draftSessions.add(sa.optString(i));
            show("create_schedule");
        }),m(-1,-2,0,0,0,7));
        content.addView(navCard("Duplicate schedule","Create an independent copy",()->{
            org.json.JSONArray all=savedSchedules();
            try{org.json.JSONObject copy=new org.json.JSONObject(item.toString());copy.put("id",java.util.UUID.randomUUID().toString());copy.put("name",item.optString("name")+" copy");all.put(copy);saveSchedules(all);android.widget.Toast.makeText(this,"Schedule duplicated",android.widget.Toast.LENGTH_SHORT).show();show("schedule");}catch(Exception ignored){}
        }),m(-1,-2,0,0,0,7));
        content.addView(navCard(item.optBoolean("active",true)?"Deactivate schedule":"Activate schedule","Pause or restore this routine",()->{
            try{item.put("active",!item.optBoolean("active",true));org.json.JSONArray all=savedSchedules();for(int i=0;i<all.length();i++){org.json.JSONObject o=all.optJSONObject(i);if(o!=null&&selectedScheduleId.equals(o.optString("id")))all.put(i,item);}saveSchedules(all);show("schedule_detail");}catch(Exception ignored){}
        }),m(-1,-2,0,0,0,7));
        Button delete=button("Delete schedule");delete.setBackground(bg(0xff4a2d3d,25));delete.setTextColor(0xffffd9e4);
        content.addView(delete,m(-1,dp(50),0,12,0,0));
        delete.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Delete schedule?").setMessage("This schedule will be removed from Cadence.").setNegativeButton("Keep it",null).setPositiveButton("Delete",(d,w)->{org.json.JSONArray all=savedSchedules(),next=new org.json.JSONArray();for(int i=0;i<all.length();i++){org.json.JSONObject o=all.optJSONObject(i);if(o!=null&&!selectedScheduleId.equals(o.optString("id")))next.put(o);}saveSchedules(next);show("schedule");}).show());
    }
'''
anchor = '    private void renderBlocks() {'
if anchor not in s:
    raise RuntimeError("renderBlocks insertion point missing")
s = s.replace(anchor, helper + '\n' + anchor, 1)

# Route active-session starts directly to the dedicated screen.
s = s.replace('            show("focus");\n        });\n        refresh[0].run();',
              '            show("active_focus");\n        });\n        refresh[0].run();', 1)
# Keep presets accessible from Schedule, not Focus.
s = s.replace('else if(target.equals("session_presets")) renderSessionPresets();',
              'else if(target.equals("session_presets")) renderSessionPresets();', 1)

# Replace back handling so schedule subpages return to Schedule and active focus stays locked.
back = r'''    @Override public void onBackPressed() {
        if("active_focus".equals(page)) {
            new android.app.AlertDialog.Builder(this).setTitle("Leave Focus?")
                .setMessage("Your session will continue. Return to the Focus dashboard?")
                .setNegativeButton("Stay in Focus",null)
                .setPositiveButton("Leave screen",(d,w)->show("focus")).show();
        } else if("focus_environment".equals(page) && CadenceStore.sessionRunning(this)) {
            show("active_focus");
        } else if("create_schedule".equals(page) || "schedule_detail".equals(page)) {
            show("schedule");
        } else if("session_presets".equals(page)) {
            show("schedule");
        } else show("focus");
    }'''
s = replace_method(s, '    @Override public void onBackPressed() {', back)

# Remove decimal-hour strings in existing screens touched by the new visual system.
s = s.replace('String.format(java.util.Locale.ROOT,"%.1f h",usageMinutes()/60.0)', 'formatDuration(usageMinutes()*60000L)')
s = s.replace('String.format(java.util.Locale.ROOT,"%.2f h",total/3600000.0)', 'formatDuration(total)')
s = s.replace('String.format(java.util.Locale.ROOT,"%.2f h",e.getValue().getTotalTimeInForeground()/3600000.0)', 'formatDuration(e.getValue().getTotalTimeInForeground())')
s = s.replace('String.format(java.util.Locale.ROOT,"%.2f h",usageMinutes()/60.0)', 'formatDuration(usageMinutes()*60000L)')
s = s.replace('String.format(java.util.Locale.ROOT,"%.1f h",usageMinutes()/60.0)', 'formatDuration(usageMinutes()*60000L)')

# Use compact hours/minutes everywhere; never show decimal-hour durations.
s = replace_method(s, '    private String formatDuration(long ms) {', r'''    private String formatDuration(long ms) {
        long totalMinutes=Math.max(0L,ms)/60000L;
        long hours=totalMinutes/60L, minutes=totalMinutes%60L;
        if(hours>0L) return hours+"h"+(minutes>0L?" "+minutes+"m":"");
        return minutes+"m";
    }''')

activity.write_text(s,encoding="utf-8")
print("Cadence visual + schedule redesign applied.")
