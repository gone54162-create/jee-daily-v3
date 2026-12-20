from pathlib import Path
import math, struct, wave

ROOT=Path(".")
PKG=ROOT/"app/src/main/java/com/jeedaily/v3"
RAW=ROOT/"app/src/main/res/raw"
RAW.mkdir(parents=True,exist_ok=True)

def write_chime(filename, f0, f1, seconds=0.34):
    rate=22050
    frames=int(rate*seconds)
    with wave.open(str(RAW/filename),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(rate)
        data=bytearray()
        for i in range(frames):
            t=i/rate
            fade=min(1.0,t/0.012,max(0.0,(seconds-t)/0.09))
            freq=f0+(f1-f0)*min(1.0,t/0.16)
            sample=math.sin(2*math.pi*freq*t)*math.exp(-5*t)*fade
            data.extend(struct.pack("<h",int(sample*4300)))
        out.writeframes(data)

write_chime("cadence_ui_select.wav",760,980,0.20)
write_chime("cadence_ui_start.wav",660,1046,0.42)
write_chime("cadence_ui_complete.wav",880,1175,0.50)

audio=PKG/"CadenceUiSounds.java"
audio.write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.media.AudioAttributes;
import android.media.SoundPool;

final class CadenceUiSounds {
    private static SoundPool pool;
    private static int selectId,startId,completeId;
    private static boolean ready;
    private static synchronized void init(Context context) {
        if(pool!=null)return;
        AudioAttributes attributes=new AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        pool=new SoundPool.Builder().setMaxStreams(2).setAudioAttributes(attributes).build();
        pool.setOnLoadCompleteListener((soundPool,sampleId,status)->{if(status==0)ready=true;});
        selectId=pool.load(context.getApplicationContext(),R.raw.cadence_ui_select,1);
        startId=pool.load(context.getApplicationContext(),R.raw.cadence_ui_start,1);
        completeId=pool.load(context.getApplicationContext(),R.raw.cadence_ui_complete,1);
    }
    static void play(Context context,String event) {
        init(context);
        if(!ready)return;
        int id="start".equals(event)?startId:("complete".equals(event)?completeId:selectId);
        if(id!=0)pool.play(id,0.34f,0.34f,1,0,1.0f);
    }
}
''',encoding="utf-8")

activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start);depth=0
    for i in range(brace,len(src)):
        if src[i]=="{":depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

screen=r'''    private String screenPeriodLabel(String period) {
        if("week".equals(period))return "THIS WEEK";
        if("month".equals(period))return "THIS MONTH";
        return "TODAY";
    }
    private long[] screenPeriodRange(String period) {
        Calendar start=Calendar.getInstance();
        start.set(Calendar.HOUR_OF_DAY,0);start.set(Calendar.MINUTE,0);start.set(Calendar.SECOND,0);start.set(Calendar.MILLISECOND,0);
        if("week".equals(period)) {
            int offset=(start.get(Calendar.DAY_OF_WEEK)+5)%7;
            start.add(Calendar.DAY_OF_YEAR,-offset);
        } else if("month".equals(period)) {
            start.set(Calendar.DAY_OF_MONTH,1);
        }
        return new long[]{start.getTimeInMillis(),System.currentTimeMillis()};
    }
    private String compactUsage(long ms) {
        long minutes=Math.max(0L,ms)/60000L;
        long hours=minutes/60L,mins=minutes%60L;
        if(hours>0&&mins>0)return hours+"h "+mins+"m";
        if(hours>0)return hours+"h";
        return mins+"m";
    }
    private void renderScreenTime() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Screen Time","Your device usage, broken down by app.");
        if(!hasUsageAccess()) {
            LinearLayout permission=card();permission.setBackground(bg(0xff30243d,20));
            permission.addView(txt("◷  USAGE ACCESS",10,0xffdfc4ff,true));
            permission.addView(txt("Connect Android usage data",18,WHITE,true),m(-1,-2,0,8,0,5));
            permission.addView(txt("Cadence needs Usage Access to read foreground time reported by Android. Your usage data stays on this device.",12,MUTED,false),m(-1,-2,0,0,0,12));
            Button grant=button("Open Usage Access settings  ↗");
            grant.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
            permission.addView(grant,m(-1,dp(52),0,0,0,0));content.addView(permission,m(-1,-2,0,8,0,12));
            content.addView(backButton("Back to Focus","focus"));return;
        }
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        String period=prefs.getString("screen_time_period","day");
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xff211b2b,18));
        String[] keys={"day","week","month"},labels={"Day","Week","Month"};
        TextView[] choices=new TextView[3];
        for(int i=0;i<3;i++){
            final String key=keys[i];TextView tab=txt(labels[i],12,period.equals(key)?WHITE:MUTED,true);
            tab.setGravity(Gravity.CENTER);tab.setBackground(bg(period.equals(key)?0xff654786:0x00211b2b,14));
            tabs.addView(tab,new LinearLayout.LayoutParams(0,dp(42),1));choices[i]=tab;
            tab.setOnClickListener(v->{prefs.edit().putString("screen_time_period",key).apply();CadenceUiSounds.play(this,"select");show("screen_time");});
        }
        content.addView(tabs,m(-1,-2,0,0,0,12));
        long[] range=screenPeriodRange(period);
        UsageStatsManager manager=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
        Map<String,UsageStats> stats;
        try{stats=manager.queryAndAggregateUsageStats(range[0],range[1]);}
        catch(Exception e){stats=new java.util.HashMap<>();}
        java.util.ArrayList<Map.Entry<String,UsageStats>> rows=new java.util.ArrayList<>(stats.entrySet());
        rows.removeIf(e->e.getKey().equals(getPackageName())||e.getValue()==null||e.getValue().getTotalTimeInForeground()<=0);
        rows.sort((a,b)->Long.compare(b.getValue().getTotalTimeInForeground(),a.getValue().getTotalTimeInForeground()));
        long total=0L;for(Map.Entry<String,UsageStats> e:rows)total+=e.getValue().getTotalTimeInForeground();
        Calendar today=Calendar.getInstance();
        String dateLine;
        if("day".equals(period))dateLine=new java.text.SimpleDateFormat("EEEE, d MMMM",java.util.Locale.getDefault()).format(today.getTime());
        else if("week".equals(period))dateLine="Monday – today";
        else dateLine=new java.text.SimpleDateFormat("MMMM yyyy",java.util.Locale.getDefault()).format(today.getTime());
        LinearLayout totalCard=card();totalCard.setPadding(dp(17),dp(16),dp(17),dp(16));
        totalCard.setBackground(bg(0xff30243d,20));
        LinearLayout totalTop=new LinearLayout(this);totalTop.setGravity(Gravity.CENTER_VERTICAL);
        totalTop.addView(txt("◷  "+screenPeriodLabel(period),10,0xffdfc4ff,true),new LinearLayout.LayoutParams(0,-2,1));
        totalTop.addView(txt(dateLine,10,MUTED,true));totalCard.addView(totalTop);
        totalCard.addView(txt(compactUsage(total),32,WHITE,true),m(-1,-2,0,9,0,2));
        totalCard.addView(txt("Combined app foreground time",11,MUTED,false),m(-1,-2,0,0,0,10));
        if(!rows.isEmpty()){
            Map.Entry<String,UsageStats> top=rows.get(0);
            String label=appLabel(top.getKey());
            totalCard.addView(txt("MOST USED  ·  "+label+"  ·  "+compactUsage(top.getValue().getTotalTimeInForeground()),11,0xffe7d5fa,true),m(-1,-2,0,3,0,0));
        }
        content.addView(totalCard,m(-1,-2,0,0,0,14));
        LinearLayout summary=new LinearLayout(this);summary.setOrientation(LinearLayout.HORIZONTAL);
        summary.addView(metricCard("APPS USED",String.valueOf(rows.size()),"with recorded activity"),new LinearLayout.LayoutParams(0,-2,1));
        View gap=new View(this);summary.addView(gap,new LinearLayout.LayoutParams(dp(8),1));
        summary.addView(metricCard("AVERAGE / APP",rows.isEmpty()?"0m":compactUsage(total/rows.size()),"in this period"),new LinearLayout.LayoutParams(0,-2,1));
        content.addView(summary,m(-1,-2,0,0,0,16));
        content.addView(section("TIME BY APP  ·  MOST USED FIRST"),m(-1,-2,0,0,0,9));
        android.content.pm.PackageManager pm=getPackageManager();
        int rank=0;
        for(Map.Entry<String,UsageStats> e:rows) {
            rank++;
            String pkg=e.getKey(),label=appLabel(pkg);
            long used=e.getValue().getTotalTimeInForeground();
            int percent=total<=0?0:(int)Math.min(100,(used*100L)/total);
            LinearLayout row=new LinearLayout(this);row.setOrientation(LinearLayout.VERTICAL);
            row.setPadding(dp(12),dp(11),dp(12),dp(11));row.setBackground(bg(0xff211e29,16));
            LinearLayout topRow=new LinearLayout(this);topRow.setGravity(Gravity.CENTER_VERTICAL);
            ImageView icon=new ImageView(this);
            try{icon.setImageDrawable(pm.getApplicationIcon(pkg));}catch(Exception ignored){}
            topRow.addView(icon,m(dp(38),dp(38),0,0,11,0));
            LinearLayout names=new LinearLayout(this);names.setOrientation(LinearLayout.VERTICAL);
            names.addView(txt(rank+".  "+label,13,WHITE,true));
            names.addView(txt(percent+"% of recorded app time",10,MUTED,false),m(-1,-2,0,3,0,0));
            topRow.addView(names,new LinearLayout.LayoutParams(0,-2,1));
            topRow.addView(txt(compactUsage(used),13,0xffd8b8f1,true));
            row.addView(topRow);
            android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
            bar.setMax(100);bar.setProgress(percent);
            if(Build.VERSION.SDK_INT>=21){bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffa77bd2));bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff39313f));}
            row.addView(bar,m(-1,dp(5),0,10,0,0));
            content.addView(row,m(-1,-2,0,0,0,7));
        }
        if(rows.isEmpty())content.addView(note("No app foreground activity was returned for this period. Try again after using your device."));
        content.addView(note("Data source: Android UsageStatsManager. Android may batch or delay usage updates; totals are foreground app time and can differ slightly from Digital Wellbeing."));
        Button refresh=button("↻  Refresh usage data");refresh.setOnClickListener(v->{CadenceUiSounds.play(this,"select");show("screen_time");});
        content.addView(refresh,m(-1,dp(50),0,12,0,10));
        content.addView(backButton("Back to Focus","focus"));
    }
    private String appLabel(String pkg) {
        try{return getPackageManager().getApplicationLabel(getPackageManager().getApplicationInfo(pkg,0)).toString();}
        catch(Exception e){return pkg;}
    }
    private LinearLayout metricCard(String label,String value,String hint) {
        LinearLayout c=card();c.setPadding(dp(12),dp(12),dp(12),dp(12));
        c.addView(txt(label,9,MUTED,true));c.addView(txt(value,19,WHITE,true),m(-1,-2,0,5,0,2));
        c.addView(txt(hint,9,MUTED,false));return c;
    }'''
s=replace_method(s,"    private void renderScreenTime() {",screen)
s=replace_method(s,"    private String formatDuration(long ms) {",'''    private String formatDuration(long ms) {
        long minutes=Math.max(0L,ms)/60000L;
        long hours=minutes/60L,mins=minutes%60L;
        if(hours>0&&mins>0)return hours+"h "+mins+"m";
        if(hours>0)return hours+"h";
        return mins+"m";
    }''')

modal=r'''    private String durationLabel(int minutes) {
        if(minutes<60)return minutes+"m";
        int hours=minutes/60,mins=minutes%60;
        return mins==0?hours+"h":hours+"h "+mins+"m";
    }
    private void showSessionSheet() {
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(15),dp(18),dp(20));panel.setBackground(bg(0xff211b2b,28));
        panel.setElevation(dp(18));
        TextView handle=txt("━━━━",12,0xff8f7e9f,true);handle.setGravity(Gravity.CENTER);
        panel.addView(handle,m(-1,dp(18),0,0,0,10));
        panel.addView(txt("Choose your rhythm",23,WHITE,true),m(-1,-2,0,0,0,4));
        panel.addView(txt("A session style for the work ahead.",12,MUTED,false),m(-1,-2,0,0,0,14));
        final int[] mode={0},focus={25},rest={5},duration={60};
        String[] names={"Pomodoro","Timer","Stopwatch"};
        String[] symbols={"◷","⌛","∞"};
        String[] hints={"Focus + break cycles","Set an end time","Count up freely"};
        LinearLayout modeRow=new LinearLayout(this);modeRow.setOrientation(LinearLayout.HORIZONTAL);
        TextView[] modeCards=new TextView[3];
        final Runnable[] refresh={null};
        for(int i=0;i<3;i++){
            final int ix=i;LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
            tile.setGravity(Gravity.CENTER);tile.setPadding(dp(5),dp(11),dp(5),dp(11));
            TextView symbol=txt(symbols[i],25,0xffe4c9ff,true);symbol.setGravity(Gravity.CENTER);tile.addView(symbol);
            TextView title=txt(names[i],11,WHITE,true);title.setGravity(Gravity.CENTER);tile.addView(title,m(-1,-2,0,5,0,2));
            TextView hint=txt(hints[i],8,MUTED,false);hint.setGravity(Gravity.CENTER);tile.addView(hint,m(-1,-2,0,1,0,0));
            modeCards[i]=title;
            tile.setOnClickListener(v->{mode[0]=ix;CadenceUiSounds.play(this,"select");refresh[0].run();});
            modeRow.addView(tile,new LinearLayout.LayoutParams(0,dp(100),1));
            if(i<2)modeRow.addView(new View(this),new LinearLayout.LayoutParams(dp(7),1));
        }
        panel.addView(modeRow,m(-1,-2,0,0,0,14));
        LinearLayout options=new LinearLayout(this);options.setOrientation(LinearLayout.VERTICAL);
        panel.addView(options,m(-1,-2,0,0,0,6));
        refresh[0]=()->{
            for(int j=0;j<3;j++){
                View tile=modeRow.getChildAt(j*2);
                boolean selected=j==mode[0];
                tile.setBackground(bg(selected?0xff654786:0xff302a38,18));
                modeCards[j].setTextColor(selected?0xffffffff:0xffd1c7d9);
            }
            options.removeAllViews();
            if(mode[0]==0){
                TextView f=optionRow("Focus block","✦  "+durationLabel(focus[0]));
                f.setOnClickListener(v->{CadenceUiSounds.play(this,"select");pickMinutes("Focus duration",focus[0],n->{focus[0]=n;refresh[0].run();});});
                TextView b=optionRow("Break","☾  "+(rest[0]==0?"Off":durationLabel(rest[0])));
                b.setOnClickListener(v->{CadenceUiSounds.play(this,"select");new android.app.AlertDialog.Builder(this).setTitle("Break duration").setItems(new String[]{"No break","5m","10m","15m","20m"},(d,w)->{rest[0]=new int[]{0,5,10,15,20}[w];refresh[0].run();}).show();});
                options.addView(f,m(-1,dp(58),0,0,0,7));options.addView(b,m(-1,dp(58),0,0,0,8));
                options.addView(txt("↳  Focus ends automatically, then your break begins.",10,0xffb8a9c9,false),m(-1,-2,0,2,0,0));
            } else if(mode[0]==1){
                TextView d=optionRow("Countdown","⌛  "+durationLabel(duration[0]));
                d.setOnClickListener(v->{CadenceUiSounds.play(this,"select");pickMinutes("Timer duration",duration[0],n->{duration[0]=n;refresh[0].run();});});
                options.addView(d,m(-1,dp(58),0,0,0,8));
                options.addView(txt("↳  The session finishes when the countdown reaches zero.",10,0xffb8a9c9,false));
            } else {
                LinearLayout info=card();info.setBackground(bg(0xff302a38,16));
                info.addView(txt("∞  OPEN-ENDED SESSION",10,0xffdfc4ff,true));
                info.addView(txt("Counts upward until you choose to end it. No duration required.",11,MUTED,false),m(-1,-2,0,6,0,0));
                options.addView(info,m(-1,-2,0,0,0,0));
            }
        };
        refresh[0].run();
        Button go=button("Start Focus  ↗");panel.addView(go,m(-1,dp(56),0,15,0,0));
        go.setOnClickListener(v->{
            if(!hasAccessibilityAccess()){dialog.dismiss();show("permissions");return;}
            if(CadenceEnforcement.selectedPackages(this).isEmpty()){dialog.dismiss();show("apps");return;}
            if(mode[0]==0)CadenceStore.startPomodoro(this,focus[0],rest[0]);
            else if(mode[0]==1)CadenceStore.startFocus(this,duration[0]);
            else CadenceStore.startStopwatch(this);
            dialog.dismiss();CadenceUiSounds.play(this,"start");show("active_focus");
        });
        dialog.setContentView(panel);
        android.view.Window w=dialog.getWindow();
        if(w!=null){
            w.setBackgroundDrawableResource(android.R.color.transparent);
            w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(24),-2);
            w.setGravity(Gravity.BOTTOM);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);
            android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.72f;lp.y=dp(12);w.setAttributes(lp);
        }
        dialog.show();
        if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(24),-2);
        panel.setAlpha(0f);panel.setTranslationY(dp(28));
        panel.animate().alpha(1f).translationY(0f).setDuration(240).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
