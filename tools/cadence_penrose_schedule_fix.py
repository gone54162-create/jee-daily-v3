from pathlib import Path

p=Path('app/src/main/java/com/jeedaily/v3/CadenceActivity.java')
s=p.read_text()

# Focus home: replace the ordinary horizontal bar with a tappable triangular progress indicator.
start=s.index('    private void renderDailyFocusProgress(){')
end=s.index('    private void progressPageHeader(', start)
new='''    private void renderDailyFocusProgress(){
        CadenceStore.ensureDailyGoalSnapshot(this);
        long done=CadenceStore.currentFocusMs(this);long goal=CadenceStore.dailyGoalMinutes(this)*60000L;
        float fraction=goal<=0?0f:Math.max(0f,Math.min(1f,done/(float)goal));
        LinearLayout card=card();card.setOrientation(LinearLayout.VERTICAL);card.setGravity(Gravity.CENTER_HORIZONTAL);
        card.setPadding(dp(15),dp(14),dp(15),dp(14));card.setBackground(bg(0xff211e29,18));
        card.setOnClickListener(v->show("focus_progress_daily"));
        TextView heading=txt("DAILY FOCUS PROGRESS",10,0xffe0d2ed,true);heading.setGravity(Gravity.CENTER);
        card.addView(heading,m(-1,-2,0,0,0,4));
        View triangle=new View(this){
            final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            final android.graphics.Path path=new android.graphics.Path();
            @Override protected void onDraw(android.graphics.Canvas canvas){
                super.onDraw(canvas);
                float w=getWidth(),h=getHeight(),pad=dp(22);
                path.reset();path.moveTo(w/2f,pad);path.lineTo(w-pad,h-pad);path.lineTo(pad,h-pad);path.close();
                paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(19));
                paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);paint.setStrokeJoin(android.graphics.Paint.Join.BEVEL);
                paint.setColor(0xff393440);canvas.drawPath(path,paint);
                android.graphics.PathMeasure measure=new android.graphics.PathMeasure(path,false);
                android.graphics.Path lit=new android.graphics.Path();
                measure.getSegment(0,measure.getLength()*fraction,lit,true);
                paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);paint.setColor(0xffbd91e8);
                canvas.drawPath(lit,paint);
                // Inner edge gives the three beams a dimensional, Penrose-style outline.
                paint.setStrokeWidth(dp(2));paint.setColor(0xffe4d2f4);
                canvas.drawPath(path,paint);
            }
        };
        triangle.setClickable(false);card.addView(triangle,new LinearLayout.LayoutParams(dp(174),dp(145)));
        TextView amount=txt(formatDuration(done)+"  /  "+formatDuration(goal),16,WHITE,true);
        amount.setGravity(Gravity.CENTER);card.addView(amount,m(-1,-2,0,1,0,3));
        TextView hint=txt(Math.round(fraction*100)+"% complete  ·  Tap to open daily report",9,MUTED,false);
        hint.setGravity(Gravity.CENTER);card.addView(hint);
        content.addView(card,m(-1,-2,0,0,0,15));
    }

'''
s=s[:start]+new+s[end:]

# Report pages share a persistent Daily / Weekly / Monthly switcher.
old='''        content.addView(title,27,WHITE,true));'''
# Insert tabs after subtitle using the exact existing subtitle line.
anchor='''        content.addView(txt(title,27,WHITE,true));content.addView(txt(subtitle,11,MUTED,false),m(-1,-2,0,5,0,18));
'''
tabs='''        content.addView(txt(title,27,WHITE,true));content.addView(txt(subtitle,11,MUTED,false),m(-1,-2,0,5,0,12));
        LinearLayout tabs=new LinearLayout(this);tabs.setOrientation(LinearLayout.HORIZONTAL);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xff292530,14));
        String[] labels={"DAILY","WEEKLY","MONTHLY"},routes={"focus_progress_daily","focus_progress_weekly","focus_progress_monthly"};
        for(int i=0;i<3;i++){final String route=routes[i];boolean active=page.equals(route)||(page.equals("focus_progress")&&i==0);
            TextView tab=txt(labels[i],10,active?0xff21192b:0xffd4c8df,true);tab.setGravity(Gravity.CENTER);
            tab.setBackground(bg(active?0xffc7a6e8:0x00292130,11));
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(39),1);tabs.addView(tab,lp);
            tab.setOnClickListener(v->show(route));
        }
        content.addView(tabs,m(-1,-2,0,0,0,16));
'''
if anchor not in s: raise SystemExit('Progress header anchor missing')
s=s.replace(anchor,tabs,1)

# The legacy overview route now opens the Daily report, whose header contains all three period tabs.
a=s.index('    private void renderProgressOverview(){')
b=s.index('    private void renderDailyProgressPage(){',a)
s=s[:a]+'''    private void renderProgressOverview(){ renderDailyProgressPage(); }
'''+s[b:]

