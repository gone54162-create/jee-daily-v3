from pathlib import Path
import re, urllib.request
from html.parser import HTMLParser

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
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

class AudioSourceParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls=[]
    def handle_starttag(self,tag,attrs):
        keys=("src","data-src","href") if tag in ("audio","source","a") else ("src","data-src")
        for key,value in attrs:
            if key in keys and value:
                clean=value.split("?",1)[0].lower()
                if clean.endswith((".mp3",".wav",".ogg")):
                    self.urls.append(value)

def download_sound_page(page_url,filename):
    req=urllib.request.Request(page_url,headers={"User-Agent":"Mozilla/5.0 CadenceAndroidBuild/1.0"})
    with urllib.request.urlopen(req,timeout=60) as response:
        page=response.read().decode("utf-8","replace")
    parser=AudioSourceParser()
    parser.feed(page)
    if not parser.urls:
        raise RuntimeError("Could not locate original ambience audio on "+page_url)
    media=parser.urls[0]
    if media.startswith("//"): media="https:"+media
    elif media.startswith("/"): media="https://bigsoundbank.com"+media
    elif not media.startswith("http"): media="https://bigsoundbank.com/"+media
    audio_req=urllib.request.Request(media,headers={"User-Agent":"Mozilla/5.0 CadenceAndroidBuild/1.0","Referer":page_url})
    with urllib.request.urlopen(audio_req,timeout=90) as response:
        data=response.read()
    if len(data)<50000:
        raise RuntimeError("Original ambience recording is unexpectedly small: "+filename)
    (RAW/filename).write_bytes(data)
    print("Downloaded real environmental recording",filename,len(data),media)

for stem in ("cadence_rain_ambience","cadence_wind_ambience"):
    for ext in (".wav",".mp3",".m4a",".ogg"):
        old=RAW/(stem+ext)
        if old.exists(): old.unlink()
download_sound_page("https://bigsoundbank.com/rain-and-storm-s0124.html","cadence_rain_ambience.mp3")
download_sound_page("https://bigsoundbank.com/strong-wind-and-trees-1-s1450.html","cadence_wind_ambience.mp3")

# Main app: black glass surface with a slow purple light moving across the upper edge.
s=s.replace("shell.setBackgroundColor(BG);","shell.setBackground(new CadenceGlassBackground());")
s=s.replace("nav.setBackgroundColor(Color.BLACK);","nav.setBackgroundColor(Color.argb(178,8,8,11));")
# Focus environment artwork belongs to an active study session, not the app dashboard.
s=s.replace('if(target.equals("focus") || target.equals("active_focus") || target.equals("focus_environment")) applyFocusBackground();',
            'if(target.equals("active_focus")) applyFocusBackground();')
s=s.replace('if(target.equals("focus") || target.equals("active_focus") || target.equals("focus_environment")) applyFocusBackground();',
            'if(target.equals("active_focus")) applyFocusBackground();')

# Rebuild the Blocks landing page: one concise category tile opens its own sorting page.
blocks=r'''    private void renderBlocks() {
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        header("Blocks","Choose only the apps you want Cadence to block.");
        int count=CadenceEnforcement.selectedPackages(this).size();
        boolean active=CadenceEnforcement.isBlockingEnabled(this);
        content.addView(section("APP RESTRICTIONS"),m(-1,-2,0,0,0,9));
        content.addView(navCard("Choose apps to block",count+" selected · Only selected apps are affected",()->show("apps")),m(-1,-2,0,0,0,10));
        Button toggle=button(active?"Stop blocking":"Start blocking");
        toggle.setOnClickListener(v->{
            if(active){CadenceEnforcement.setBlockingEnabled(this,false);show("blocks");return;}
            if(!hasAccessibilityAccess()){show("permissions");return;}
            if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}
            CadenceEnforcement.setBlockingEnabled(this,true);show("blocks");
        });
        content.addView(toggle,m(-1,dp(52),0,4,0,14));
        content.addView(section("OTHER CONTROLS"),m(-1,-2,0,4,0,9));
        content.addView(navCard("YouTube daily limit","Set an optional allowance",()->show("limit")),m(-1,-2,0,0,0,8));
        content.addView(navCard("Permissions & special access","Usage Access and Accessibility",()->show("permissions")),m(-1,-2,0,0,0,8));
        content.addView(navCard("YouTube Shorts","Manage Shorts separately",()->show("shorts")),m(-1,-2,0,0,0,8));
    }'''
