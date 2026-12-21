from pathlib import Path
import math, wave, struct, re

root=Path("app/src/main")
pkg=root/"java/com/jeedaily/v3"
activity=pkg/"CadenceActivity.java"
store=pkg/"DailyData.java"
service=pkg/"CadenceAccessibilityService.java"
s=activity.read_text(encoding="utf-8")
d=store.read_text(encoding="utf-8")
a=service.read_text(encoding="utf-8")

# Persist per-date question and lecture targets. Missing legacy dates stay explicitly untracked.
old='''            if(!previous.isEmpty())p.edit().putInt("history_"+previous+"_lectures",p.getInt("lectures",0)).putInt("history_"+previous+"_questions",p.getInt("questions",0)).apply();
  SharedPreferences.Editor editor = p.edit().putString("date", today).putInt("lectures", 0).putInt("questions", 0)
      .putBoolean("check_0", false).putBoolean("check_1", false)
      .putBoolean("check_2", false).putBoolean("check_3", false);
  if (!p.contains("target")) editor.putInt("target", 30);
  if (!p.contains("lecture_target")) editor.putInt("lecture_target", 5);
  editor.apply();'''
new='''            if(!previous.isEmpty())p.edit()
      .putInt("history_"+previous+"_lectures",p.getInt("lectures",0))
      .putInt("history_"+previous+"_questions",p.getInt("questions",0))
      .putInt("target_"+previous,p.getInt("target",30))
      .putInt("lecture_target_"+previous,p.getInt("lecture_target",5)).apply();
  SharedPreferences.Editor editor = p.edit().putString("date", today).putInt("lectures", 0).putInt("questions", 0)
      .putBoolean("check_0", false).putBoolean("check_1", false)
      .putBoolean("check_2", false).putBoolean("check_3", false);
  if (!p.contains("target")) editor.putInt("target", 30);
  if (!p.contains("lecture_target")) editor.putInt("lecture_target", 5);
  editor.putInt("target_"+today,p.getInt("target",30))
      .putInt("lecture_target_"+today,p.getInt("lecture_target",5));
  editor.apply();'''
if old not in d: raise SystemExit("DailyData.ensureToday anchor missing")
d=d.replace(old,new,1)
old='''    static int lectureTarget(Context c) { ensureToday(c); return Math.max(1,prefs(c).getInt("lecture_target",5)); }
    static void setLectureTarget(Context c,int target) { ensureToday(c);prefs(c).edit().putInt("lecture_target",Math.max(1,Math.min(100,target))).apply(); }
    static String key(java.util.Calendar day) { return new java.text.SimpleDateFormat("yyyy-MM-dd",Locale.US).format(day.getTime()); }
    static int history(Context c,String date,boolean lectures) { ensureToday(c);SharedPreferences p=prefs(c);String k=lectures?"lectures":"questions";return date.equals(todayKey())?p.getInt(k,0):p.getInt("history_"+date+"_"+k,0); }'''
new='''    static int lectureTarget(Context c) { ensureToday(c); return Math.max(1,prefs(c).getInt("lecture_target",5)); }
    static void setLectureTarget(Context c,int target) { ensureToday(c);int v=Math.max(1,Math.min(1000,target));prefs(c).edit().putInt("lecture_target",v).putInt("lecture_target_"+todayKey(),v).apply(); }
    static String key(java.util.Calendar day) { return new java.text.SimpleDateFormat("yyyy-MM-dd",Locale.US).format(day.getTime()); }
    static int targetForDate(Context c,String date,boolean lectures) { ensureToday(c);SharedPreferences p=prefs(c);return p.getInt((lectures?"lecture_target_":"target_")+date,0); }
    static int history(Context c,String date,boolean lectures) { ensureToday(c);SharedPreferences p=prefs(c);String k=lectures?"lectures":"questions";return date.equals(todayKey())?p.getInt(k,0):p.getInt("history_"+date+"_"+k,0); }'''
