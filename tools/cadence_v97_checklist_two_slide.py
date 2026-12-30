from pathlib import Path
import re, sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
activity=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'
data=root/'app/src/main/java/com/jeedaily/v3/DailyData.java'
s=activity.read_text(encoding='utf-8')
d=data.read_text(encoding='utf-8')
if 'import java.util.Calendar;' not in d:
    d=d.replace('import java.util.Date;','import java.util.Date;\\nimport java.util.Calendar;')

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError('Missing method: '+signature)
    brace=src.find('{',a); depth=0; quoted=False; escaped=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quoted:
            if escaped: escaped=False
            elif ch=='\\': escaped=True
            elif ch=='"': quoted=False
        elif ch=='"': quoted=True
        elif ch=='{': depth+=1
        elif ch=='}':
            depth-=1
            if depth==0:return a,i+1
    raise RuntimeError('Unclosed method: '+signature)

def replace_method(src, signature, replacement):
    a,b=span(src,signature); return src[:a]+replacement+src[b:]

if 'static org.json.JSONArray checklistTasks(Context c)' not in d:
    insert=r'''
    static org.json.JSONArray checklistTasks(Context c) {
        ensureToday(c); SharedPreferences p=prefs(c); String key="tasks_"+todayKey();
        try {
            if(p.contains(key)) return new org.json.JSONArray(p.getString(key,"[]"));
            org.json.JSONArray seed=new org.json.JSONArray();
            String[] legacy={"Complete today's lectures","Question practice (including DPPs)","Revision + mistake review"};
            for(int i=0;i<legacy.length;i++) { org.json.JSONObject item=new org.json.JSONObject();
                item.put("id",java.util.UUID.randomUUID().toString()); item.put("title",legacy[i]); item.put("done",p.getBoolean("check_"+i,false)); seed.put(item); }
            p.edit().putString(key,seed.toString()).apply(); return seed;
        } catch(Exception e) { return new org.json.JSONArray(); }
    }
    static void saveChecklistTasks(Context c, org.json.JSONArray tasks) {
        ensureToday(c); String date=todayKey(); SharedPreferences p=prefs(c);
        boolean complete=tasks!=null&&tasks.length()>0;
        if(tasks!=null) for(int i=0;i<tasks.length();i++) { org.json.JSONObject item=tasks.optJSONObject(i); if(item==null||!item.optBoolean("done",false)){complete=false;break;} }
        p.edit().putString("tasks_"+date,tasks==null?"[]":tasks.toString()).putBoolean("checklist_complete_"+date,complete).apply();
        if(complete) { int streak=checklistCurrentStreak(c); int best=Math.max(p.getInt("checklist_longest_streak",0),streak); p.edit().putInt("checklist_longest_streak",best).apply(); }
    }
    static int checklistCompleted(Context c) { org.json.JSONArray a=checklistTasks(c); int n=0; for(int i=0;i<a.length();i++){org.json.JSONObject o=a.optJSONObject(i);if(o!=null&&o.optBoolean("done",false))n++;} return n; }
    static boolean checklistDayComplete(Context c,String date) { return prefs(c).getBoolean("checklist_complete_"+date,false); }
    static int checklistCurrentStreak(Context c) {
        java.util.Calendar day=java.util.Calendar.getInstance(); if(!checklistDayComplete(c,todayKey())) day.add(java.util.Calendar.DAY_OF_YEAR,-1);
        int count=0; for(int i=0;i<366;i++){String key=new java.text.SimpleDateFormat("yyyy-MM-dd",Locale.US).format(day.getTime());if(!checklistDayComplete(c,key))break;count++;day.add(java.util.Calendar.DAY_OF_YEAR,-1);} return count;
    }
    static int checklistLongestStreak(Context c) { return Math.max(prefs(c).getInt("checklist_longest_streak",0),checklistCurrentStreak(c)); }
    static int checklistWeeklyPercent(Context c,int offset) {
        java.util.Calendar today=java.util.Calendar.getInstance(); today.set(Calendar.HOUR_OF_DAY,0);today.set(Calendar.MINUTE,0);today.set(Calendar.SECOND,0);today.set(Calendar.MILLISECOND,0);
        today.add(Calendar.DAY_OF_YEAR,-((today.get(Calendar.DAY_OF_WEEK)+5)%7)); today.add(Calendar.WEEK_OF_YEAR,offset);
        int done=0,elapsed=0; java.util.Calendar now=java.util.Calendar.getInstance();now.set(Calendar.HOUR_OF_DAY,0);now.set(Calendar.MINUTE,0);now.set(Calendar.SECOND,0);now.set(Calendar.MILLISECOND,0);
        for(int i=0;i<7;i++){if(!today.after(now)){elapsed++;String key=new java.text.SimpleDateFormat("yyyy-MM-dd",Locale.US).format(today.getTime());if(checklistDayComplete(c,key))done++;}today.add(Calendar.DAY_OF_YEAR,1);}return elapsed==0?0:(int)Math.round(done*100.0/elapsed);
    }
'''
    d=d.rsplit('}',1)[0]+insert+'}\n'