s=replace_method(s,"    private void renderBlocks() {",blocks)

# Screen Time: vertical app bars, each coloured by its saved category.
screen=r'''    private void renderScreenTime() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Screen Time","Choose a category for each app and see its usage.");
        if(!hasUsageAccess()) {
            LinearLayout permission=card();permission.setBackground(bg(0xff28232f,20));
            permission.addView(txt("USAGE ACCESS",10,0xffd9c7ef,true));
            permission.addView(txt("Connect Android usage data",18,WHITE,true),m(-1,-2,0,8,0,5));
            permission.addView(txt("Allow Usage Access to display app foreground time.",12,MUTED,false),m(-1,-2,0,0,0,12));
            Button grant=button("Open Usage Access settings");
            grant.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
            permission.addView(grant,m(-1,dp(50),0,0,0,0));
            content.addView(permission,m(-1,-2,0,8,0,12));
            content.addView(backButton("Back to Focus","focus"));return;
        }
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        String period=prefs.getString("screen_time_period","day");
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xc91b1821,16));
        String[] keys={"day","week","month"},labels={"Day","Week","Month"};
        for(int i=0;i<3;i++){
            final String key=keys[i];TextView tab=txt(labels[i],12,period.equals(key)?WHITE:MUTED,true);
            tab.setGravity(Gravity.CENTER);tab.setBackground(bg(period.equals(key)?0xff5a466d:0x00211b2b,12));
            tabs.addView(tab,new LinearLayout.LayoutParams(0,dp(42),1));
            tab.setOnClickListener(v->{prefs.edit().putString("screen_time_period",key).apply();show("screen_time");});
        }
        content.addView(tabs,m(-1,-2,0,0,0,12));
        long[] range=screenPeriodRange(period);
        java.util.Map<String,Long> usage=readForegroundUsage(range[0],range[1]);
        java.util.ArrayList<java.util.Map.Entry<String,Long>> rows=new java.util.ArrayList<>(usage.entrySet());
        rows.removeIf(e->e.getValue()==null||e.getValue()<=0||e.getKey().equals(getPackageName()));
        rows.sort((a,b)->Long.compare(b.getValue(),a.getValue()));
        long total=0;for(java.util.Map.Entry<String,Long> e:rows)total+=e.getValue();
        String dateLine="day".equals(period)?new java.text.SimpleDateFormat("EEE, d MMM",java.util.Locale.getDefault()).format(new java.util.Date()):screenPeriodLabel(period);
        LinearLayout totalCard=card();totalCard.setPadding(dp(15),dp(14),dp(15),dp(14));
        totalCard.setBackground(bg(0xc9272231,18));
        totalCard.addView(txt("TOTAL FOREGROUND USAGE",9,0xffd8c6e8,true));
        totalCard.addView(txt(compactUsage(total),28,WHITE,true),m(-1,-2,0,5,0,2));
        totalCard.addView(txt(dateLine,9,MUTED,true),m(-1,-2,0,2,0,0));
        content.addView(totalCard,m(-1,-2,0,0,0,13));

        LinearLayout legend=new LinearLayout(this);legend.setGravity(Gravity.CENTER_VERTICAL);
        legend.addView(txt("● Productive",9,0xff75aaff,true),new LinearLayout.LayoutParams(0,-2,1));
        legend.addView(txt("● Distracting",9,0xffef7777,true),new LinearLayout.LayoutParams(0,-2,1));
        legend.addView(txt("● Neutral",9,0xffe8e5ec,true));
        content.addView(legend,m(-1,-2,0,0,0,10));
        content.addView(section("APP USAGE  ·  VERTICAL BARS"),m(-1,-2,0,0,0,8));
        if(rows.isEmpty()) {
            content.addView(note("No foreground usage was returned for this period. Check Usage Access, use a few apps, then refresh."));
        } else {
            HorizontalScrollView horizontal=new HorizontalScrollView(this);
            horizontal.setHorizontalScrollBarEnabled(false);
            LinearLayout chart=new LinearLayout(this);chart.setGravity(Gravity.BOTTOM);chart.setOrientation(LinearLayout.HORIZONTAL);
            long max=rows.get(0).getValue();int shown=Math.min(10,rows.size());
            for(int i=0;i<shown;i++){
                java.util.Map.Entry<String,Long> e=rows.get(i);
                String pkg=e.getKey();long used=e.getValue();
                String name=appLabel(pkg);String category=appCategory(pkg);
                int color=appCategoryColor(category);
                int height=(int)Math.max(7,Math.round(104.0*used/Math.max(1L,max)));
                LinearLayout column=new LinearLayout(this);column.setOrientation(LinearLayout.VERTICAL);column.setGravity(Gravity.CENTER_HORIZONTAL);
                TextView time=txt(compactUsage(used),8,WHITE,true);time.setGravity(Gravity.CENTER);
                column.addView(time,m(dp(62),dp(18),0,0,0,3));
                android.widget.FrameLayout plot=new android.widget.FrameLayout(this);
                plot.setBackground(bg(0x442b2731,10));
                View bar=new View(this);bar.setBackground(bg(color,8));
                android.widget.FrameLayout.LayoutParams bp=new android.widget.FrameLayout.LayoutParams(dp(24),dp(height),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
                bp.bottomMargin=dp(2);plot.addView(bar,bp);
                column.addView(plot,m(dp(62),dp(110),0,0,0,5));
                TextView app=txt(name,8,MUTED,true);app.setGravity(Gravity.CENTER);app.setMaxLines(2);app.setEllipsize(android.text.TextUtils.TruncateAt.END);
                column.addView(app,m(dp(62),dp(30),0,0,0,0));
                chart.addView(column,m(dp(68),-2,0,0,dp(3),0));
            }
            horizontal.addView(chart);content.addView(horizontal,m(-1,-2,0,0,0,15));
        }
        content.addView(section("ALL APPS"),m(-1,-2,0,0,0,8));
        for(java.util.Map.Entry<String,Long> e:rows) {
            String pkg=e.getKey(),category=appCategory(pkg);
            LinearLayout row=card();row.setPadding(dp(11),dp(10),dp(11),dp(10));row.setBackground(bg(0xc91c1922,14));
            LinearLayout line=new LinearLayout(this);line.setGravity(Gravity.CENTER_VERTICAL);
            ImageView icon=new ImageView(this);try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
            line.addView(icon,m(dp(32),dp(32),0,0,9,0));
            line.addView(txt(appLabel(pkg),12,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
            line.addView(txt(compactUsage(e.getValue()),11,appCategoryColor(category),true));
            row.addView(line);
            content.addView(row,m(-1,-2,0,0,0,6));
            LinearLayout categoryChoices=new LinearLayout(this);
            categoryChoices.setOrientation(LinearLayout.HORIZONTAL);
            categoryChoices.setPadding(dp(7),dp(6),dp(7),dp(6));
            categoryChoices.setBackground(bg(0x99201d26,12));
            String[] categories={"Productive","Distracting","Neutral"};
            for(String category:categories) {
                final String chosen=category;
                boolean selected=category.equals(appCategory(pkg));
                TextView choice=txt(category,9,selected?0xff17151b:appCategoryColor(category),true);
                choice.setGravity(Gravity.CENTER);
                choice.setPadding(dp(5),dp(8),dp(5),dp(8));
                choice.setBackground(bg(selected?appCategoryColor(category):0xff302c36,10));
                categoryChoices.addView(choice,new LinearLayout.LayoutParams(0,dp(32),1));
                if(!"Neutral".equals(category))categoryChoices.addView(new View(this),new LinearLayout.LayoutParams(dp(5),1));
                choice.setOnClickListener(v->{setAppCategory(pkg,chosen);CadenceUiSounds.play(this,"select");show("screen_time");});
            }
            content.addView(categoryChoices,m(-1,-2,0,0,0,8));
        }
        Button refresh=button("Refresh usage data");refresh.setOnClickListener(v->show("screen_time"));
        content.addView(refresh,m(-1,dp(50),0,10,0,8));
        content.addView(backButton("Back to Focus","focus"));
    }'''
