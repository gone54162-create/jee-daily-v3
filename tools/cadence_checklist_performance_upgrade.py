from pathlib import Path
import re
a=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=a.read_text()
# Persistent, independent animated ambience layer behind the complete app shell.
s=s.replace("""android.widget.FrameLayout root=new android.widget.FrameLayout(this);
        root.setBackground(glassBackground);root.setWillNotDraw(false);
        root.addView(shell,new android.widget.FrameLayout.LayoutParams(-1,-1));
        setContentView(root);glassBackground.setVisible(true,true);""","""android.widget.FrameLayout root=new android.widget.FrameLayout(this);
        root.setBackgroundColor(Color.TRANSPARENT);
        View ambienceLayer=new View(this);ambienceLayer.setBackground(glassBackground);
        root.addView(ambienceLayer,new android.widget.FrameLayout.LayoutParams(-1,-1));
        root.addView(shell,new android.widget.FrameLayout.LayoutParams(-1,-1));
        setContentView(root);glassBackground.setVisible(true,true);ambienceLayer.invalidate();""",1)
s=s.replace('addNav("Focus","focus"); addNav("JEE Daily","jee_daily");','addNav("Focus","focus"); addNav("Checklist","jee_daily");',1)
s=s.replace('header("JEE Daily","Track the work that moves your preparation forward.");','header("Checklist","Track lectures, questions and daily preparation tasks.");',1)
s=s.replace('focusStat.addView(txt("FOCUS TIME",8,MUTED,true));','focusStat.addView(txt("LECTURES TODAY",8,MUTED,true));',1)
s=s.replace('focusStat.addView(txt(formatDuration(CadenceStore.currentFocusMs(this)),18,0xffc7a6ef,true),m(-1,-2,0,4,0,0));','focusStat.addView(txt(String.valueOf(DailyData.lectures(this)),18,0xffc7a6ef,true),m(-1,-2,0,4,0,0));',1)
s=s.replace('TextView edit=txt("EDIT TARGET  ↗",9,0xffc7a6ef,true);edit.setPadding(dp(8),dp(5),dp(4),dp(5));edit.setOnClickListener(v->editJeeQuestionTarget());','TextView edit=txt("EDIT  ✎",10,0xffc7a6ef,true);edit.setPadding(dp(8),dp(5),dp(4),dp(5));edit.setOnClickListener(v->editJeeTarget(false));',1)
needle='''bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff393441));
        progress.addView(bar,m(-1,dp(7),0,0,0,0));content.addView(progress,m(-1,-2,0,0,0,12));'''
repl='''bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff393441));
        progress.addView(bar,m(-1,dp(7),0,0,0,0));content.addView(progress,m(-1,-2,0,0,0,12));
        LinearLayout lectureTarget=card();lectureTarget.setPadding(dp(14),dp(13),dp(14),dp(14));
        LinearLayout lectureHead=new LinearLayout(this);lectureHead.setGravity(Gravity.CENTER_VERTICAL);
        lectureHead.addView(txt("DAILY LECTURE TARGET",10,MUTED,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView editLecture=txt("EDIT  ✎",10,0xffc7a6ef,true);editLecture.setOnClickListener(v->editJeeTarget(true));lectureHead.addView(editLecture);
        lectureTarget.addView(lectureHead);
        int lectureGoal=DailyData.lectureTarget(this),lectureCount=DailyData.lectures(this);
        lectureTarget.addView(txt(lectureCount+" of "+lectureGoal+" lectures",15,WHITE,true),m(-1,-2,0,9,0,8));
        android.widget.ProgressBar lectureBar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        lectureBar.setMax(lectureGoal);lectureBar.setProgress(Math.min(lectureCount,lectureGoal));
        lectureBar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xff55b7ff));
        lectureBar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff393441));
        lectureTarget.addView(lectureBar,m(-1,dp(7),0,0,0,0));content.addView(lectureTarget,m(-1,-2,0,0,0,12));
        addJeeWeeklyStats();'''