render=r'''    private void renderJeeDaily() {
        content.setPadding(dp(18),dp(16),dp(18),dp(26));
        DailyData.ensureToday(this);
        header("Checklist","Your daily priorities and JEE progress, kept separate.");
        final android.widget.ViewFlipper slides=new android.widget.ViewFlipper(this);
        slides.setFlipInterval(0);
        slides.setInAnimation(this,android.R.anim.fade_in); slides.setOutAnimation(this,android.R.anim.fade_out);
        LinearLayout tabs=new LinearLayout(this); tabs.setOrientation(LinearLayout.HORIZONTAL); tabs.setPadding(dp(4),dp(4),dp(4),dp(4)); tabs.setBackground(bg(0xff17131f,16));
        TextView dailyTab=txt("01  DAILY TASKS",10,WHITE,true); dailyTab.setGravity(Gravity.CENTER); dailyTab.setPadding(dp(8),dp(12),dp(8),dp(12));
        TextView jeeTab=txt("02  JEE TRACKER",10,MUTED,true); jeeTab.setGravity(Gravity.CENTER); jeeTab.setPadding(dp(8),dp(12),dp(8),dp(12));
        tabs.addView(dailyTab,new LinearLayout.LayoutParams(0,-2,1)); tabs.addView(jeeTab,new LinearLayout.LayoutParams(0,-2,1));
        content.addView(tabs,m(-1,-2,0,0,0,10));

        LinearLayout daily=new LinearLayout(this); daily.setOrientation(LinearLayout.VERTICAL);
        LinearLayout date=new LinearLayout(this);date.setGravity(Gravity.CENTER_VERTICAL);
        date.addView(txt("TODAY'S PRIORITIES",9,0xffc7a6ef,true),new LinearLayout.LayoutParams(0,-2,1));date.addView(txt(DailyData.displayDate(),10,MUTED,true));daily.addView(date,m(-1,-2,0,0,0,10));
        LinearLayout progress=checklistGlassCard();progress.setPadding(dp(15),dp(14),dp(15),dp(14));
        LinearLayout progressHead=new LinearLayout(this);progressHead.setGravity(Gravity.CENTER_VERTICAL);
        TextView progressLabel=txt("TODAY'S PROGRESS",9,MUTED,true);progressHead.addView(progressLabel,new LinearLayout.LayoutParams(0,-2,1));
        TextView percent=txt("0%",23,0xffd6b8ff,true);progressHead.addView(percent);progress.addView(progressHead);
        TextView count=txt("0 / 0 tasks completed",13,WHITE,true);progress.addView(count,m(-1,-2,0,7,0,8));
        android.widget.ProgressBar taskBar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);taskBar.setMax(100);taskBar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffb47aff));taskBar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff40344c));progress.addView(taskBar,m(-1,dp(7),0,0,0,0));daily.addView(progress,m(-1,-2,0,0,0,10));
        LinearLayout streakRow=new LinearLayout(this);streakRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout current=checklistGlassCard();current.setPadding(dp(13),dp(12),dp(13),dp(12));current.addView(txt("🔥  CURRENT STREAK",9,0xffffc18a,true));TextView currentValue=txt("0 days",22,WHITE,true);current.addView(currentValue,m(-1,-2,0,6,0,0));
        LinearLayout longest=checklistGlassCard();longest.setPadding(dp(13),dp(12),dp(13),dp(12));longest.addView(txt("✦  LONGEST STREAK",9,0xffd4b6ff,true));TextView longestValue=txt("0 days",22,WHITE,true);longest.addView(longestValue,m(-1,-2,0,6,0,0));
        LinearLayout.LayoutParams half=new LinearLayout.LayoutParams(0,-2,1);half.setMargins(0,0,dp(5),0);streakRow.addView(current,half);LinearLayout.LayoutParams half2=new LinearLayout.LayoutParams(0,-2,1);half2.setMargins(dp(5),0,0,0);streakRow.addView(longest,half2);daily.addView(streakRow,m(-1,-2,0,0,0,10));
        LinearLayout week=checklistGlassCard();week.setPadding(dp(13),dp(12),dp(13),dp(12));week.addView(txt("WEEKLY CONSISTENCY",10,WHITE,true));
        LinearLayout weekBars=new LinearLayout(this);weekBars.setGravity(Gravity.BOTTOM);String[] dayNames={"M","T","W","T","F","S","S"};Calendar monday=Calendar.getInstance();monday.set(Calendar.HOUR_OF_DAY,0);monday.set(Calendar.MINUTE,0);monday.set(Calendar.SECOND,0);monday.set(Calendar.MILLISECOND,0);monday.add(Calendar.DAY_OF_YEAR,-((monday.get(Calendar.DAY_OF_WEEK)+5)%7));Calendar today=Calendar.getInstance();today.set(Calendar.HOUR_OF_DAY,0);today.set(Calendar.MINUTE,0);today.set(Calendar.SECOND,0);today.set(Calendar.MILLISECOND,0);
        for(int i=0;i<7;i++){Calendar day=(Calendar)monday.clone();day.add(Calendar.DAY_OF_YEAR,i);String key=DailyData.key(day);boolean future=day.after(today);boolean done=DailyData.checklistDayComplete(this,key);LinearLayout col=new LinearLayout(this);col.setOrientation(LinearLayout.VERTICAL);col.setGravity(Gravity.CENTER_HORIZONTAL);android.widget.FrameLayout track=new android.widget.FrameLayout(this);track.setBackground(bg(0xff30283a,7));if(done){View fill=new View(this);fill.setBackground(bg(0xffa66be0,7));track.addView(fill,new android.widget.FrameLayout.LayoutParams(-1,-1));}col.addView(track,new LinearLayout.LayoutParams(-1,dp(55)));col.addView(txt(dayNames[i],9,future?MUTED:WHITE,true));weekBars.addView(col,new LinearLayout.LayoutParams(0,dp(78),1));}
        week.addView(weekBars,m(-1,dp(78),0,9,0,0));TextView weeklySummary=txt("This week: "+DailyData.checklistWeeklyPercent(this,0)+"% completed",10,MUTED,false);week.addView(weeklySummary,m(-1,-2,0,5,0,0));daily.addView(week,m(-1,-2,0,0,0,10));
        LinearLayout taskCard=checklistGlassCard();taskCard.setPadding(dp(13),dp(13),dp(13),dp(12));LinearLayout taskHeader=new LinearLayout(this);taskHeader.setGravity(Gravity.CENTER_VERTICAL);taskHeader.addView(txt("TODAY'S CHECKLIST",11,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));TextView add=txt("＋ ADD TASK",9,0xffd6b8ff,true);add.setPadding(dp(8),dp(7),dp(3),dp(7));taskHeader.addView(add);taskCard.addView(taskHeader,m(-1,-2,0,0,0,8));
        LinearLayout taskList=new LinearLayout(this);taskList.setOrientation(LinearLayout.VERTICAL);taskCard.addView(taskList,m(-1,-2,0,0,0,0));
        final Runnable[] refresh={null};
        refresh[0]=()->{org.json.JSONArray tasks=DailyData.checklistTasks(this);taskList.removeAllViews();int done=DailyData.checklistCompleted(this),total=tasks.length(),pct=total==0?0:(int)Math.round(done*100.0/total);count.setText(done+" / "+total+" tasks completed");percent.setText(pct+"%");taskBar.setProgress(pct);currentValue.setText(DailyData.checklistCurrentStreak(this)+" days");longestValue.setText(DailyData.checklistLongestStreak(this)+" days");weeklySummary.setText("This week: "+DailyData.checklistWeeklyPercent(this,0)+"% completed");
            if(total==0){TextView empty=txt("No tasks yet. Add the priorities you want to finish today.",11,MUTED,false);empty.setPadding(dp(8),dp(14),dp(8),dp(14));taskList.addView(empty);}
            for(int i=0;i<tasks.length();i++){org.json.JSONObject item=tasks.optJSONObject(i);if(item==null)continue;final String id=item.optString("id");final String title=item.optString("title");final boolean checked=item.optBoolean("done",false);LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(10),dp(8),dp(7),dp(8));row.setBackground(bg(0x662c2435,13));android.widget.CheckBox box=new android.widget.CheckBox(this);box.setButtonTintList(new android.content.res.ColorStateList(new int[][]{new int[]{android.R.attr.state_checked},new int[]{}},new int[]{0xffb47aff,0xff82768f}));box.setText(title);box.setTextSize(12);box.setTextColor(checked?0xffa79caf:WHITE);box.setChecked(checked);box.setPadding(0,0,dp(4),0);row.addView(box,new LinearLayout.LayoutParams(0,-2,1));TextView edit=txt("✎",16,0xffc7a6ef,true);edit.setPadding(dp(9),dp(7),dp(9),dp(7));row.addView(edit);TextView del=txt("×",19,0xff9b8da6,true);del.setPadding(dp(9),dp(5),dp(5),dp(5));row.addView(del);box.setOnCheckedChangeListener((button,isChecked)->{org.json.JSONArray now=DailyData.checklistTasks(this);for(int j=0;j<now.length();j++){org.json.JSONObject o=now.optJSONObject(j);if(o!=null&&id.equals(o.optString("id")))try{o.put("done",isChecked);}catch(Exception ignored){}}DailyData.saveChecklistTasks(this,now);CadenceUiSounds.play(this,"save");refresh[0].run();});edit.setOnClickListener(v->showChecklistTaskEditor(id,title,refresh[0]));del.setOnClickListener(v->{org.json.JSONArray now=DailyData.checklistTasks(this),next=new org.json.JSONArray();for(int j=0;j<now.length();j++){org.json.JSONObject o=now.optJSONObject(j);if(o!=null&&!id.equals(o.optString("id")))next.put(o);}DailyData.saveChecklistTasks(this,next);CadenceUiSounds.play(this,"select");refresh[0].run();});taskList.addView(row,m(-1,-2,0,0,0,6));}
        };
        add.setOnClickListener(v->showChecklistTaskEditor(null,"",refresh[0]));refresh[0].run();daily.addView(taskCard,m(-1,-2,0,0,0,10));
        daily.addView(note("Your daily task list is saved separately for each date. Complete every task to extend your streak."),m(-1,-2,0,0,0,0));

        LinearLayout jee=new LinearLayout(this);jee.setOrientation(LinearLayout.VERTICAL);LinearLayout dateJ=new LinearLayout(this);dateJ.setGravity(Gravity.CENTER_VERTICAL);dateJ.addView(txt("TODAY'S JEE RECORD",9,0xffc7a6ef,true),new LinearLayout.LayoutParams(0,-2,1));dateJ.addView(txt(DailyData.displayDate(),10,MUTED,true));jee.addView(dateJ,m(-1,-2,0,0,0,10));
        LinearLayout counters=new LinearLayout(this);counters.setOrientation(LinearLayout.HORIZONTAL);LinearLayout.LayoutParams first=new LinearLayout.LayoutParams(0,-2,1);first.setMargins(0,0,dp(6),0);LinearLayout.LayoutParams second=new LinearLayout.LayoutParams(0,-2,1);second.setMargins(dp(6),0,0,0);counters.addView(jeeCounterCard("LECTURES",true),first);counters.addView(jeeCounterCard("QUESTIONS",false),second);jee.addView(counters,m(-1,-2,0,0,0,10));
        LinearLayout q=checklistGlassCard();q.setPadding(dp(14),dp(13),dp(14),dp(14));LinearLayout qh=new LinearLayout(this);qh.setGravity(Gravity.CENTER_VERTICAL);qh.addView(txt("DAILY QUESTION TARGET",10,MUTED,true),new LinearLayout.LayoutParams(0,-2,1));TextView qe=txt("EDIT  ✎",10,0xffc7a6ef,true);qe.setOnClickListener(v->editJeeTarget(false));qh.addView(qe);q.addView(qh);int target=DailyData.target(this),questions=DailyData.questions(this);q.addView(txt(questions+" of "+target+" questions",15,WHITE,true),m(-1,-2,0,9,0,8));android.widget.ProgressBar qb=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);qb.setMax(target);qb.setProgress(Math.min(questions,target));qb.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffa78bfa));qb.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff393441));q.addView(qb,m(-1,dp(7),0,0,0,0));jee.addView(q,m(-1,-2,0,0,0,9));
        LinearLayout l=checklistGlassCard();l.setPadding(dp(14),dp(13),dp(14),dp(14));LinearLayout lh=new LinearLayout(this);lh.setGravity(Gravity.CENTER_VERTICAL);lh.addView(txt("DAILY LECTURE TARGET",10,MUTED,true),new LinearLayout.LayoutParams(0,-2,1));TextView le=txt("EDIT  ✎",10,0xffc7a6ef,true);le.setOnClickListener(v->editJeeTarget(true));lh.addView(le);l.addView(lh);int lg=DailyData.lectureTarget(this),lc=DailyData.lectures(this);l.addView(txt(lc+" of "+lg+" lectures",15,WHITE,true),m(-1,-2,0,9,0,8));android.widget.ProgressBar lb=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);lb.setMax(lg);lb.setProgress(Math.min(lc,lg));lb.setProgressTintList(android.content.res.ColorStateList.valueOf(0xff55b7ff));lb.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff393441));l.addView(lb,m(-1,dp(7),0,0,0,0));jee.addView(l,m(-1,-2,0,0,0,10));
        jee.addView(section("WEEKLY & MONTHLY JEE STATISTICS"),m(-1,-2,0,0,0,8));addJeeWeeklyStats(jee);
        slides.addView(daily,new android.widget.FrameLayout.LayoutParams(-1,-2));slides.addView(jee,new android.widget.FrameLayout.LayoutParams(-1,-2));content.addView(slides,m(-1,-2,0,0,0,0));
        Runnable selectDaily=()->{slides.setDisplayedChild(0);dailyTab.setTextColor(WHITE);jeeTab.setTextColor(MUTED);dailyTab.setBackground(bg(0xff382747,12));jeeTab.setBackgroundColor(Color.TRANSPARENT);};Runnable selectJee=()->{slides.setDisplayedChild(1);dailyTab.setTextColor(MUTED);jeeTab.setTextColor(WHITE);dailyTab.setBackgroundColor(Color.TRANSPARENT);jeeTab.setBackground(bg(0xff382747,12));};dailyTab.setOnClickListener(v->selectDaily.run());jeeTab.setOnClickListener(v->selectJee.run());dailyTab.setBackground(bg(0xff382747,12));
        final float[] down={0,0};slides.setOnTouchListener((v,event)->{if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){down[0]=event.getX();down[1]=event.getY();return true;}if(event.getAction()==android.view.MotionEvent.ACTION_UP){float dx=event.getX()-down[0],dy=event.getY()-down[1];if(Math.abs(dx)>dp(48)&&Math.abs(dx)>Math.abs(dy)*1.25f){if(dx<0)selectJee.run();else selectDaily.run();return true;}}return true;});
    }

    private void showChecklistTaskEditor(String id,String current,Runnable refresh){
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setPadding(dp(20),dp(18),dp(20),dp(16));panel.setBackground(editorSurface());panel.addView(txt(id==null?"ADD A TASK":"EDIT TASK",9,0xffc9a9e5,true));panel.addView(txt("Today's priority",20,WHITE,true),m(-1,-2,0,5,0,12));EditText input=edit("Task name");input.setText(current);input.setSingleLine(true);input.setTextSize(14);input.setSelectAllOnFocus(true);input.setBackground(bg(0xff34303d,14));panel.addView(input,m(-1,dp(54),0,0,0,14));LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);TextView cancel=editorAction("Cancel",false),save=editorAction(id==null?"Add task":"Save changes",true);actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(46),1));LinearLayout.LayoutParams sl=new LinearLayout.LayoutParams(0,dp(46),1);sl.setMargins(dp(9),0,0,0);actions.addView(save,sl);panel.addView(actions);android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setView(panel).create();cancel.setOnClickListener(v->dialog.dismiss());save.setOnClickListener(v->{String title=input.getText().toString().trim();if(title.isEmpty()){input.setError("Enter a task name");return;}org.json.JSONArray old=DailyData.checklistTasks(this),next=new org.json.JSONArray();boolean updated=false;for(int i=0;i<old.length();i++){org.json.JSONObject o=old.optJSONObject(i);if(o==null)continue;if(id!=null&&id.equals(o.optString("id"))){try{o.put("title",title);}catch(Exception ignored){}updated=true;}next.put(o);}if(!updated){org.json.JSONObject o=new org.json.JSONObject();try{o.put("id",java.util.UUID.randomUUID().toString());o.put("title",title);o.put("done",false);next.put(o);}catch(Exception ignored){}}DailyData.saveChecklistTasks(this,next);CadenceUiSounds.play(this,"save");dialog.dismiss();refresh.run();});styleEditorDialog(dialog);
    }
'''
s=replace_method(s,'    private void renderJeeDaily() {',render)
for old,new in [
    ('private void addJeeWeeklyStats(){','private void addJeeWeeklyStats(LinearLayout host){'),
    ('private void addJeeWeeklyChart(boolean lectures){','private void addJeeWeeklyChart(LinearLayout host,boolean lectures){'),
    ('private void addJeeMonthlySummary(boolean lectures){','private void addJeeMonthlySummary(LinearLayout host,boolean lectures){')]:
    if old not in s: raise RuntimeError('Missing stats signature '+old)
    s=s.replace(old,new,1)