replace_method(s,"    private void renderScreenTime() {",screen)

# Repair the Screen Time data path: event logs are preferred; usage-stat totals are a fallback.
usage_helper=r'''    private java.util.Map<String,Long> readForegroundUsage(long from,long to) {
        java.util.Map<String,Long> totals=new java.util.HashMap<>();
        java.util.Map<String,Long> starts=new java.util.HashMap<>();
        try {
            android.app.usage.UsageStatsManager manager=(android.app.usage.UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
            android.app.usage.UsageEvents events=manager.queryEvents(from,to);
            if(events!=null) {
                android.app.usage.UsageEvents.Event event=new android.app.usage.UsageEvents.Event();
                while(events.hasNextEvent()) {
                    events.getNextEvent(event);
                    String pkg=event.getPackageName();
                    if(pkg==null||pkg.equals(getPackageName()))continue;
                    int type=event.getEventType();
                    long stamp=Math.max(from,Math.min(to,event.getTimeStamp()));
                    if(type==android.app.usage.UsageEvents.Event.MOVE_TO_FOREGROUND||
                       type==android.app.usage.UsageEvents.Event.ACTIVITY_RESUMED) {
                        starts.put(pkg,stamp);
                    } else if(type==android.app.usage.UsageEvents.Event.MOVE_TO_BACKGROUND||
                              type==android.app.usage.UsageEvents.Event.ACTIVITY_PAUSED) {
                        Long began=starts.remove(pkg);
                        if(began!=null&&stamp>began)totals.put(pkg,totals.getOrDefault(pkg,0L)+(stamp-began));
                    }
                }
                for(java.util.Map.Entry<String,Long> open:starts.entrySet())
                    if(to>open.getValue())totals.put(open.getKey(),totals.getOrDefault(open.getKey(),0L)+(to-open.getValue()));
            }
        } catch(Exception ignored) {}
        try {
            // Merge event-derived sessions with Android's aggregate foreground totals.
            // UsageEvents can omit a package whose foreground session began before
            // the selected interval; aggregate stats fill those gaps without double-counting.
            java.util.List<android.app.usage.UsageStats> stats=managerStats(from,to);
            for(android.app.usage.UsageStats item:stats) {
                String pkg=item.getPackageName();long used=item.getTotalTimeInForeground();
                if(pkg!=null&&!pkg.equals(getPackageName())&&used>0)
                    totals.put(pkg,Math.max(used,totals.getOrDefault(pkg,0L)));
            }
        } catch(Exception ignored) {}
        return totals;
    }
    private java.util.List<android.app.usage.UsageStats> managerStats(long from,long to) {
        android.app.usage.UsageStatsManager manager=(android.app.usage.UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
        return manager.queryUsageStats(android.app.usage.UsageStatsManager.INTERVAL_BEST,from,to);
    }'''