if old not in d: raise SystemExit("DailyData target accessors anchor missing")
d=d.replace(old,new,1)
old='''        ensureToday(c); prefs(c).edit().putInt("target", Math.max(1, Math.min(500, target))).apply();'''
new='''        ensureToday(c);int v=Math.max(1,Math.min(1000,target));prefs(c).edit().putInt("target",v).putInt("target_"+todayKey(),v).apply();'''
if old not in d: raise SystemExit("DailyData.setTarget anchor missing")
d=d.replace(old,new,1)
same_day='''            editor.apply();
        }
    }

    static int lectures'''
same_day_new='''            editor.apply();
        } else {
  String targetKey="target_"+today,lectureKey="lecture_target_"+today;
  if(!p.contains(targetKey)||!p.contains(lectureKey))p.edit()
      .putInt(targetKey,p.getInt("target",30))
      .putInt(lectureKey,p.getInt("lecture_target",5)).apply();
        }
    }

    static int lectures'''
if same_day not in d: raise SystemExit("DailyData same-day snapshot anchor missing")
d=d.replace(same_day,same_day_new,1)
if 'static int targetForDate(Context c,String date,boolean lectures)' not in d: raise SystemExit("Target history method not installed")
store.write_text(d,encoding="utf-8")

# Weekly bars use each day's own saved target, not the largest observed count.
start=s.find("    private void addJeeWeeklyStats(){")
end=s.find("\n    private void renderBlocks() {",start)
if start<0 or end<0: raise SystemExit("Checklist weekly stats methods not found")
replacement='''    private void addJeeWeeklyStats(){
        content.addView(section("WEEKLY PROGRESS  ·  MONDAY TO SUNDAY"),m(-1,-2,0,0,0,8));
        addJeeWeeklyChart(true);addJeeWeeklyChart(false);
        addJeeMonthlySummary(true);addJeeMonthlySummary(false);
        content.addView(note("Each day is measured against its own saved target. Weekly and monthly percentages use the sum of those daily targets. Future days and dates without a saved target are excluded."),m(-1,-2,0,0,0,12));
    }
    private void addJeeWeeklyChart(boolean lectures){
        LinearLayout panel=card();panel.setPadding(dp(13),dp(13),dp(13),dp(12));
        panel.addView(txt(lectures?"LECTURES COMPLETED":"QUESTIONS SOLVED",10,MUTED,true));
        Calendar monday=Calendar.getInstance();monday.set(Calendar.HOUR_OF_DAY,0);monday.set(Calendar.MINUTE,0);monday.set(Calendar.SECOND,0);monday.set(Calendar.MILLISECOND,0);
        monday.add(Calendar.DAY_OF_YEAR,-((monday.get(Calendar.DAY_OF_WEEK)+5)%7));
        Calendar today=Calendar.getInstance();today.set(Calendar.HOUR_OF_DAY,0);today.set(Calendar.MINUTE,0);today.set(Calendar.SECOND,0);today.set(Calendar.MILLISECOND,0);
        int[] values=new int[7],goals=new int[7],pct=new int[7];long total=0,goalTotal=0;int tracked=0;
        String[] names={"Mon","Tue","Wed","Thu","Fri","Sat","Sun"};
        for(int i=0;i<7;i++){
  Calendar day=(Calendar)monday.clone();day.add(Calendar.DAY_OF_YEAR,i);String key=DailyData.key(day);
  values[i]=DailyData.history(this,key,lectures);goals[i]=day.after(today)?0:DailyData.targetForDate(this,key,lectures);
  if(goals[i]>0){total+=values[i];goalTotal+=goals[i];tracked++;pct[i]=(int)Math.round(values[i]*100.0/goals[i]);}
        }
        int overall=goalTotal<=0?0:(int)Math.round(total*100.0/goalTotal);
        panel.addView(txt(total+" / "+goalTotal+"  ·  "+overall+"% weekly completion",14,WHITE,true),m(-1,-2,0,7,0,1));
        panel.addView(txt(tracked+" days with saved targets",9,MUTED,false),m(-1,-2,0,1,0,0));
        LinearLayout bars=new LinearLayout(this);bars.setGravity(Gravity.BOTTOM);bars.setOrientation(LinearLayout.HORIZONTAL);
        for(int i=0;i<7;i++){
  LinearLayout col=new LinearLayout(this);col.setOrientation(LinearLayout.VERTICAL);col.setGravity(Gravity.CENTER_HORIZONTAL);
  String top=goals[i]>0?(values[i]+"/"+goals[i]):(values[i]>0?String.valueOf(values[i]):"—");
  col.addView(txt(top,8,WHITE,true),new LinearLayout.LayoutParams(-1,dp(18)));
  android.widget.FrameLayout track=new android.widget.FrameLayout(this);track.setBackground(bg(0xff302b38,7));
  View fill=new View(this);fill.setBackground(bg(lectures?0xff55b7ff:0xffa78bfa,7));
  int height=goals[i]<=0?0:(int)(dp(76)*Math.min(100,pct[i])/100f);
  if(height>0)track.addView(fill,new android.widget.FrameLayout.LayoutParams(-1,Math.max(dp(2),height),Gravity.BOTTOM));
  col.addView(track,new LinearLayout.LayoutParams(-1,dp(80)));
  String dayLabel=names[i]+(goals[i]>0?"\n"+Math.min(999,pct[i])+"%":"");
  col.addView(txt(dayLabel,8,MUTED,true),new LinearLayout.LayoutParams(-1,dp(30)));
  bars.addView(col,new LinearLayout.LayoutParams(0,dp(128),1));
        }
        panel.addView(bars,m(-1,dp(128),0,8,0,0));content.addView(panel,m(-1,-2,0,0,0,10));
    }
    private void addJeeMonthlySummary(boolean lectures){
        Calendar first=Calendar.getInstance();first.set(Calendar.DAY_OF_MONTH,1);first.set(Calendar.HOUR_OF_DAY,0);first.set(Calendar.MINUTE,0);first.set(Calendar.SECOND,0);first.set(Calendar.MILLISECOND,0);
        Calendar today=Calendar.getInstance();today.set(Calendar.HOUR_OF_DAY,0);today.set(Calendar.MINUTE,0);today.set(Calendar.SECOND,0);today.set(Calendar.MILLISECOND,0);
        long done=0,target=0;int days=0;
        for(Calendar day=(Calendar)first.clone();!day.after(today);day.add(Calendar.DAY_OF_YEAR,1)){
  String key=DailyData.key(day);int g=DailyData.targetForDate(this,key,lectures);
  if(g>0){target+=g;done+=DailyData.history(this,key,lectures);days++;}
        }
        int pct=target<=0?0:(int)Math.round(done*100.0/target);
        LinearLayout card=card();card.setPadding(dp(13),dp(12),dp(13),dp(12));
        card.addView(txt((lectures?"LECTURES":"QUESTIONS")+"  ·  THIS MONTH",9,MUTED,true));
        card.addView(txt(done+" / "+target+"  ·  "+pct+"%",18,WHITE,true),m(-1,-2,0,6,0,2));
        card.addView(txt("Across "+days+" days with saved targets",9,MUTED,false));
        content.addView(card,m(-1,-2,0,0,0,7));
    }
'''
s=s[:start]+replacement+s[end:]