if needle not in s: raise SystemExit("question progress block not found")
s=s.replace(needle,repl,1)
start=s.index('    private void editJeeQuestionTarget(){')
end=s.index('\n    private void renderBlocks()',start)
s=s[:start]+'''    private void editJeeTarget(boolean lectures){
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setPadding(dp(16),dp(14),dp(16),dp(8));panel.setBackground(bg(0xff211b2b,18));
        panel.addView(txt(lectures?"LECTURES PER DAY":"QUESTIONS PER DAY",9,0xffc7a6ef,true));
        EditText input=edit(lectures?"Lecture target":"Question target");input.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        input.setText(String.valueOf(lectures?DailyData.lectureTarget(this):DailyData.target(this)));input.setTextSize(23);input.setGravity(Gravity.CENTER);
        panel.addView(input,m(-1,dp(58),0,9,0,8));panel.addView(txt("Set a realistic daily target. You can edit it anytime.",10,MUTED,false));
        android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setTitle(lectures?"Edit lecture target":"Edit question target").setView(panel).setNegativeButton("Cancel",null).setPositiveButton("Save",null).create();
        dialog.setOnShowListener(v->dialog.getButton(-1).setOnClickListener(w->{try{int n=Integer.parseInt(input.getText().toString().trim());if(lectures)DailyData.setLectureTarget(this,n);else DailyData.setTarget(this,n);WidgetRefresh.update(this);dialog.dismiss();show("jee_daily");}catch(Exception e){input.setError("Enter a valid target");}}));dialog.show();
    }
    private void addJeeWeeklyStats(){
        content.addView(section("WEEKLY PROGRESS  ·  MONDAY TO SUNDAY"),m(-1,-2,0,0,0,8));
        addJeeWeeklyChart(true);addJeeWeeklyChart(false);
        content.addView(note("Daily totals are saved by date. Days before tracking began show zero; past totals are never guessed."),m(-1,-2,0,0,0,12));
    }
    private void addJeeWeeklyChart(boolean lectures){
        LinearLayout panel=card();panel.setPadding(dp(13),dp(13),dp(13),dp(12));panel.addView(txt(lectures?"LECTURES COMPLETED":"QUESTIONS SOLVED",10,MUTED,true));
        Calendar monday=Calendar.getInstance();monday.set(Calendar.HOUR_OF_DAY,0);monday.set(Calendar.MINUTE,0);monday.set(Calendar.SECOND,0);monday.set(Calendar.MILLISECOND,0);
        monday.add(Calendar.DAY_OF_YEAR,-((monday.get(Calendar.DAY_OF_WEEK)+5)%7));
        int[] values=new int[7];int max=1;String[] names={"Mon","Tue","Wed","Thu","Fri","Sat","Sun"};
        for(int i=0;i<7;i++){Calendar day=(Calendar)monday.clone();day.add(Calendar.DAY_OF_YEAR,i);values[i]=DailyData.history(this,DailyData.key(day),lectures);max=Math.max(max,values[i]);}
        LinearLayout bars=new LinearLayout(this);bars.setGravity(Gravity.BOTTOM);bars.setOrientation(LinearLayout.HORIZONTAL);
        for(int i=0;i<7;i++){LinearLayout col=new LinearLayout(this);col.setOrientation(LinearLayout.VERTICAL);col.setGravity(Gravity.CENTER_HORIZONTAL);
            col.addView(txt(String.valueOf(values[i]),9,WHITE,true),new LinearLayout.LayoutParams(-1,dp(18)));
            android.widget.FrameLayout track=new android.widget.FrameLayout(this);track.setBackground(bg(0xff302b38,7));
            View fill=new View(this);fill.setBackground(bg(lectures?0xff55b7ff:0xffa78bfa,7));
            track.addView(fill,new android.widget.FrameLayout.LayoutParams(-1,Math.max(dp(3),dp(76)*values[i]/max),Gravity.BOTTOM));
            col.addView(track,new LinearLayout.LayoutParams(-1,dp(80)));col.addView(txt(names[i],9,MUTED,true),new LinearLayout.LayoutParams(-1,dp(20)));
            bars.addView(col,new LinearLayout.LayoutParams(0,dp(118),1));}
        panel.addView(bars,m(-1,dp(118),0,10,0,0));content.addView(panel,m(-1,-2,0,0,0,10));
    }
''' + s[end:]
# Aggregate monthly UsageStats rather than replaying every event in a month.
s=s.replace('java.util.Map<String,Long> usage=readForegroundUsage(range[0],range[1]);','java.util.Map<String,Long> usage="month".equals(period)?readMonthlyUsage(range[0],range[1]):readForegroundUsage(range[0],range[1]);',1)
idx=s.index('    private java.util.Map<String,Long> readForegroundUsage(long from,long to)')
s=s[:idx]+'''    private java.util.Map<String,Long> readMonthlyUsage(long from,long to){
        java.util.Map<String,Long> totals=new java.util.HashMap<>();
        try{UsageStatsManager manager=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
            java.util.List<UsageStats> stats=manager.queryUsageStats(UsageStatsManager.INTERVAL_DAILY,from,to);
            if(stats!=null)for(UsageStats item:stats){String pkg=item.getPackageName();long ms=item.getTotalTimeInForeground();if(pkg!=null&&ms>0&&!pkg.equals(getPackageName()))totals.put(pkg,totals.getOrDefault(pkg,0L)+ms);}
        }catch(Exception ignored){}return totals;
    }
''' + s[idx:]
# Reduce installed-app enumeration overhead and defer icon loading.
s=s.replace('pm.getInstalledApplications(android.content.pm.PackageManager.GET_META_DATA)','pm.getInstalledApplications(0)',1)
s=s.replace('''try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
            tile.addView(icon,m(dp(40),dp(40),0,0,11,0));''','''icon.setImageResource(android.R.drawable.sym_def_app_icon);
            final android.content.pm.ApplicationInfo iconInfo=info;
            new Thread(()->{try{android.graphics.drawable.Drawable drawable=pm.getApplicationIcon(iconInfo);runOnUiThread(()->{if(icon.getParent()!=null)icon.setImageDrawable(drawable);});}catch(Exception ignored){}}).start();
            tile.addView(icon,m(dp(40),dp(40),0,0,11,0));''',1)