s=replace_method(s,"    private java.util.Map<String,Long> readForegroundUsage(",usage_helper)

# The Focus dashboard's center text now has a bounded inner canvas, not the full-width ring container.
s=s.replace('gauge.addView(centre,new android.widget.FrameLayout.LayoutParams(-1,-1));',
'''android.widget.FrameLayout.LayoutParams focusCentreLp=new android.widget.FrameLayout.LayoutParams(dp(178),dp(100),Gravity.CENTER);
        centre.setGravity(Gravity.CENTER);centre.setClipChildren(false);centre.setClipToPadding(false);
        for(int i=0;i<centre.getChildCount();i++)if(centre.getChildAt(i) instanceof TextView){
            TextView t=(TextView)centre.getChildAt(i);t.setGravity(Gravity.CENTER);t.setIncludeFontPadding(false);t.setSingleLine(true);
            t.setEllipsize(android.text.TextUtils.TruncateAt.END);
        }
        gauge.addView(centre,focusCentreLp);''',1)

# Keep the active timer and caption inside the ring's inner safe area on narrow screens.
s=s.replace('clock.setGravity(Gravity.CENTER);clock.setMaxWidth(dp(206));',
'''clock.setGravity(Gravity.CENTER);clock.setMaxWidth(dp(188));clock.setSingleLine(true);
        clock.setIncludeFontPadding(false);clock.setEllipsize(android.text.TextUtils.TruncateAt.END);
        clock.setAutoSizeTextTypeUniformWithConfiguration(18,34,1,android.util.TypedValue.COMPLEX_UNIT_SP);''',1)
