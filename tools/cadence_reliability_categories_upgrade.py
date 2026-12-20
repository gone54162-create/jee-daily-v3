from pathlib import Path
import math, random, struct, wave

ROOT=Path(".")
PKG=ROOT/"app/src/main/java/com/jeedaily/v3"
RAW=ROOT/"app/src/main/res/raw"
RAW.mkdir(parents=True,exist_ok=True)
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

def append_to_method(src, signature, addition):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start);depth=0
    for i in range(brace,len(src)):
        if src[i]=="{":depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:i]+addition+"\n    "+src[i:]
    raise RuntimeError("Unclosed method "+signature)

# UsageEvents gives a bounded foreground timeline. queryAndAggregateUsageStats()
# can return stale/cumulative totals on some OEM builds, especially just after midnight.
helpers=r'''
    private java.util.Map<String,Long> readForegroundUsage(long from,long to) {
        java.util.Map<String,Long> totals=new java.util.HashMap<>();
        java.util.Map<String,Long> starts=new java.util.HashMap<>();
        try {
            UsageStatsManager manager=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
            android.app.usage.UsageEvents events=manager.queryEvents(from,to);
            if(events==null)return totals;
            android.app.usage.UsageEvents.Event event=new android.app.usage.UsageEvents.Event();
            while(events.hasNextEvent()) {
                events.getNextEvent(event);
                String pkg=event.getPackageName();
                if(pkg==null || pkg.equals(getPackageName()))continue;
                int type=event.getEventType();
                long stamp=Math.max(from,Math.min(to,event.getTimeStamp()));
                if(type==android.app.usage.UsageEvents.Event.MOVE_TO_FOREGROUND ||
                   type==android.app.usage.UsageEvents.Event.ACTIVITY_RESUMED) {
                    if(!starts.containsKey(pkg))starts.put(pkg,stamp);
                } else if(type==android.app.usage.UsageEvents.Event.MOVE_TO_BACKGROUND ||
                          type==android.app.usage.UsageEvents.Event.ACTIVITY_PAUSED) {
                    Long began=starts.remove(pkg);
                    if(began!=null && stamp>began)totals.put(pkg,totals.getOrDefault(pkg,0L)+(stamp-began));
                }
            }
            for(java.util.Map.Entry<String,Long> open:starts.entrySet()) {
                if(to>open.getValue())totals.put(open.getKey(),totals.getOrDefault(open.getKey(),0L)+(to-open.getValue()));
            }
        } catch(Exception ignored) {}
        return totals;
    }
    private String appCategory(String pkg) {
        return getSharedPreferences("cadence_app_categories",MODE_PRIVATE)
            .getString("category_"+pkg,"Neutral");
    }
    private int appCategoryColor(String category) {
        if("Productive".equals(category))return 0xff75aaff;
        if("Distracting".equals(category))return 0xffef7777;
        return 0xffe8e5ec;
    }
    private void setAppCategory(String pkg,String category) {
        getSharedPreferences("cadence_app_categories",MODE_PRIVATE)
            .edit().putString("category_"+pkg,category).apply();
    }
'''
if "private java.util.Map<String,Long> readForegroundUsage(" not in s:
    anchor="    private String appLabel(String pkg) {"
    if anchor not in s: raise RuntimeError("Screen Time helper insertion point missing")
    s=s.replace(anchor,helpers+"\n"+anchor,1)

