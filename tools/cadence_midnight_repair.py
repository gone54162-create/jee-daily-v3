from pathlib import Path
import math, random, struct, wave, xml.etree.ElementTree as ET

ROOT=Path(".")
PKG=ROOT/"app/src/main/java/com/jeedaily/v3"
RAW=ROOT/"app/src/main/res/raw"
RAW.mkdir(parents=True,exist_ok=True)

# Generate genuinely softer, non-impulsive ambience. Rain is a quiet filtered
# bed with sparse, rounded droplets rather than white-noise bursts.
def write_ambience(name,kind):
    rate=22050
    seconds=12
    count=rate*seconds
    rng=random.Random({"rain":412,"white":733,"brown":991}[kind])
    white=[rng.uniform(-1,1) for _ in range(count)]
    data=[0.0]*count
    if kind=="rain":
        low=0.0
        mid=0.0
        for i,x in enumerate(white):
            low=0.998*low+0.002*x
            mid=0.94*mid+0.06*x
            # Soft distant rainfall: no sharp broadband transients.
            data[i]=(0.68*mid+0.32*(x-mid))*0.035 + low*0.045
        # Small, rounded droplets with varied pitch and decay.
        for start in range(0,count,1):
            if rng.random()<0.00042:
                length=rng.randint(700,1800)
                freq=rng.uniform(900,2300)
                amp=rng.uniform(0.008,0.022)
                for j in range(min(length,count-start)):
                    t=j/rate
                    env=(1-math.exp(-j/18.0))*math.exp(-t*13.0)
                    data[start+j]+=amp*env*math.sin(2*math.pi*freq*t)
        target=0.075
    elif kind=="white":
        # White noise is intentionally quiet and slightly softened.
        prev=0.0
        for i,x in enumerate(white):
            prev=0.72*prev+0.28*x
            data[i]=prev*0.035
        target=0.055
    else:
        brown=0.0
        for i,x in enumerate(white):
            brown=0.997*brown+0.003*x
            data[i]=brown*0.085
        target=0.065
    peak=max(max(abs(x) for x in data),1e-9)
    scale=target/peak
    data=[max(-0.18,min(0.18,x*scale)) for x in data]
    # Crossfade the loop tail into the head to prevent a click or abrupt reset.
    fade=int(rate*0.7)
    original=data[:]
    for j in range(fade):
        t=j/(fade-1)
        a=math.cos(t*math.pi/2)
        b=math.sin(t*math.pi/2)
        idx=count-fade+j
        data[idx]=original[idx]*a+original[j]*b
        data[j]=original[j]*(1-t)+data[idx]*t*0.18
    with wave.open(str(RAW/f"cadence_{name}.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate)
        f.writeframes(b"".join(struct.pack("<h",int(x*32767)) for x in data))

for n,k in [("rain","rain"),("white","white"),("brown","brown")]:
    write_ambience(n,k)

activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")
def replace_method(src,signature,replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start);depth=0
    for i in range(brace,len(src)):
        if src[i]=="{":depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

focus=r'''    private void renderFocus() {
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        LinearLayout mast=new LinearLayout(this);mast.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout wordmark=new LinearLayout(this);wordmark.setOrientation(LinearLayout.VERTICAL);
        wordmark.addView(txt("CADENCE",11,0xffc4b1d8,true));
        wordmark.addView(txt("STUDY, WITH INTENTION",9,MUTED,true),m(-1,-2,0,3,0,0));
        mast.addView(wordmark,new LinearLayout.LayoutParams(0,-2,1));
        String date=new java.text.SimpleDateFormat("EEE  ·  d MMM",java.util.Locale.getDefault()).format(new java.util.Date());
        mast.addView(txt(date.toUpperCase(java.util.Locale.ROOT),10,MUTED,true));
        content.addView(mast,m(-1,-2,0,0,0,24));
        content.addView(txt("Make room for focus.",29,WHITE,true));
        content.addView(txt("One session at a time. Keep your rhythm.",13,MUTED,false),m(-1,-2,0,5,0,18));

        long done=CadenceStore.currentFocusMs(this);
        long goal=6L*60L*60L*1000L;
        float progress=Math.min(1f,done/(float)goal);
        LinearLayout hero=card();hero.setPadding(dp(18),dp(18),dp(18),dp(18));
        hero.setBackground(bg(0xff26222d,22));
        LinearLayout heroHead=new LinearLayout(this);heroHead.setGravity(Gravity.CENTER_VERTICAL);
        heroHead.addView(txt("DAILY FOCUS",10,0xffc7b6d9,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView goalTag=txt("GOAL  /  6H",9,0xffd9c9e7,true);
        goalTag.setPadding(dp(9),dp(6),dp(9),dp(6));goalTag.setBackground(bg(0xff393141,20));
        heroHead.addView(goalTag);hero.addView(heroHead);
        android.widget.FrameLayout gauge=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);ring.setProgress(progress);
        gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(174),dp(174),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.addView(txt("FOCUS TIME",9,MUTED,true));
        TextView value=txt(formatDuration(done),29,WHITE,true);value.setGravity(Gravity.CENTER);
        centre.addView(value,m(-1,-2,0,5,0,3));
        centre.addView(txt("TODAY",9,MUTED,true));
        gauge.addView(centre,new android.widget.FrameLayout.LayoutParams(-1,-1));
        hero.addView(gauge,m(-1,dp(190),0,3,0,0));
        LinearLayout progressMeta=new LinearLayout(this);progressMeta.setGravity(Gravity.CENTER_VERTICAL);
        progressMeta.addView(txt("DAILY TARGET",9,MUTED,true),new LinearLayout.LayoutParams(0,-2,1));
        progressMeta.addView(txt(Math.round(progress*100)+"%",11,WHITE,true));hero.addView(progressMeta);
        android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        bar.setMax(1000);bar.setProgress((int)(progress*1000));
        if(Build.VERSION.SDK_INT>=21){bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffb8a2d2));bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff403847));}
        hero.addView(bar,m(-1,dp(5),0,9,0,7));
        long left=Math.max(0L,goal-done);
        hero.addView(txt(left==0?"Daily target reached.":formatDuration(left)+" left in your daily target.",11,MUTED,false));
        content.addView(hero,m(-1,-2,0,0,0,14));

        LinearLayout quick=new LinearLayout(this);quick.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout session=card();session.setPadding(dp(13),dp(14),dp(13),dp(14));session.setBackground(bg(0xff211f27,18));
        session.addView(txt("SESSION",9,MUTED,true));
        session.addView(txt(CadenceStore.sessionRunning(this)?"IN PROGRESS":"READY WHEN YOU ARE",11,WHITE,true),m(-1,-2,0,8,0,3));
        session.addView(txt(CadenceStore.sessionRunning(this)?"Return to your timer":"Pomodoro · Timer · Stopwatch",9,MUTED,false));
        session.setOnClickListener(v->{if(CadenceStore.sessionRunning(this))show("active_focus");else showSessionSheet();});
        LinearLayout schedule=card();schedule.setPadding(dp(13),dp(14),dp(13),dp(14));schedule.setBackground(bg(0xff211f27,18));
        schedule.addView(txt("YOUR ROUTINE",9,MUTED,true));
        schedule.addView(txt("Schedules",15,WHITE,true),m(-1,-2,0,8,0,3));
        schedule.addView(txt("Plan your study blocks",9,MUTED,false));
        schedule.setOnClickListener(v->show("schedule"));
        quick.addView(session,new LinearLayout.LayoutParams(0,-2,1));
        quick.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
        quick.addView(schedule,new LinearLayout.LayoutParams(0,-2,1));
        content.addView(quick,m(-1,-2,0,0,0,14));

        LinearLayout usage=card();usage.setOrientation(LinearLayout.HORIZONTAL);usage.setGravity(Gravity.CENTER_VERTICAL);
        usage.setPadding(dp(15),dp(14),dp(15),dp(14));usage.setBackground(bg(0xff24212a,18));
        LinearLayout usageText=new LinearLayout(this);usageText.setOrientation(LinearLayout.VERTICAL);
        usageText.addView(txt("DEVICE USAGE",9,MUTED,true));
        usageText.addView(txt(hasUsageAccess()?compactUsage(usageMinutes()*60000L):"Connect Usage Access",17,WHITE,true),m(-1,-2,0,5,0,3));
        usageText.addView(txt("See your app-by-app breakdown",10,MUTED,false));
        usage.addView(usageText,new LinearLayout.LayoutParams(0,-2,1));
        usage.addView(txt("↗",20,0xffc6b1dd,true));
        usage.setOnClickListener(v->show("screen_time"));
        content.addView(usage,m(-1,-2,0,0,0,14));

        LinearLayout startPanel=card();startPanel.setPadding(dp(15),dp(15),dp(15),dp(15));
        startPanel.setBackground(bg(0xff2a2631,18));
        startPanel.addView(txt("READY TO BEGIN?",9,0xffc9b9dc,true));
        startPanel.addView(txt("Put the phone aside. Give one task your full attention.",12,MUTED,false),m(-1,-2,0,5,0,12));
        Button start=button(CadenceStore.sessionRunning(this)?"Return to active Focus":"Start a focus session");
        start.setTextSize(15);startPanel.addView(start,m(-1,dp(54),0,0,0,0));
        start.setOnClickListener(v->{if(CadenceStore.sessionRunning(this))show("active_focus");else showSessionSheet();});
        content.addView(startPanel,m(-1,-2,0,0,0,12));
    }'''
s=replace_method(s,"    private void renderFocus() {",focus)

screen=r'''    private void renderScreenTime() {
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        header("Screen Time","A clearer view of where your device time goes.");
        if(!hasUsageAccess()) {
            LinearLayout permission=card();permission.setBackground(bg(0xff26222d,20));
            permission.addView(txt("ANDROID PERMISSION",9,0xffc8b5dd,true));
            permission.addView(txt("Connect Usage Access",19,WHITE,true),m(-1,-2,0,9,0,6));
            permission.addView(txt("Android keeps this data behind a special permission. Allow Cadence in Usage Access settings, then return here.",12,MUTED,false),m(-1,-2,0,0,0,14));
            Button grant=button("Open Usage Access settings");
            grant.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
            permission.addView(grant,m(-1,dp(52),0,0,0,0));content.addView(permission,m(-1,-2,0,0,0,12));
            content.addView(backButton("Back to Focus","focus"));return;
        }
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        String period=prefs.getString("screen_time_period","day");
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xff24212a,16));
        String[] keys={"day","week","month"},labels={"Day","Week","Month"};
        for(int i=0;i<3;i++){
            final String key=keys[i];TextView tab=txt(labels[i],12,period.equals(key)?WHITE:MUTED,true);
            tab.setGravity(Gravity.CENTER);tab.setBackground(bg(period.equals(key)?0xff51445e:0x0024212a,12));
            tabs.addView(tab,new LinearLayout.LayoutParams(0,dp(42),1));
            tab.setOnClickListener(v->{prefs.edit().putString("screen_time_period",key).apply();show("screen_time");});
        }
        content.addView(tabs,m(-1,-2,0,0,0,14));
        Calendar start=Calendar.getInstance();start.set(Calendar.HOUR_OF_DAY,0);start.set(Calendar.MINUTE,0);start.set(Calendar.SECOND,0);start.set(Calendar.MILLISECOND,0);
        if("week".equals(period)){int offset=(start.get(Calendar.DAY_OF_WEEK)+5)%7;start.add(Calendar.DAY_OF_YEAR,-offset);}
        else if("month".equals(period))start.set(Calendar.DAY_OF_MONTH,1);
        long from=start.getTimeInMillis(),to=System.currentTimeMillis();
        UsageStatsManager manager=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
        java.util.HashMap<String,Long> totals=new java.util.HashMap<>();
        try {
            java.util.List<UsageStats> chunks=manager.queryUsageStats(UsageStatsManager.INTERVAL_DAILY,from,to);
            if(chunks!=null)for(UsageStats u:chunks){
                if(u==null)continue;
                long time=u.getTotalTimeInForeground();
                if(time>0)totals.put(u.getPackageName(),totals.getOrDefault(u.getPackageName(),0L)+time);
            }
        } catch(Exception ignored) {}
        // Fallback for devices that return no daily buckets for the selected range.
        if(totals.isEmpty())try{
            Map<String,UsageStats> fallback=manager.queryAndAggregateUsageStats(from,to);
            if(fallback!=null)for(Map.Entry<String,UsageStats> e:fallback.entrySet())
                if(e.getValue()!=null&&e.getValue().getTotalTimeInForeground()>0)
                    totals.put(e.getKey(),e.getValue().getTotalTimeInForeground());
        }catch(Exception ignored){}
        totals.remove(getPackageName());
        java.util.ArrayList<Map.Entry<String,Long>> rows=new java.util.ArrayList<>(totals.entrySet());
        rows.sort((a,b)->Long.compare(b.getValue(),a.getValue()));
        long total=0;for(Map.Entry<String,Long> e:rows)total+=e.getValue();
        String dateLabel="TODAY";
        if("week".equals(period))dateLabel="THIS WEEK";
        if("month".equals(period))dateLabel="THIS MONTH";
        LinearLayout totalCard=card();totalCard.setPadding(dp(17),dp(17),dp(17),dp(17));totalCard.setBackground(bg(0xff28242f,20));
        totalCard.addView(txt(dateLabel+"  /  APP FOREGROUND TIME",9,0xffc6b5d9,true));
        totalCard.addView(txt(compactUsage(total),34,WHITE,true),m(-1,-2,0,9,0,3));
        totalCard.addView(txt("Combined time across apps Android reported.",11,MUTED,false));
        if(!rows.isEmpty())totalCard.addView(txt("MOST USED  ·  "+appLabel(rows.get(0).getKey()),10,0xffd7c7e7,true),m(-1,-2,0,12,0,0));
        content.addView(totalCard,m(-1,-2,0,0,0,14));

        LinearLayout metrics=new LinearLayout(this);metrics.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout appCount=metricCard("APPS USED",String.valueOf(rows.size()),"in this period");
        LinearLayout average=metricCard("AVERAGE / APP",rows.isEmpty()?"0m":compactUsage(total/rows.size()),"in this period");
        metrics.addView(appCount,new LinearLayout.LayoutParams(0,-2,1));
        metrics.addView(new View(this),new LinearLayout.LayoutParams(dp(8),1));
        metrics.addView(average,new LinearLayout.LayoutParams(0,-2,1));
        content.addView(metrics,m(-1,-2,0,0,0,16));
        content.addView(section("APP BREAKDOWN"),m(-1,-2,0,0,0,9));
        android.content.pm.PackageManager pm=getPackageManager();
        int rank=0;
        for(Map.Entry<String,Long> e:rows){
            rank++;String pkg=e.getKey();long used=e.getValue();
            int percent=total==0?0:(int)Math.min(100,used*100/total);
            LinearLayout row=card();row.setPadding(dp(12),dp(11),dp(12),dp(11));row.setBackground(bg(0xff211f27,16));
            LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
            ImageView icon=new ImageView(this);
            try{icon.setImageDrawable(pm.getApplicationIcon(pkg));}catch(Exception ignored){}
            top.addView(icon,m(dp(36),dp(36),0,0,11,0));
            LinearLayout names=new LinearLayout(this);names.setOrientation(LinearLayout.VERTICAL);
            names.addView(txt(rank+".  "+appLabel(pkg),13,WHITE,true));
            names.addView(txt(percent+"% of recorded app time",10,MUTED,false),m(-1,-2,0,3,0,0));
            top.addView(names,new LinearLayout.LayoutParams(0,-2,1));
            top.addView(txt(compactUsage(used),13,0xffd0bde4,true));
            row.addView(top);
            android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
            bar.setMax(100);bar.setProgress(percent);
            if(Build.VERSION.SDK_INT>=21){bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffad97c9));bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff3c3642));}
            row.addView(bar,m(-1,dp(5),0,9,0,0));
            content.addView(row,m(-1,-2,0,0,0,7));
        }
        if(rows.isEmpty())content.addView(note("Android returned no app activity for this period. Check that Usage Access is enabled for Cadence, then refresh after using a few apps."));
        content.addView(note("Usage is provided by Android and may be delayed or grouped by the system. It measures foreground time, not every background process."));
        Button refresh=button("Refresh usage data");refresh.setOnClickListener(v->show("screen_time"));
        content.addView(refresh,m(-1,dp(50),0,10,0,10));
        content.addView(backButton("Back to Focus","focus"));
    }
    private String appLabel(String pkg) {
        try{return getPackageManager().getApplicationLabel(getPackageManager().getApplicationInfo(pkg,0)).toString();}
        catch(Exception e){return pkg;}
    }
    private String compactUsage(long ms) {
        long mins=Math.max(0,ms)/60000L,hrs=mins/60L,rem=mins%60L;
        if(hrs>0&&rem>0)return hrs+"h "+rem+"m";
        if(hrs>0)return hrs+"h";
        return rem+"m";
    }
    private LinearLayout metricCard(String label,String value,String hint) {
        LinearLayout c=card();c.setPadding(dp(12),dp(12),dp(12),dp(12));
        c.addView(txt(label,9,MUTED,true));c.addView(txt(value,19,WHITE,true),m(-1,-2,0,5,0,2));
        c.addView(txt(hint,9,MUTED,false));return c;
    }'''
s=replace_method(s,"    private void renderScreenTime() {",screen)

# Global surfaces and navigation now use one restrained, consistent visual language.
s=s.replace('private static final int BG=Color.rgb(8,9,10), PANEL=Color.rgb(25,26,27),\n        PANEL2=Color.rgb(34,35,36), WHITE=Color.rgb(245,245,245),\n        MUTED=Color.rgb(151,153,153), GREEN=Color.rgb(167,139,250);',
'''private static final int BG=Color.rgb(13,12,16), PANEL=Color.rgb(31,29,36),
        PANEL2=Color.rgb(42,39,48), WHITE=Color.rgb(244,241,247),
        MUTED=Color.rgb(165,158,174), GREEN=Color.rgb(190,169,216);''')
s=s.replace('private LinearLayout card() { LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(17),dp(17),dp(17),dp(17));c.setBackground(bg(PANEL,18));return c; }',
'''private LinearLayout card() { LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(17),dp(17),dp(17),dp(17));c.setBackground(bg(PANEL,20));return c; }''')
s=s.replace('private Button button(String s) { Button b=new Button(this);b.setText(s);b.setTextSize(14);b.setTextColor(Color.rgb(12,20,10));b.setAllCaps(false);b.setTypeface(Typeface.DEFAULT,Typeface.BOLD);b.setBackground(bg(GREEN,30));return b; }',
'''private Button button(String s) { Button b=new Button(this);b.setText(s);b.setTextSize(14);b.setTextColor(Color.rgb(28,23,34));b.setAllCaps(false);b.setTypeface(Typeface.DEFAULT,Typeface.BOLD);b.setBackground(bg(GREEN,16));return b; }''')
s=s.replace('nav.setPadding(dp(10),dp(8),dp(10),dp(12)); nav.setBackgroundColor(Color.BLACK);',
'''nav.setPadding(dp(10),dp(8),dp(10),dp(12)); nav.setBackgroundColor(0xff17151b);''')
s=s.replace('TextView t=txt(label,13,page.equals(dest)?GREEN:MUTED,true);t.setGravity(Gravity.CENTER);\n        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-1,1);nav.addView(t,p);t.setOnClickListener(v->show(dest));',
'''TextView t=txt(label,12,page.equals(dest)?WHITE:MUTED,true);t.setGravity(Gravity.CENTER);
        if(page.equals(dest))t.setBackground(bg(0xff37303f,14));
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-1,1);p.setMargins(dp(3),0,dp(3),0);nav.addView(t,p);t.setOnClickListener(v->show(dest));''')

activity.write_text(s,encoding="utf-8")

# Make launchable apps visible to PackageManager so Screen Time can resolve labels/icons.
manifest=ROOT/"app/src/main/AndroidManifest.xml"
tree=ET.parse(manifest);root=tree.getroot()
android="{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android",android[1:-1])
queries=root.find("queries")
if queries is None:
    queries=ET.Element("queries");root.insert(0,queries)
already=False
for intent in queries.findall("intent"):
    action=intent.find("action");category=intent.find("category")
    if action is not None and category is not None and action.get(android+"name")=="android.intent.action.MAIN" and category.get(android+"name")=="android.intent.category.LAUNCHER":
        already=True
if not already:
    intent=ET.SubElement(queries,"intent")
    ET.SubElement(intent,"action",{android+"name":"android.intent.action.MAIN"})
    ET.SubElement(intent,"category",{android+"name":"android.intent.category.LAUNCHER"})
tree.write(manifest,encoding="utf-8",xml_declaration=True)

# Reduce the saved default ambience level, including the playback fallback.
env=PKG/"CadenceFocusAudio.java"
if env.exists():
    audio=env.read_text(encoding="utf-8")
    audio=audio.replace("private static float volume=0.70f;","private static float volume=0.32f;")
    env.write_text(audio,encoding="utf-8")
activity_text=activity.read_text(encoding="utf-8")
activity_text=activity_text.replace('getInt("focus_sound_volume",70)','getInt("focus_sound_volume",32)')
activity.write_text(activity_text,encoding="utf-8")
print("Midnight Atelier repair applied: real Focus/Screen Time redesign, usage query fallback, package visibility, and soft loop-safe ambience.")