# Put the YouTube Shorts switch directly on Blocks; no intermediate settings page.
old='''        addShortControlTile("YouTube Shorts","Only the Shorts feed · regular YouTube remains available","com.google.android.youtube","shorts");'''
new='''        addInlineShortToggle("YouTube Shorts","Block only the Shorts feed; regular YouTube videos remain available.","com.google.android.youtube","youtube_shorts_enabled");'''
if old not in s: raise SystemExit("YouTube Shorts tile anchor missing")
s=s.replace(old,new,1)
insert='''    private void addInlineShortToggle(String title,String detail,String pkg,String key){
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean installed=getPackageManager().getLaunchIntentForPackage(pkg)!=null;
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(13),dp(12),dp(12),dp(12));row.setBackground(bg(0xff211e29,16));
        ImageView icon=new ImageView(this);try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
        row.addView(icon,m(dp(38),dp(38),0,0,11,0));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt(title,13,WHITE,true));
        labels.addView(txt(detail,9,MUTED,false),m(-1,-2,0,3,0,3));
        labels.addView(txt(installed?"YOUTUBE INSTALLED":"YOUTUBE NOT INSTALLED",8,MUTED,true));
        row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch toggle=new android.widget.Switch(this);toggle.setChecked(prefs.getBoolean(key,false));
        toggle.setContentDescription("Block YouTube Shorts");
        toggle.setOnCheckedChangeListener((button,checked)->{
  if(!hasAccessibilityAccess()){
      button.setOnCheckedChangeListener(null);button.setChecked(prefs.getBoolean(key,false));
      button.setOnCheckedChangeListener((b,on)->{if(!hasAccessibilityAccess()){show("permissions");b.setChecked(false);return;}prefs.edit().putBoolean(key,on).apply();CadenceUiSounds.play(this,"save");});
      show("permissions");return;
  }
  prefs.edit().putBoolean(key,checked).apply();CadenceUiSounds.play(this,"save");
  android.widget.Toast.makeText(this,checked?"YouTube Shorts blocking enabled":"YouTube Shorts blocking disabled",android.widget.Toast.LENGTH_SHORT).show();
        });
        row.addView(toggle,m(dp(58),dp(44),4,0,0,0));content.addView(row,m(-1,-2,0,0,0,9));
    }

'''
anchor='''    private void renderShorts() {'''
if anchor not in s: raise SystemExit("Shorts helper insertion point missing")
s=s.replace(anchor,insert+anchor,1)