s=s.replace('android.widget.FrameLayout.LayoutParams centreLp=new android.widget.FrameLayout.LayoutParams(dp(214),dp(104),Gravity.CENTER);',
            'android.widget.FrameLayout.LayoutParams centreLp=new android.widget.FrameLayout.LayoutParams(dp(190),dp(96),Gravity.CENTER);',1)
s=s.replace('centre.addView(clock,m(-1,-2,0,0,0,4));',
            'centre.addView(clock,new LinearLayout.LayoutParams(-1,dp(48)));',1)
s=s.replace('TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);',
            'TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);caption.setSingleLine(true);caption.setGravity(Gravity.CENTER);caption.setIncludeFontPadding(false);',1)

# Pomodoro Focus and Break are equal, vertically centered tiles with single-line duration labels.
s=s.replace('f.setPadding(dp(8),dp(10),dp(8),dp(10));f.setBackground(bg(0xff3c3048,15));',
            'f.setPadding(dp(8),dp(8),dp(8),dp(8));f.setGravity(Gravity.CENTER);f.setMinimumWidth(0);f.setBackground(bg(0xff3c3048,15));',1)
s=s.replace('TextView fv=txt(focus[0]+" min",23,WHITE,true);fv.setGravity(Gravity.CENTER);f.addView(fv,m(-1,-2,0,6,0,0));',
            'TextView fv=txt(focus[0]+" min",21,WHITE,true);fv.setGravity(Gravity.CENTER);fv.setSingleLine(true);fv.setIncludeFontPadding(false);fv.setAutoSizeTextTypeUniformWithConfiguration(14,21,1,android.util.TypedValue.COMPLEX_UNIT_SP);f.addView(fv,new LinearLayout.LayoutParams(-1,dp(34)));',1)
s=s.replace('b.setPadding(dp(8),dp(10),dp(8),dp(10));b.setBackground(bg(0xff302c39,15));',
            'b.setPadding(dp(8),dp(8),dp(8),dp(8));b.setGravity(Gravity.CENTER);b.setMinimumWidth(0);b.setBackground(bg(0xff302c39,15));',1)
s=s.replace('TextView bv=txt(rest[0]+" min",23,WHITE,true);bv.setGravity(Gravity.CENTER);b.addView(bv,m(-1,-2,0,6,0,0));',
            'TextView bv=txt(rest[0]+" min",21,WHITE,true);bv.setGravity(Gravity.CENTER);bv.setSingleLine(true);bv.setIncludeFontPadding(false);bv.setAutoSizeTextTypeUniformWithConfiguration(14,21,1,android.util.TypedValue.COMPLEX_UNIT_SP);b.addView(bv,new LinearLayout.LayoutParams(-1,dp(34)));',1)
s=s.replace('pair.addView(f,new LinearLayout.LayoutParams(0,dp(82),1));',
            'pair.addView(f,new LinearLayout.LayoutParams(0,dp(92),1));',1)
s=s.replace('pair.addView(b,new LinearLayout.LayoutParams(0,dp(82),1));',
            'pair.addView(b,new LinearLayout.LayoutParams(0,dp(92),1));',1)

# Keep the category selector physically inside its app card so each app has one clear row.
s=s.replace('''            row.addView(line);
            content.addView(row,m(-1,-2,0,0,0,6));
            LinearLayout categoryChoices=new LinearLayout(this);''',
'''            row.addView(line);
            LinearLayout categoryChoices=new LinearLayout(this);''',1)