screen=r'''    private void renderScreenTime() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Screen Time","Foreground activity, grouped by app category.");
        if(!hasUsageAccess()) {
            LinearLayout permission=card();permission.setBackground(bg(0xff30243d,20));
            permission.addView(txt("USAGE ACCESS",10,0xffdfc4ff,true));
            permission.addView(txt("Connect Android usage data",18,WHITE,true),m(-1,-2,0,8,0,5));
            permission.addView(txt("Cadence needs Usage Access to read foreground activity reported by Android.",12,MUTED,false),m(-1,-2,0,0,0,12));
            Button grant=button("Open Usage Access settings");
            grant.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
            permission.addView(grant,m(-1,dp(52),0,0,0,0));content.addView(permission,m(-1,-2,0,8,0,12));
            content.addView(backButton("Back to Focus","focus"));return;
        }
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        String period=prefs.getString("screen_time_period","day");
        LinearLayout tabs=new LinearLayout(this);tabs.setPadding(dp(4),dp(4),dp(4),dp(4));tabs.setBackground(bg(0xff211b2b,18));
        String[] keys={"day","week","month"},labels={"Day","Week","Month"};
        for(int i=0;i<3;i++){
            final String key=keys[i];TextView tab=txt(labels[i],12,period.equals(key)?WHITE:MUTED,true);
            tab.setGravity(Gravity.CENTER);tab.setBackground(bg(period.equals(key)?0xff654786:0x00211b2b,14));
            tabs.addView(tab,new LinearLayout.LayoutParams(0,dp(42),1));
            tab.setOnClickListener(v->{prefs.edit().putString("screen_time_period",key).apply();CadenceUiSounds.play(this,"select");show("screen_time");});
        }
        content.addView(tabs,m(-1,-2,0,0,0,12));
        long[] range=screenPeriodRange(period);
        java.util.Map<String,Long> usage=readForegroundUsage(range[0],range[1]);
        java.util.ArrayList<java.util.Map.Entry<String,Long>> rows=new java.util.ArrayList<>(usage.entrySet());
        rows.removeIf(e->e.getValue()==null||e.getValue()<=0);
        rows.sort((a,b)->Long.compare(b.getValue(),a.getValue()));
        long total=0L;for(java.util.Map.Entry<String,Long> e:rows)total+=e.getValue();
        String dateLine;
        if("day".equals(period))dateLine=new java.text.SimpleDateFormat("EEE, d MMM",java.util.Locale.getDefault()).format(new java.util.Date());
        else if("week".equals(period))dateLine="Monday – today";
        else dateLine=new java.text.SimpleDateFormat("MMMM yyyy",java.util.Locale.getDefault()).format(new java.util.Date());
        LinearLayout totalCard=card();totalCard.setPadding(dp(17),dp(16),dp(17),dp(16));
        totalCard.setBackground(bg(0xff30243d,20));
        LinearLayout totalTop=new LinearLayout(this);totalTop.setGravity(Gravity.CENTER_VERTICAL);
        totalTop.addView(txt("TODAY'S DEVICE USAGE".equals(period)?"TODAY":" "+screenPeriodLabel(period),10,0xffdfc4ff,true),new LinearLayout.LayoutParams(0,-2,1));
        totalTop.addView(txt(dateLine,10,MUTED,true));totalCard.addView(totalTop);
        totalCard.addView(txt(compactUsage(total),32,WHITE,true),m(-1,-2,0,9,0,2));
        totalCard.addView(txt("Foreground app time since "+( "day".equals(period)?"midnight":"the start of this period"),11,MUTED,false),m(-1,-2,0,0,0,10));
        if(!rows.isEmpty()) {
            java.util.Map.Entry<String,Long> top=rows.get(0);
            totalCard.addView(txt("MOST USED  ·  "+appLabel(top.getKey())+"  ·  "+compactUsage(top.getValue()),11,0xffe7d5fa,true),m(-1,-2,0,3,0,0));
        }
        content.addView(totalCard,m(-1,-2,0,0,0,13));

        LinearLayout legend=card();legend.setPadding(dp(12),dp(11),dp(12),dp(11));
        legend.setOrientation(LinearLayout.HORIZONTAL);legend.setGravity(Gravity.CENTER_VERTICAL);
        TextView productive=txt("● Productive",10,0xff75aaff,true);
        TextView distracting=txt("● Distracting",10,0xffef7777,true);
        TextView neutral=txt("● Neutral",10,0xffe8e5ec,true);
        legend.addView(productive,new LinearLayout.LayoutParams(0,-2,1));
        legend.addView(distracting,new LinearLayout.LayoutParams(0,-2,1));
        legend.addView(neutral,new LinearLayout.LayoutParams(0,-2,1));
        content.addView(legend,m(-1,-2,0,0,0,13));

        content.addView(section("USAGE BY APP  ·  ANNOTATED"),m(-1,-2,0,0,0,8));
        content.addView(txt("Each bar shows its share of recorded foreground time.",10,MUTED,false),m(-1,-2,0,0,0,8));
        if(rows.isEmpty()) {
            content.addView(note("No foreground events were returned for this period. Check Usage Access, use a few apps, then refresh. Android may delay event delivery."));
        } else {
            int rank=0;
            for(java.util.Map.Entry<String,Long> e:rows) {
                rank++;String pkg=e.getKey(),label=appLabel(pkg),category=appCategory(pkg);
                long used=e.getValue();
                int percent=total<=0?0:(int)Math.min(100,(used*100L)/total);
                int tint=appCategoryColor(category);
                LinearLayout row=card();row.setPadding(dp(12),dp(11),dp(12),dp(11));
                row.setBackground(bg(0xff211e29,16));
                LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
                ImageView icon=new ImageView(this);
                try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
                top.addView(icon,m(dp(36),dp(36),0,0,10,0));
                LinearLayout names=new LinearLayout(this);names.setOrientation(LinearLayout.VERTICAL);
                names.addView(txt(rank+".  "+label,13,WHITE,true));
                names.addView(txt(category.toUpperCase(java.util.Locale.ROOT)+"  ·  "+percent+"% of usage",9,tint,true),m(-1,-2,0,3,0,0));
                top.addView(names,new LinearLayout.LayoutParams(0,-2,1));
                top.addView(txt(compactUsage(used),13,tint,true));
                row.addView(top);
                android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
                bar.setMax(100);bar.setProgress(percent);
                if(Build.VERSION.SDK_INT>=21) {
                    bar.setProgressTintList(android.content.res.ColorStateList.valueOf(tint));
                    bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff39313f));
                }
                row.addView(bar,m(-1,dp(7),0,10,0,0));
                content.addView(row,m(-1,-2,0,0,0,7));
            }
        }
        content.addView(note("This total is calculated from Android foreground/background events inside the selected date range. It is not a count of background processes and may differ slightly from Digital Wellbeing."));
        Button refresh=button("Refresh usage data");
        refresh.setOnClickListener(v->show("screen_time"));
        content.addView(refresh,m(-1,dp(50),0,10,0,10));
        content.addView(backButton("Back to Focus","focus"));
    }'''