s=replace_method(s,"    private void showSessionSheet() {",modal)

# Separate the active Focus background and soundscape destinations.
active_old = '        content.addView(navCard("Sound & background","Adjust your focus environment",()->show("focus_environment")),m(-1,-2,0,dp(12),0,8));'
active_new = '''        android.content.SharedPreferences envPrefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        LinearLayout envRow=new LinearLayout(this);envRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout backgroundCard=card();backgroundCard.setPadding(dp(12),dp(12),dp(12),dp(12));backgroundCard.setBackground(bg(0xff3b2b52,18));
        backgroundCard.addView(txt("✦  BACKGROUND",9,0xffe5caff,true));
        backgroundCard.addView(txt("Choose a scene",13,WHITE,true),m(-1,-2,0,7,0,3));
        backgroundCard.addView(txt("Colour · wallpaper",9,0xffc5b4d9,false));
        backgroundCard.setOnClickListener(v->{CadenceUiSounds.play(this,"select");envPrefs.edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        LinearLayout soundCard=card();soundCard.setPadding(dp(12),dp(12),dp(12),dp(12));soundCard.setBackground(bg(0xff302b48,18));
        soundCard.addView(txt("♫  SOUNDSCAPE",9,0xffd8c5ff,true));
        soundCard.addView(txt("Choose ambience",13,WHITE,true),m(-1,-2,0,7,0,3));
        soundCard.addView(txt("Audio · volume",9,0xffc5b4d9,false));
        soundCard.setOnClickListener(v->{CadenceUiSounds.play(this,"select");envPrefs.edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        envRow.addView(backgroundCard,new LinearLayout.LayoutParams(0,dp(104),1));
        envRow.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
        envRow.addView(soundCard,new LinearLayout.LayoutParams(0,dp(104),1));
        content.addView(envRow,m(-1,-2,0,dp(12),0,8));'''