s=s.replace('''            content.addView(categoryChoices,m(-1,-2,0,0,0,8));
        }
        Button refresh=button("Refresh usage data");''',
'''            row.addView(categoryChoices,m(-1,-2,0,dp(9),0,0));
            content.addView(row,m(-1,-2,0,0,0,7));
        }
        Button refresh=button("Refresh usage data");''',1)

# Keep the Focus dashboard progress ring and its text on exactly the same centered canvas.
s=s.replace('gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(190),dp(190),Gravity.CENTER));',
            'gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(210),dp(210),Gravity.CENTER));',1)
s=s.replace('content.addView(gauge,m(-1,dp(202),0,1,0,8));',
            'content.addView(gauge,m(-1,dp(220),0,1,0,8));',1)
s=s.replace('TextView value=txt(formatDuration(done),27,WHITE,true);value.setGravity(Gravity.CENTER);',
            'TextView value=txt(formatDuration(done),23,WHITE,true);value.setGravity(Gravity.CENTER);value.setMaxWidth(dp(176));',1)

# The session timer text is constrained to the inner dial, and the Pomodoro controls use aligned tiles.
session=r'''    private void showSessionSheet() {
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(16),dp(18),dp(18));panel.setBackground(bg(0xff211b2a,26));
        TextView handle=txt("━━━━",11,0xff93869e,true);handle.setGravity(Gravity.CENTER);
        panel.addView(handle,m(-1,dp(18),0,0,0,9));
        panel.addView(txt("Choose your rhythm",22,WHITE,true),m(-1,-2,0,0,0,4));
        panel.addView(txt("Set a session that fits the work.",11,MUTED,false),m(-1,-2,0,0,0,13));
        final int[] mode={0},focus={25},rest={5},duration={60};
        String[] names={"Pomodoro","Timer","Stopwatch"};
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xff302a38,15));
        TextView[] tabViews=new TextView[3];
        Runnable[] refresh={null};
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
                f.setPadding(dp(8),dp(10),dp(8),dp(10));f.setBackground(bg(0xff3c3048,15));
                f.addView(txt("FOCUS",9,0xffd8c5e8,true));
                TextView fv=txt(focus[0]+" min",23,WHITE,true);fv.setGravity(Gravity.CENTER);f.addView(fv,m(-1,-2,0,6,0,0));
                LinearLayout b=new LinearLayout(this);b.setOrientation(LinearLayout.VERTICAL);b.setGravity(Gravity.CENTER);
                b.setPadding(dp(8),dp(10),dp(8),dp(10));b.setBackground(bg(0xff302c39,15));
                b.addView(txt("BREAK",9,0xffc9bfd3,true));
                TextView bv=txt(rest[0]+" min",23,WHITE,true);bv.setGravity(Gravity.CENTER);b.addView(bv,m(-1,-2,0,6,0,0));
                pair.addView(f,new LinearLayout.LayoutParams(0,dp(82),1));
                pair.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
                pair.addView(b,new LinearLayout.LayoutParams(0,dp(82),1));
                f.setOnClickListener(v->pickMinutes("Focus duration",focus[0],n->{focus[0]=n;refresh[0].run();}));
                b.setOnClickListener(v->pickMinutes("Break duration",rest[0],n->{rest[0]=n;refresh[0].run();}));
                options.addView(pair,m(-1,-2,0,0,0,0));
                TextView hint=txt("Tap either tile to change its duration.",9,MUTED,false);hint.setGravity(Gravity.CENTER);
                options.addView(hint,m(-1,-2,0,8,0,0));
            } else if(mode[0]==1) {
                LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);tile.setGravity(Gravity.CENTER);
                tile.setPadding(dp(12),dp(12),dp(12),dp(12));tile.setBackground(bg(0xff3c3048,15));
                tile.addView(txt("SESSION LENGTH",9,0xffd8c5e8,true));
                TextView value=txt(duration[0]+" min",24,WHITE,true);tile.addView(value,m(-1,-2,0,6,0,0));
                tile.setOnClickListener(v->pickMinutes("Timer duration",duration[0],n->{duration[0]=n;refresh[0].run();}));
                options.addView(tile,m(-1,dp(88),0,0,0,0));
            } else {
                LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER);tile.setOrientation(LinearLayout.VERTICAL);
                tile.setPadding(dp(12),dp(12),dp(12),dp(12));tile.setBackground(bg(0xff302c39,15));
                tile.addView(txt("STOPWATCH",10,0xffd8c5e8,true));
                tile.addView(txt("Count up without a set end time.",11,WHITE,false),m(-1,-2,0,6,0,0));
                options.addView(tile,m(-1,dp(82),0,0,0,0));
            }
        };
        Button start=button("Begin focus  ↗");
        panel.addView(start,m(-1,dp(50),0,dp(15),0,0));
        start.setOnClickListener(v->{
            dialog.dismiss();
            if(mode[0]==0)CadenceStore.startPomodoro(this,focus[0],rest[0]);
            else if(mode[0]==1)CadenceStore.startFocus(this,duration[0]);
            else CadenceStore.startStopwatch(this);
            show("active_focus");
        });
        refresh[0].run();
        dialog.setContentView(panel);
        android.view.Window window=dialog.getWindow();
        if(window!=null){window.setBackgroundDrawableResource(android.R.color.transparent);window.setLayout(-1,-2);window.setGravity(Gravity.BOTTOM);window.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=window.getAttributes();lp.dimAmount=.68f;window.setAttributes(lp);}
        dialog.show();if(window!=null)window.setLayout(-1,-2);
        panel.setAlpha(0f);panel.setTranslationY(dp(18));
        panel.animate().alpha(1f).translationY(0f).setDuration(230).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
replace_method(s,"    private void showSessionSheet() {",session)

# Keep the active session's clock and status text centered inside the circular dial.
active=r'''    private void renderActiveFocus() {
        content.setPadding(dp(20),dp(20),dp(20),dp(22));content.setGravity(Gravity.CENTER_HORIZONTAL);
        content.addView(txt("CADENCE  ·  FOCUS ACTIVE",9,0xffd8c3ec,true),m(-1,-2,0,dp(10),0,7));
        content.addView(txt("Stay with the task.",23,WHITE,true),m(-1,-2,0,0,0,4));
        String mode=CadenceStore.sessionMode(this);
        content.addView(txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true),m(-1,-2,0,0,0,10));
        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);
        float fraction=0.18f;
        if(!"stopwatch".equals(mode)){
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));
        }
        ring.setProgress(fraction);
        dial.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(238),dp(238),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),34,WHITE,true);
        clock.setGravity(Gravity.CENTER);clock.setMaxWidth(dp(206));
        centre.addView(clock,m(-1,-2,0,0,0,4));
        TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);
        caption.setGravity(Gravity.CENTER);centre.addView(caption);
        android.widget.FrameLayout.LayoutParams centreLp=new android.widget.FrameLayout.LayoutParams(dp(214),dp(104),Gravity.CENTER);
        dial.addView(centre,centreLp);
        content.addView(dial,m(-1,dp(252),0,dp(5),0,8));
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"One task. One session.",10,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,-2,0,0,0,10));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);
        TextView theme=txt("◈",21,0xffe2d1f0,true);theme.setGravity(Gravity.CENTER);theme.setBackground(bg(0xff45384f,40));theme.setElevation(dp(6));
        TextView sound=txt("♫",21,0xffd2c2e7,true);sound.setGravity(Gravity.CENTER);sound.setBackground(bg(0xff39364a,40));sound.setElevation(dp(6));
        LinearLayout tw=new LinearLayout(this);tw.setGravity(Gravity.CENTER);tw.setOrientation(LinearLayout.VERTICAL);
        tw.addView(theme,m(dp(54),dp(54),0,0,0,4));tw.addView(txt("SCENE",8,MUTED,true));
        LinearLayout sw=new LinearLayout(this);sw.setGravity(Gravity.CENTER);sw.setOrientation(LinearLayout.VERTICAL);
        sw.addView(sound,m(dp(54),dp(54),0,0,0,4));sw.addView(txt("SOUND",8,MUTED,true));
        actions.addView(tw,m(dp(78),-2,0,0,dp(8),0));actions.addView(sw,m(dp(78),-2,dp(8),0,0,0));
        content.addView(actions,m(-1,-2,0,dp(3),0,10));
        theme.setOnClickListener(v->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        sound.setOnClickListener(v->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");
        content.addView(pause,m(-1,dp(50),0,dp(8),0,6));
        pause.setOnClickListener(v->{if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}show("active_focus");});
        Button end=button("End session");content.addView(end,m(-1,dp(48),0,0,0,0));
        end.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("End focus session?").setMessage("Your recorded focus time will be saved.").setNegativeButton("Keep focusing",null).setPositiveButton("End session",(d,w)->{if(focusTicker!=null)focusTicker.cancel();CadenceStore.stopFocus(this);show("focus");}).show());
    }'''
replace_method(s,"    private void renderActiveFocus() {",active)

# Add the new black-glass animated background drawable.
(PKG/"CadenceGlassBackground.java").write_text(r'''package com.jeedaily.v3;
import android.animation.ValueAnimator;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.animation.Animator;
import android.animation.AnimatorListenerAdapter;