s=replace_method(s,"    private void renderScreenTime() {",screen)

blocks=r'''    private void renderBlocks() {
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        header("Blocks","Choose what to block and organise apps by purpose.");
        java.util.Set<String> selected=CadenceEnforcement.selectedPackages(this);
        content.addView(section("APP CATEGORIES"),m(-1,-2,0,0,0,8));
        LinearLayout legend=card();legend.setPadding(dp(12),dp(12),dp(12),dp(12));
        legend.addView(txt("PRODUCTIVE",10,0xff75aaff,true));
        legend.addView(txt("Apps for learning, work and useful tasks.",10,MUTED,false),m(-1,-2,0,3,0,8));
        legend.addView(txt("DISTRACTING",10,0xffef7777,true));
        legend.addView(txt("Apps you tend to open when avoiding a task.",10,MUTED,false),m(-1,-2,0,3,0,8));
        legend.addView(txt("NEUTRAL",10,0xffe8e5ec,true));
        legend.addView(txt("Everything else. You can change any category.",10,MUTED,false),m(-1,-2,0,3,0,0));
        content.addView(legend,m(-1,-2,0,0,0,12));
        LinearLayout overview=card();overview.setPadding(dp(15),dp(14),dp(15),dp(14));
        overview.setBackground(bg(0xff292630,20));
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
        top.addView(txt("YOUR BLOCK LIST",10,0xffd2c0e4,true),new LinearLayout.LayoutParams(0,-2,1));
        top.addView(txt(selected.size()+" selected",13,WHITE,true));overview.addView(top);
        overview.addView(txt(selected.isEmpty()?"Nothing is blocked until you choose apps.":"Only selected apps can be blocked.",11,MUTED,false),m(-1,-2,0,6,0,10));
        Button choose=button("Choose apps");choose.setOnClickListener(v->show("apps"));
        overview.addView(choose,m(-1,dp(46),0,0,0,0));
        content.addView(overview,m(-1,-2,0,0,0,14));
        content.addView(section("CLASSIFY YOUR SELECTED APPS"),m(-1,-2,0,0,0,8));
        if(selected.isEmpty()) {
            content.addView(note("Choose apps first. Then set each app as Productive, Distracting or Neutral here."),m(-1,-2,0,0,0,8));
        } else {
            android.content.pm.PackageManager pm=getPackageManager();
            java.util.ArrayList<String> packages=new java.util.ArrayList<>(selected);
            java.util.Collections.sort(packages,(a,b)->appLabel(a).compareToIgnoreCase(appLabel(b)));
            for(String pkg:packages) {
                String category=appCategory(pkg);
                LinearLayout row=card();row.setPadding(dp(11),dp(11),dp(11),dp(11));
                row.setBackground(bg(0xff24222a,16));
                LinearLayout head=new LinearLayout(this);head.setGravity(Gravity.CENTER_VERTICAL);
                ImageView icon=new ImageView(this);
                try{icon.setImageDrawable(pm.getApplicationIcon(pkg));}catch(Exception ignored){}
                head.addView(icon,m(dp(34),dp(34),0,0,10,0));
                head.addView(txt(appLabel(pkg),13,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
                TextView badge=txt(category.toUpperCase(java.util.Locale.ROOT),8,appCategoryColor(category),true);
                badge.setPadding(dp(8),dp(5),dp(8),dp(5));badge.setBackground(bg(0xff37323e,12));head.addView(badge);
                row.addView(head);
                LinearLayout choices=new LinearLayout(this);choices.setOrientation(LinearLayout.HORIZONTAL);
                String[] cats={"Productive","Distracting","Neutral"};
                for(String cat:cats) {
                    final String chosen=cat;boolean active=category.equals(cat);
                    TextView option=txt(cat,9,active?Color.WHITE:appCategoryColor(cat),true);
                    option.setGravity(Gravity.CENTER);option.setPadding(dp(5),dp(9),dp(5),dp(9));
                    option.setBackground(bg(active?appCategoryColor(cat):0xff302d35,12));
                    if(active)option.setTextColor(0xff17151b);
                    choices.addView(option,new LinearLayout.LayoutParams(0,dp(34),1));
                    if(!cat.equals("Neutral"))choices.addView(new View(this),new LinearLayout.LayoutParams(dp(5),1));
                    option.setOnClickListener(v->{setAppCategory(pkg,chosen);CadenceUiSounds.play(this,"select");show("blocks");});
                }
                row.addView(choices,m(-1,-2,0,10,0,0));
                content.addView(row,m(-1,-2,0,0,0,7));
            }
        }
        String youtube="com.google.android.youtube";
        if(getPackageManager().getLaunchIntentForPackage(youtube)!=null) {
            LinearLayout tip=card();tip.setBackground(bg(0xff292630,18));
            tip.addView(txt("YOUTUBE IS OPTIONAL",9,0xffd3bfe8,true));
            tip.addView(txt("YouTube stays unblocked unless you add it to the block list yourself.",10,MUTED,false),m(-1,-2,0,5,0,0));
            content.addView(tip,m(-1,-2,0,12,0,12));
        }
        boolean active=CadenceEnforcement.isBlockingEnabled(this);
        Button toggle=button(active?"Stop blocking":"Start blocking");
        toggle.setOnClickListener(v->{
            if(active){CadenceEnforcement.setBlockingEnabled(this,false);CadenceUiSounds.play(this,"back");show("blocks");return;}
            if(!hasAccessibilityAccess()){show("permissions");return;}
            if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}
            CadenceEnforcement.setBlockingEnabled(this,true);CadenceUiSounds.play(this,"start");show("blocks");
        });
        content.addView(toggle,m(-1,dp(54),0,8,0,12));
        content.addView(navCard("Permissions & special access","Usage Access and Accessibility",()->show("permissions")),m(-1,-2,0,0,0,9));
        content.addView(note("Categories are labels for your own organisation. They do not automatically block Productive or Neutral apps."));
    }'''