# Schedule duration values persist across rerenders and are actually saved with each schedule.
old='''            content.addView(navCard("Focus block","45 minutes · tap to change",()->pickMinutes("Focus block",45,n->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putInt("draft_focus_minutes",n).apply();draftScheduleName=name.getText().toString().trim();show("create_schedule");})),m(-1,-2,0,0,0,7));
            content.addView(navCard("Break length","10 minutes · tap to change",()->pickMinutes("Break length",10,n->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putInt("draft_break_minutes",n).apply();draftScheduleName=name.getText().toString().trim();show("create_schedule");})),m(-1,-2,0,0,0,7));
'''
new='''            android.content.SharedPreferences draftPrefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            int focusBlock=draftPrefs.getInt("draft_focus_minutes",45),breakBlock=draftPrefs.getInt("draft_break_minutes",10);
            content.addView(navCard("Focus block",durationLabel(focusBlock)+" · tap to change",()->pickMinutes("Focus block",focusBlock,n->{draftPrefs.edit().putInt("draft_focus_minutes",n).apply();draftScheduleName=name.getText().toString().trim();show("create_schedule");})),m(-1,-2,0,0,0,7));
            content.addView(navCard("Break length",durationLabel(breakBlock)+" · tap to change",()->pickMinutes("Break length",breakBlock,n->{draftPrefs.edit().putInt("draft_break_minutes",n).apply();draftScheduleName=name.getText().toString().trim();show("create_schedule");})),m(-1,-2,0,0,0,7));
'''
if old not in s: raise SystemExit('Schedule duration controls anchor missing')
s=s.replace(old,new,1)

# Persist the chosen focus and break durations in the schedule object.
anchor='''                item.put("setup_mode",draftSetupMode);item.put("execution_mode",draftExecutionMode);
                item.put("sessions",new org.json.JSONArray(draftSessions));
'''
replacement='''                item.put("setup_mode",draftSetupMode);item.put("execution_mode",draftExecutionMode);
                item.put("focus_minutes",getSharedPreferences("cadence_v4",MODE_PRIVATE).getInt("draft_focus_minutes",45));
                item.put("break_minutes",getSharedPreferences("cadence_v4",MODE_PRIVATE).getInt("draft_break_minutes",10));
                item.put("sessions",new org.json.JSONArray(draftSessions));
'''
if anchor not in s: raise SystemExit('Schedule save fields anchor missing')
s=s.replace(anchor,replacement,1)

# Editing a saved schedule restores its custom focus/break lengths.
anchor='''            draftSetupMode=item.optString("setup_mode","automatic");draftExecutionMode=item.optString("execution_mode","manual");
            draftDays.clear();'''
replacement='''            draftSetupMode=item.optString("setup_mode","automatic");draftExecutionMode=item.optString("execution_mode","manual");
            getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putInt("draft_focus_minutes",item.optInt("focus_minutes",45)).putInt("draft_break_minutes",item.optInt("break_minutes",10)).apply();
            draftDays.clear();'''
if anchor not in s: raise SystemExit('Schedule edit restore anchor missing')
s=s.replace(anchor,replacement,1)

# A new schedule starts with the defaults; edits preserve their own saved values.
anchor='''        draftSetupMode="automatic";draftExecutionMode="manual";draftDays.clear();draftSessions.clear();
'''
replacement='''        draftSetupMode="automatic";draftExecutionMode="manual";draftDays.clear();draftSessions.clear();
        getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putInt("draft_focus_minutes",45).putInt("draft_break_minutes",10).apply();
'''
if anchor not in s: raise SystemExit('Schedule reset anchor missing')
s=s.replace(anchor,replacement,1)

# Show chosen cycle lengths in schedule detail instead of hiding them.
anchor='''        } else content.addView(note("Automatic focus and break blocks · "+item.optString("start_label")+" to "+item.optString("end_label")),m(-1,-2,0,0,0,8));
'''
replacement='''        } else content.addView(note("Automatic cycle · Focus "+durationLabel(item.optInt("focus_minutes",45))+" / Break "+durationLabel(item.optInt("break_minutes",10))+" · "+item.optString("start_label")+" to "+item.optString("end_label")),m(-1,-2,0,0,0,8));
'''
if anchor not in s: raise SystemExit('Schedule detail cycle anchor missing')
s=s.replace(anchor,replacement,1)

# Verify the critical behavior is present in the final Java source.
checks=['Tap to open daily report','focus_progress_weekly','focus_progress_monthly','draftPrefs.getInt("draft_focus_minutes",45)','item.put("focus_minutes"','item.put("break_minutes"','durationLabel(item.optInt("focus_minutes",45))']
missing=[x for x in checks if x not in s]
if missing: raise SystemExit('Cadence fix verification failed: '+', '.join(missing))
p.write_text(s)