final class CadenceGlassBackground extends Drawable {
    private final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
    private final ValueAnimator animator;
    private float phase=0.12f;
    CadenceGlassBackground(){
        animator=ValueAnimator.ofFloat(0.08f,0.92f);
        animator.setDuration(9800L);animator.setRepeatCount(ValueAnimator.INFINITE);
        animator.setRepeatMode(ValueAnimator.REVERSE);
        animator.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidateSelf();});
        animator.start();
    }
    @Override public void draw(Canvas canvas){
        android.graphics.Rect b=getBounds();float w=b.width(),h=b.height();
        canvas.drawColor(Color.rgb(7,8,11));
        paint.setShader(new android.graphics.LinearGradient(0,0,w,h,
            new int[]{0xff17131f,0xff09090d,0xff050608},null,Shader.TileMode.CLAMP));
        canvas.drawRect(b,paint);paint.setShader(null);
        float x=w*phase,y=h*0.055f,r=Math.max(w*0.62f,h*0.62f);
        paint.setShader(new RadialGradient(x,y,r,
            new int[]{0x4d9364c5,0x22865ab5,0x0b6f4b9b,0x00000000},
            new float[]{0f,0.28f,0.58f,1f},Shader.TileMode.CLAMP));
        canvas.drawRect(b,paint);paint.setShader(null);
        paint.setColor(0x1cceb0ff);paint.setStrokeWidth(1.0f);
        canvas.drawLine(0,h*0.012f,w,h*0.012f,paint);
        paint.setColor(Color.WHITE);paint.setAlpha(0);
    }
    @Override public void setAlpha(int alpha){paint.setAlpha(alpha);invalidateSelf();}
    @Override public void setColorFilter(android.graphics.ColorFilter filter){paint.setColorFilter(filter);invalidateSelf();}
    @Override public int getOpacity(){return android.graphics.PixelFormat.OPAQUE;}
    @Override public boolean setVisible(boolean visible,boolean restart){
        boolean changed=super.setVisible(visible,restart);
        if(visible){if(restart)animator.start();else if(!animator.isStarted())animator.start();}
        else animator.cancel();
        return changed;
    }
    @Override public void onBoundsChange(android.graphics.Rect bounds){invalidateSelf();}
}''',encoding="utf-8")

# Make the weather-themed choices accurately describe the softer instrumental tracks.
s=s.replace('"Rain ambience","Windy weather","Jazz beats","Lo-fi beats"',
            '"Rain ambience","Wind ambience","Jazz beats","Lo-fi beats"')
s=s.replace('"Soft continuous rainfall","Open-air wind and slow gusts","Relaxed jazz instrumental","Mellow study instrumental"',
            '"Real rainfall field recording","Wind moving through trees","Relaxed jazz instrumental","Mellow study instrumental"')

activity.write_text(s,encoding="utf-8")
print("Cadence glass background, session-only themes, calm weather ambience, aligned session controls, vertical Screen Time chart and app-category sorter applied.")