s=replace_method(s,"    private void renderBlocks() {",blocks)

# Restore focus audio after Activity recreation/resume and keep the selected sound alive.
if "private void restoreCadenceFocusAudio()" not in s:
    helper=r'''
    private void restoreCadenceFocusAudio() {
        try {
            android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String sound=p.getString("focus_sound","Off");
            if(sound==null||sound.equals("Off")||sound.isEmpty())return;
            CadenceFocusAudio.setVolume(p.getInt("focus_sound_volume",38)/100f);
            CadenceFocusAudio.playAmbience(this,sound);
        } catch(Exception ignored) {}
    }
'''
    anchor="    private void renderFocusEnvironment() {"
    if anchor not in s: raise RuntimeError("Focus environment method missing")
    s=s.replace(anchor,helper+"\n"+anchor,1)
    # Re-open audio after app returns from background, but don't restart it on every page redraw.
    if "protected void onResume()" not in s:
        onresume=r'''
    @Override protected void onResume() {
        super.onResume();
        restoreCadenceFocusAudio();
    }
'''
        # Insert before first render method, after class lifecycle methods.
        marker="    private void renderFocusEnvironment() {"
        s=s.replace(marker,onresume+"\n"+marker,1)

activity.write_text(s,encoding="utf-8")

# A richer scene painter: layered depth, light, weather and architectural detail.
scene=PKG/"CadenceSceneDrawable.java"
scene.write_text(r'''package com.jeedaily.v3;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.LinearGradient;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.graphics.Rect;
import android.graphics.RectF;

final class CadenceSceneDrawable extends Drawable {
    private final String scene;
    private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
    CadenceSceneDrawable(String scene){this.scene=scene;}
    private void color(int c){p.setColor(c);p.setStyle(Paint.Style.FILL);p.setShader(null);}
    private void rect(Canvas c,int col,float l,float t,float r,float b,float rad){color(col);c.drawRoundRect(new RectF(l,t,r,b),rad,rad,p);}
    private void circle(Canvas c,int col,float x,float y,float radius){color(col);c.drawCircle(x,y,radius,p);}
    private void line(Canvas c,int col,float x1,float y1,float x2,float y2,float width){color(col);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(width);p.setStrokeCap(Paint.Cap.ROUND);c.drawLine(x1,y1,x2,y2,p);}
    private void poly(Canvas c,int col,float... xy){color(col);Path q=new Path();q.moveTo(xy[0],xy[1]);for(int i=2;i<xy.length;i+=2)q.lineTo(xy[i],xy[i+1]);q.close();c.drawPath(q,p);}
    private void glow(Canvas c,int col,float x,float y,float radius){p.setShader(new RadialGradient(x,y,radius,new int[]{col,0x00ffffff},null,Shader.TileMode.CLAMP));c.drawCircle(x,y,radius,p);p.setShader(null);}
    private void sky(Canvas c,float w,float h,int top,int bottom){p.setShader(new LinearGradient(0,0,w,h,top,bottom,Shader.TileMode.CLAMP));c.drawRect(0,0,w,h,p);p.setShader(null);}
    @Override public void draw(Canvas c){
        Rect b=getBounds();float w=b.width(),h=b.height();c.save();c.translate(b.left,b.top);
        if(scene.equals("Snow mountains")){
            sky(c,w,h,0xff304c61,0xff0a1824);glow(c,0x668dc6df,w*.73f,h*.24f,w*.35f);
            circle(c,0xffd8e6ed,w*.78f,h*.22f,w*.055f);
            poly(c,0xff263d50,0,h*.77f,w*.18f,h*.34f,w*.35f,h*.72f,w*.55f,h*.27f,w*.76f,h*.70f,w*.91f,h*.42f,w,h*.72f,w,h);
            poly(c,0xff7894a3,0,h*.81f,w*.20f,h*.43f,w*.34f,h*.75f,w*.55f,h*.35f,w*.78f,h*.77f,w,h*.52f,w,h);
            poly(c,0xffd8e5e9,w*.10f,h*.56f,w*.18f,h*.34f,w*.26f,h*.56f,w*.20f,h*.50f,w*.18f,h*.58f);
            poly(c,0xffe9f1f2,w*.46f,h*.50f,w*.55f,h*.27f,w*.65f,h*.51f,w*.57f,h*.45f,w*.55f,h*.54f);
            for(int i=0;i<10;i++){float x=w*(i+.3f)/10f;float y=h*(.80f+(i%3)*.025f);poly(c,0xff102a30,x-w*.035f,y,x,y-h*.16f,x+w*.035f,y);line(c,0xffa9c4cd,x,y-h*.11f,x,y-h*.03f,w*.004f);}
            rect(c,0xffd5e1e6,0,h*.88f,w,h,0);
        } else if(scene.equals("Rainy sky")){
            sky(c,w,h,0xff344653,0xff101c25);glow(c,0x334d7182,w*.5f,h*.25f,w*.65f);
            for(int i=0;i<8;i++){float x=w*(.08f+i*.13f),y=h*(.24f+(i%3)*.055f);circle(c,0xff4b606d,x,y,w*.11f);circle(c,0xff4b606d,x+w*.07f,y-h*.035f,w*.085f);}
            rect(c,0xff1a2931,0,h*.62f,w,h,0);
            for(int i=0;i<14;i++){float x=w*((i*71)%100)/100f;float y=h*(.64f+(i%4)*.075f);rect(c,0xff273943,x,y,x+w*(.035f+(i%3)*.018f),h*.86f,2);}
            for(int i=0;i<44;i++){float x=w*((i*47)%97)/97f,y=h*((i*83)%89)/89f;line(c,0x668fb0bf,x,y,x-w*.018f,y+h*.065f,w*.002f);}
            for(int i=0;i<5;i++)line(c,0x557f9aaa,w*(.12f+i*.17f),h*(.90f+(i%2)*.025f),w*(.22f+i*.17f),h*(.90f+(i%2)*.025f),w*.006f);
        } else if(scene.equals("Forest")){
            sky(c,w,h,0xff24483e,0xff081914);glow(c,0x558eb18a,w*.54f,h*.36f,w*.48f);
            for(int layer=0;layer<3;layer++)for(int i=0;i<8;i++){float x=w*(i/7f),base=h*(.78f+layer*.045f),ht=h*(.25f+((i+layer)%3)*.07f);int col=layer==0?0xff315c4b:layer==1?0xff1d4438:0xff102c24;poly(c,col,x-w*.13f,base,x,base-ht,x+w*.13f,base);}
            for(int i=0;i<5;i++){float x=w*(.12f+i*.19f);line(c,0xff513f2e,x,h*.62f,x,h*.92f,w*.025f);}
            poly(c,0xff172e25,w*.39f,h,w*.54f,h*.67f,w*.66f,h);
            line(c,0x668db69a,w*.52f,h*.68f,w*.47f,h*.95f,w*.03f);
            circle(c,0x6683a98b,w*.54f,h*.35f,w*.19f);
        } else if(scene.equals("Library")){
            sky(c,w,h,0xff51402f,0xff17120f);glow(c,0x55f0bd70,w*.78f,h*.34f,w*.43f);
            rect(c,0xff211914,w*.07f,h*.13f,w*.93f,h*.78f,7);
            for(int shelf=0;shelf<3;shelf++){float y=h*(.30f+shelf*.16f);rect(c,0xff9b7651,w*.09f,y,w*.91f,y+h*.012f,2);
                for(int j=0;j<13;j++){float x=w*(.12f+j*.058f);float bh=h*(.075f+(j%3)*.018f);int[] cs={0xff9b5846,0xffb28a58,0xff536e68,0xff72566d,0xff6b7885};rect(c,cs[(j+shelf)%5],x,y-bh,x+w*.037f,y-h*.005f,2);line(c,0x557c6b5c,x+w*.018f,y-bh+h*.01f,x+w*.018f,y-h*.015f,w*.002f);}
            }
            rect(c,0xff38281d,w*.04f,h*.79f,w*.96f,h*.84f,4);
            rect(c,0xff8b6747,w*.17f,h*.75f,w*.83f,h*.80f,4);
            rect(c,0xffd5a86b,w*.68f,h*.52f,w*.71f,h*.75f,3);
            glow(c,0x66f5c77b,w*.70f,h*.55f,w*.26f);
            poly(c,0xffc39b68,w*.58f,h*.52f,w*.70f,h*.43f,w*.82f,h*.52f);
        } else if(scene.equals("Classroom")){
            sky(c,w,h,0xff47524e,0xff171d20);glow(c,0x337eb6b2,w*.22f,h*.26f,w*.35f);
            rect(c,0xff9b8f7b,w*.06f,h*.12f,w*.94f,h*.60f,7);
            rect(c,0xff233c37,w*.10f,h*.17f,w*.90f,h*.55f,4);
            rect(c,0xffd4d0bc,w*.15f,h*.21f,w*.85f,h*.49f,2);
            rect(c,0xff29443e,w*.17f,h*.23f,w*.83f,h*.47f,2);
            line(c,0xffb7c6b7,w*.23f,h*.31f,w*.58f,h*.31f,w*.004f);
            line(c,0xffb7c6b7,w*.23f,h*.38f,w*.73f,h*.38f,w*.004f);
            line(c,0xffb7c6b7,w*.23f,h*.44f,w*.51f,h*.44f,w*.004f);
            rect(c,0xff4c3a2d,0,h*.68f,w,h*.73f,2);
            for(int i=0;i<4;i++){float x=w*(.10f+i*.21f);rect(c,0xff6b503b,x,h*.76f,x+w*.15f,h*.81f,3);rect(c,0xff9b7957,x+w*.02f,h*.81f,x+w*.11f,h*.87f,3);line(c,0xff30271f,x+w*.03f,h*.87f,x+w*.03f,h*.98f,w*.008f);line(c,0xff30271f,x+w*.11f,h*.87f,x+w*.11f,h*.98f,w*.008f);}
        } else if(scene.equals("Ocean dusk")){
            sky(c,w,h,0xff334a67,0xff101b2c);glow(c,0x77df9d79,w*.73f,h*.40f,w*.30f);
            circle(c,0xffffc69a,w*.73f,h*.39f,w*.075f);
            poly(c,0xff263b51,0,h*.62f,w*.18f,h*.55f,w*.33f,h*.63f,w*.52f,h*.53f,w*.70f,h*.64f,w*.87f,h*.56f,w,h*.62f,w,h);
            rect(c,0xff1b3446,0,h*.61f,w,h,0);
            for(int i=0;i<9;i++){float y=h*(.66f+i*.038f);line(c,0x6688b2c1,w*(.07f+(i%3)*.05f),y,w*(.91f-(i%2)*.07f),y,w*.003f);}
            line(c,0xffc0a38c,w*.28f,h*.55f,w*.28f,h*.34f,w*.004f);
            poly(c,0xffd7c5ae,w*.28f,h*.35f,w*.28f,h*.54f,w*.43f,h*.53f);
            poly(c,0xffc6b49f,w*.27f,h*.38f,w*.27f,h*.53f,w*.16f,h*.52f);
        } else {
            sky(c,w,h,0xff282b4b,0xff0b1020);glow(c,0x555e5a9b,w*.73f,h*.27f,w*.32f);
            circle(c,0xffd8d1e6,w*.72f,h*.27f,w*.075f);circle(c,0xff282b4b,w*.75f,h*.24f,w*.065f);
            for(int i=0;i<38;i++){float x=w*((i*71)%97)/97f,y=h*((i*43)%83)/83f;circle(c,0xbbe5e7f5,x,y,Math.max(1,w*.0022f));}
            line(c,0x77b8b6d4,w*.18f,h*.24f,w*.34f,h*.17f,w*.002f);line(c,0x77b8b6d4,w*.34f,h*.17f,w*.43f,h*.29f,w*.002f);
            poly(c,0xff1c2440,0,h*.79f,w*.24f,h*.68f,w*.45f,h*.81f,w*.68f,h*.66f,w,h*.79f,w,h);
            poly(c,0xff11192d,0,h*.88f,w*.32f,h*.76f,w*.61f,h*.86f,w*.82f,h*.74f,w,h*.87f,w,h);
        }
        c.restore();
    }
    @Override public void setAlpha(int a){}
    @Override public void setColorFilter(android.graphics.ColorFilter f){}
    @Override public int getOpacity(){return android.graphics.PixelFormat.TRANSLUCENT;}
}
''',encoding="utf-8")