# Easier horizontal gesture recognition on the recommendation pager.
s=s.replace('Math.abs(dx)>dp(32)&&Math.abs(dx)>Math.abs(dy)*1.25f','Math.abs(dx)>dp(12)&&Math.abs(dx)>Math.abs(dy)*1.10f',1)
s=s.replace('Math.abs(dx)>dp(42)','Math.abs(dx)>dp(24)',1)
a.write_text(s)

dpath=Path("app/src/main/java/com/jeedaily/v3/DailyData.java")
d=dpath.read_text()
d=d.replace('''if (!today.equals(p.getString("date", ""))) {
            SharedPreferences.Editor editor = p.edit().putString("date", today).putInt("lectures", 0).putInt("questions", 0)''','''if (!today.equals(p.getString("date", ""))) {
            String previous=p.getString("date","");
            if(!previous.isEmpty())p.edit().putInt("history_"+previous+"_lectures",p.getInt("lectures",0)).putInt("history_"+previous+"_questions",p.getInt("questions",0)).apply();
            SharedPreferences.Editor editor = p.edit().putString("date", today).putInt("lectures", 0).putInt("questions", 0)''',1)
d=d.replace('''if (!p.contains("target")) editor.putInt("target", 30);''','''if (!p.contains("target")) editor.putInt("target", 30);
            if (!p.contains("lecture_target")) editor.putInt("lecture_target", 5);''',1)
d=d.replace('''static int target(Context c) { ensureToday(c); return Math.max(1, prefs(c).getInt("target", 30)); }''','''static int target(Context c) { ensureToday(c); return Math.max(1, prefs(c).getInt("target", 30)); }
    static int lectureTarget(Context c) { ensureToday(c); return Math.max(1,prefs(c).getInt("lecture_target",5)); }
    static void setLectureTarget(Context c,int target) { ensureToday(c);prefs(c).edit().putInt("lecture_target",Math.max(1,Math.min(100,target))).apply(); }
    static String key(java.util.Calendar day) { return new java.text.SimpleDateFormat("yyyy-MM-dd",Locale.US).format(day.getTime()); }
    static int history(Context c,String date,boolean lectures) { ensureToday(c);SharedPreferences p=prefs(c);String k=lectures?"lectures":"questions";return date.equals(todayKey())?p.getInt(k,0):p.getInt("history_"+date+"_"+k,0); }''',1)
d=d.replace('''p.edit().putInt("lectures", Math.max(0, p.getInt("lectures", 0) + amount)).apply();''','''int value=Math.max(0,p.getInt("lectures",0)+amount);p.edit().putInt("lectures",value).putInt("history_"+todayKey()+"_lectures",value).apply();''',1)
d=d.replace('''p.edit().putInt("questions", Math.max(0, p.getInt("questions", 0) + amount)).apply();''','''int value=Math.max(0,p.getInt("questions",0)+amount);p.edit().putInt("questions",value).putInt("history_"+todayKey()+"_questions",value).apply();''',1)
dpath.write_text(d)