# Remove the audible swoosh: page changes now use a very short, quiet, soft tonal tap.
raw=root/"res/raw";raw.mkdir(parents=True,exist_ok=True)
rate=44100;seconds=0.145;frames=int(rate*seconds)
with wave.open(str(raw/"cadence_ui_page.wav"),"wb") as out:
    out.setnchannels(1);out.setsampwidth(2);out.setframerate(rate)
    data=bytearray()
    for i in range(frames):
        t=i/rate
        env=(1-math.exp(-t/0.002))*math.exp(-t/0.040)
        sample=(math.sin(2*math.pi*740*t)+0.22*math.sin(2*math.pi*1480*t))*env*0.12
        data.extend(struct.pack("<h",max(-32767,min(32767,int(sample*32767)))))
    out.writeframes(data)
ui=pkg/"CadenceUiSounds.java";u=ui.read_text(encoding="utf-8")
u=u.replace('("page".equals(event)?.82f:', '("page".equals(event)?.22f:',1)
if '("page".equals(event)?.22f:' not in u: raise SystemExit("Page sound gain patch failed")
ui.write_text(u,encoding="utf-8")

# Shorts feed detection: listen for content changes/clicks as well as selected-tab events.
old='''    private String matchingShortSurface(String pkg, AccessibilityEvent event) {
        android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        String label=null;
        if("com.google.android.youtube".equals(pkg) && p.getBoolean("youtube_shorts_enabled",false)) label="shorts";
        else if("com.instagram.android".equals(pkg) && p.getBoolean("instagram_reels_enabled",false)) label="reels";
        if(label==null)return null;
        // Do not infer the active feed from the whole window tree: YouTube can retain a
        // selected Shorts navigation node while a normal video is open. Only act on the
        // explicit accessibility selection event for the Shorts/Reels tab itself.
        if(event.getEventType()!=AccessibilityEvent.TYPE_VIEW_SELECTED)return null;
        AccessibilityNodeInfo source=event.getSource();
        if(source==null)return null;
        boolean selected=hasSelectedLabel(source,label,0,new int[]{0});
        source.recycle();
        return selected?label:null;
    }'''