# Improve UI sound loading: each short, distinct cue is tracked independently.
ui=PKG/"CadenceUiSounds.java"
ui.write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.media.AudioAttributes;
import android.media.SoundPool;
import java.util.HashSet;
import java.util.Set;
final class CadenceUiSounds {
    private static SoundPool pool;
    private static final Set<Integer> loaded=new HashSet<>();
    private static int tapId,pageId,backId,saveId,selectId,startId,completeId;
    private CadenceUiSounds(){}
    private static synchronized void init(Context context){
        if(pool!=null)return;
        AudioAttributes a=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        pool=new SoundPool.Builder().setMaxStreams(4).setAudioAttributes(a).build();
        pool.setOnLoadCompleteListener((sp,id,status)->{if(status==0)loaded.add(id);});
        Context app=context.getApplicationContext();
        tapId=pool.load(app,R.raw.cadence_ui_tap,1);
        pageId=pool.load(app,R.raw.cadence_ui_page,1);
        backId=pool.load(app,R.raw.cadence_ui_back,1);
        saveId=pool.load(app,R.raw.cadence_ui_save,1);
        selectId=pool.load(app,R.raw.cadence_ui_select,1);
        startId=pool.load(app,R.raw.cadence_ui_start,1);
        completeId=pool.load(app,R.raw.cadence_ui_complete,1);
    }
    static void play(Context c,String event){
        init(c);
        int id="page".equals(event)?pageId:"back".equals(event)?backId:"save".equals(event)?saveId:"select".equals(event)?selectId:"start".equals(event)?startId:"complete".equals(event)?completeId:tapId;
        if(pool!=null&&id!=0&&loaded.contains(id))pool.play(id,0.24f,0.24f,1,0,1f);
    }
}
''',encoding="utf-8")
print("Cadence reliability, categories, scene artwork and audio restore pass applied.")