a,b=span(s,'    private void addJeeWeeklyStats(LinearLayout host){')
chunk=s[a:b].replace('content.addView(','host.addView(').replace('addJeeWeeklyChart(true);addJeeWeeklyChart(false);','addJeeWeeklyChart(host,true);addJeeWeeklyChart(host,false);').replace('addJeeMonthlySummary(true);addJeeMonthlySummary(false);','addJeeMonthlySummary(host,true);addJeeMonthlySummary(host,false);')
s=s[:a]+chunk+s[b:]
a,b=span(s,'    private void addJeeWeeklyChart(LinearLayout host,boolean lectures){')
chunk=s[a:b].replace('content.addView(','host.addView(')
s=s[:a]+chunk+s[b:]
a,b=span(s,'    private void addJeeMonthlySummary(LinearLayout host,boolean lectures){')
chunk=s[a:b].replace('content.addView(','host.addView(')
s=s[:a]+chunk+s[b:]
activity.write_text(s,encoding='utf-8')
data.write_text(d,encoding='utf-8')

a,b=span(activity.read_text(encoding='utf-8'),'    private void renderJeeDaily()')
chunk=activity.read_text(encoding='utf-8')[a:b]
for token in ['DAILY TASKS','JEE TRACKER','ViewFlipper','showChecklistTaskEditor','checklistCurrentStreak','addJeeWeeklyStats(jee)']:
    assert token in chunk,token
assert 'for(int i=0;i<3;i++)' not in chunk
assert 'static org.json.JSONArray checklistTasks(Context c)' in data.read_text(encoding='utf-8')
print('PASS v97: two swipeable Checklist slides; unlimited editable date-keyed tasks; daily completion/streak; separate JEE counters, targets and weekly/monthly stats.')