if active_old not in s: raise RuntimeError("Active Focus environment card anchor not found")
s=s.replace(active_old,active_new,1)
pref_old = '        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);\n        content.addView(txt("CADENCE  /  FOCUS ENVIRONMENT",10,GREEN,true),m(-1,-2,0,0,0,8));'
pref_new = '        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);\n        String envSection=prefs.getString("focus_environment_section","all");\n        content.addView(txt("CADENCE  /  FOCUS ENVIRONMENT",10,GREEN,true),m(-1,-2,0,0,0,8));'
if pref_old not in s: raise RuntimeError("Environment preferences anchor not found")
s=s.replace(pref_old,pref_new,1)
bg_mark = '        content.addView(section("01  ·  BACKGROUND SCENES"),m(-1,-2,0,0,0,8));'
sound_mark = '        content.addView(section("02  ·  SOUND & AMBIENCE"),m(-1,-2,0,0,0,8));'
back_mark = '        content.addView(backButton(inSession?"Return to active Focus":"Back to Focus",inSession?"active_focus":"focus"),m(-1,dp(50),0,0,0,0));'
if bg_mark not in s or sound_mark not in s or back_mark not in s: raise RuntimeError("Environment section markers missing")
s=s.replace(bg_mark,'        if(!"sound".equals(envSection)) {\n'+bg_mark,1)
s=s.replace(sound_mark,'        }\n        if(!"background".equals(envSection)) {\n'+sound_mark,1)
s=s.replace(back_mark,'        }\n'+back_mark,1)