new='''    private long lastShortsScanAt=0L;
    private String matchingShortSurface(String pkg, AccessibilityEvent event) {
        android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        if("com.google.android.youtube".equals(pkg) && p.getBoolean("youtube_shorts_enabled",false)) {
  int type=event.getEventType();
  if(type!=AccessibilityEvent.TYPE_VIEW_SELECTED && type!=AccessibilityEvent.TYPE_VIEW_CLICKED
          && type!=AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED
          && type!=AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED
          && type!=AccessibilityEvent.TYPE_VIEW_SCROLLED) return null;
  long now=System.currentTimeMillis();if(now-lastShortsScanAt<180L)return null;lastShortsScanAt=now;
  AccessibilityNodeInfo root=getRootInActiveWindow();
  if(root==null)return null;
  boolean active=isShortsFeedVisible(root,0,new int[]{0},new boolean[]{false},new boolean[]{false},new boolean[]{false},new boolean[]{false},new boolean[]{false});
  root.recycle();return active?"shorts":null;
        }
        if("com.instagram.android".equals(pkg) && p.getBoolean("instagram_reels_enabled",false)) {
  if(event.getEventType()!=AccessibilityEvent.TYPE_VIEW_SELECTED)return null;
  AccessibilityNodeInfo source=event.getSource();if(source==null)return null;
  boolean selected=hasSelectedLabel(source,"reels",0,new int[]{0});source.recycle();
  return selected?"reels":null;
        }
        return null;
    }
    private boolean isShortsFeedVisible(AccessibilityNodeInfo node,int depth,int[] visited,
  boolean[] shortsLabel,boolean[] remix,boolean[] like,boolean[] comments,boolean[] share) {
        if(node==null||depth>18||visited[0]>650)return false;visited[0]++;
        CharSequence tx=node.getText(),ds=node.getContentDescription();
        String text=(tx==null?"":tx.toString())+" "+(ds==null?"":ds.toString());
        String v=text.toLowerCase(java.util.Locale.ROOT).replace('_',' ');
        if(v.contains("shorts"))shortsLabel[0]=true;
        if(v.contains("remix")||v.contains("use this sound"))remix[0]=true;
        if(v.equals("like")||v.contains("like video"))like[0]=true;
        if(v.contains("comment"))comments[0]=true;
        if(v.equals("share")||v.contains("share video"))share[0]=true;
        boolean enough=shortsLabel[0]&&remix[0]&&((like[0]&&comments[0])||(like[0]&&share[0])||(comments[0]&&share[0]));
        if(enough)return true;
        for(int i=0;i<node.getChildCount();i++){
  AccessibilityNodeInfo child=node.getChild(i);
  if(child!=null){boolean found=isShortsFeedVisible(child,depth+1,visited,shortsLabel,remix,like,comments,share);child.recycle();if(found)return true;}
        }
        return false;
    }'''
if old not in a: raise SystemExit("Shorts detection method anchor missing")
a=a.replace(old,new,1)
service.write_text(a,encoding="utf-8")

# Subscribe to content changes so the feed can be recognized after navigation settles.
xml=Path("app/src/main/res/xml/cadence_accessibility_service.xml")
x=xml.read_text(encoding="utf-8")
x=x.replace('typeWindowStateChanged|typeWindowsChanged|typeViewClicked|typeViewSelected|typeViewScrolled',
            'typeWindowStateChanged|typeWindowContentChanged|typeWindowsChanged|typeViewClicked|typeViewSelected|typeViewScrolled')
if "typeWindowContentChanged" not in x: raise SystemExit("Accessibility event config update failed")
xml.write_text(x,encoding="utf-8")

# Increment the Android install version after all earlier build patches.
gradle=Path("app/build.gradle");g=gradle.read_text(encoding="utf-8")
g,n1=re.subn(r'versionCode\s+\d+','versionCode 22',g,count=1)
g,n2=re.subn(r"versionName\s+'[^']+'","versionName '1.21'",g,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not set Cadence 1.21 version")
gradle.write_text(g,encoding="utf-8")

checks=[
  'targetForDate(Context c,String date,boolean lectures)',
  'addJeeMonthlySummary(true)',
  'addInlineShortToggle("YouTube Shorts"',
  'youtube_shorts_enabled',
  'typeWindowContentChanged',
  'isShortsFeedVisible('
]
combined=activity.read_text()+store.read_text()+service.read_text()+xml.read_text()
missing=[x for x in checks if x not in combined]
if missing: raise SystemExit("Final repair verification failed: "+", ".join(missing))
print("Checklist daily-target history, weekly/monthly stats, inline Shorts switch, accessibility detection, quiet page sound and version 1.21 verified.")