# UI feedback when choosing an environment tile or a sound.
if "CadenceUiSounds.play(this,\"select\");animateEnvironmentChoice" not in s:
    s=s.replace("animateEnvironmentChoice(tile,()->{","CadenceUiSounds.play(this,\"select\");animateEnvironmentChoice(tile,()->{")

# The home Screen Time preview uses a human-readable duration rather than decimal hours.
s=s.replace('String.format(java.util.Locale.ROOT,"%.1f h",usageMinutes()/60.0)','compactUsage(usageMinutes()*60000L)')

activity.write_text(s,encoding="utf-8")

# Make launcher-visible apps discoverable to PackageManager for labels/icons in Screen Time.
manifest=ROOT/"app/src/main/AndroidManifest.xml"
if manifest.exists():
    import xml.etree.ElementTree as ET
    android="{http://schemas.android.com/apk/res/android}"
    ET.register_namespace("android",android[1:-1])
    tree=ET.parse(manifest);root=tree.getroot()
    queries=root.find("queries")
    if queries is None:queries=ET.Element("queries");root.insert(0,queries)
    intent=ET.SubElement(queries,"intent")
    ET.SubElement(intent,"action",{android+"name":"android.intent.action.MAIN"})
    ET.SubElement(intent,"category",{android+"name":"android.intent.category.LAUNCHER"})
    tree.write(manifest,encoding="utf-8",xml_declaration=True)

print("Cadence polish + usage analytics applied: floating session selector, readable durations, subtle UI chimes, and daily/weekly/monthly per-app usage.")
