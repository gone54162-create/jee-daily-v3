from pathlib import Path
p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
if "renderShreyaOnboarding()" not in s:
 old='''        frame.postDelayed(()->{
            if(!isFinishing() && content==null) show("focus");
        },1800L);'''
 new='''        frame.postDelayed(()->{
            if(!isFinishing() && content==null){
                boolean done=getSharedPreferences("cadence_shreya",MODE_PRIVATE).getBoolean("completed",false);
                show(done?"focus":"shreya_onboarding");
            }
        },1800L);'''
 if old not in s: raise SystemExit("Splash routing anchor missing")
 s=s.replace(old,new,1)
 old='''        if(target.equals("focus")) { renderFocus(); }'''
 new='''        if(target.equals("shreya_onboarding")) { renderShreyaOnboarding(); }
        else if(target.equals("focus")) { renderFocus(); }'''
 if old not in s: raise SystemExit("Page router anchor missing")
 s=s.replace(old,new,1)
 method=r"""
    private void renderShreyaOnboarding(){
        nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(dp(18),dp(10),dp(18),dp(18));
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        int step=Math.max(0,Math.min(5,prefs.getInt("step",0)));
        LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setGravity(Gravity.CENTER_HORIZONTAL);
        ShreyaMascotView mascot=new ShreyaMascotView(this);
        LinearLayout.LayoutParams mlp=new LinearLayout.LayoutParams(dp(190),dp(190));mlp.gravity=Gravity.CENTER;mlp.bottomMargin=dp(5);box.addView(mascot,mlp);
        mascot.setScaleX(.88f);mascot.setScaleY(.88f);mascot.setAlpha(0f);mascot.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(550).start();
        android.animation.ObjectAnimator bob=android.animation.ObjectAnimator.ofFloat(mascot,"translationY",0f,-dp(5),0f);bob.setDuration(2400);bob.setRepeatCount(-1);bob.start();
        TextView name=txt("SHREYA",10,0xffd7b7ff,true);name.setGravity(Gravity.CENTER);name.setLetterSpacing(.24f);box.addView(name,m(-1,-2,0,0,0,3));
        TextView heading=txt(step==0?"Hey! I'm Shreya 💜":step==5?"Your phone-use snapshot":"Let's get to know you",22,WHITE,true);heading.setGravity(Gravity.CENTER);box.addView(heading,m(-1,-2,0,dp(5),0,7));
        String[] lines={"Welcome to Cadence! I'll help you understand your phone habits and make more room for what matters.","Roughly how much time do you spend on your phone each day?","What tends to pull your attention away most?","When do distractions usually catch you?","I can read Android app-usage totals with your permission. This does not let Cadence read your messages or what you watch.","Here's the usage snapshot Android makes available. It's information, not a judgement."};
        TextView speech=txt(lines[step],14,0xffe1d9e9,false);speech.setGravity(Gravity.CENTER);speech.setLineSpacing(dp(3),1f);box.addView(speech,m(-1,-2,0,0,0,13));
        if(step==1)shreyaOptions(box,prefs,"phone_time",new String[]{"Under 2 hours","2–4 hours","4–6 hours","6–8 hours","Over 8 hours","Not sure"});
        if(step==2)shreyaOptions(box,prefs,"distraction",new String[]{"Short videos","Social media","Games","Streaming","Messages","A mix of things"});
        if(step==3)shreyaOptions(box,prefs,"distraction_time",new String[]{"Morning","Afternoon","Evening","Late at night","No fixed pattern"});
        if(step==4){
            boolean allowed=shreyaUsageAllowed();
            TextView status=txt(allowed?"Usage Access is enabled.":"Usage Access is optional. You can continue without it.",12,allowed?0xff9ee6bd:0xffc9bdd7,true);status.setGravity(Gravity.CENTER);box.addView(status,m(-1,-2,0,dp(3),0,9));
            Button settings=button(allowed?"Review Usage Access":"Open Usage Access settings");settings.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});box.addView(settings,m(-1,dp(46),0,0,0,8));
        }
        if(step==5){
            TextView report=txt(shreyaReport(),13,0xffe9e0f1,true);report.setGravity(Gravity.CENTER);report.setLineSpacing(dp(4),1f);report.setPadding(dp(14),dp(13),dp(14),dp(13));report.setBackground(bg(0xff282033,18));box.addView(report,m(-1,-2,0,dp(4),0,10));
            TextView privacy=txt("Cadence won't block any app unless you choose it. You can change your focus goals and app choices later.",11,MUTED,false);privacy.setGravity(Gravity.CENTER);box.addView(privacy,m(-1,-2,0,0,0,8));
        }
        TextView progress=txt("STEP "+(step+1)+" OF 6",9,0xffa99ab9,true);progress.setGravity(Gravity.CENTER);box.addView(progress,m(-1,-2,0,dp(4),0,9));
        Button next=button(step==0?"Let's begin":step==5?"Enter Cadence":"Continue");next.setOnClickListener(v->{if(step==5){prefs.edit().putBoolean("completed",true).putInt("step",6).apply();show("focus");}else{prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");}});box.addView(next,m(-1,dp(50),0,0,0,7));
        TextView skip=txt("Skip introduction",11,MUTED,true);skip.setGravity(Gravity.CENTER);skip.setPadding(0,dp(9),0,dp(8));skip.setOnClickListener(v->{prefs.edit().putBoolean("completed",true).putInt("step",6).apply();show("focus");});box.addView(skip,m(-1,-2,0,0,0,0));
        content.addView(box,m(-1,-2,0,0,0,0));
    }
    private void shreyaOptions(LinearLayout box,android.content.SharedPreferences prefs,String key,String[] choices){
        String selected=prefs.getString(key,"");
        for(String value:choices){Button b=button((value.equals(selected)?"✓  ":"○  ")+value);b.setTextSize(13);b.setTextColor(value.equals(selected)?0xfff0dfff:WHITE);b.setBackground(bg(value.equals(selected)?0xff573773:0xff292431,13));b.setOnClickListener(v->{prefs.edit().putString(key,value).apply();show("shreya_onboarding");});box.addView(b,m(-1,dp(40),0,0,0,5));}
    }
    private boolean shreyaUsageAllowed(){
        try{AppOpsManager a=(AppOpsManager)getSystemService(APP_OPS_SERVICE);return a.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),getPackageName())==AppOpsManager.MODE_ALLOWED;}catch(Exception e){return false;}
    }
    private String shreyaReport(){
        if(!shreyaUsageAllowed())return "No measured usage data yet. You can enable Usage Access later in Android Settings and review your app usage in Cadence.";
        try{
            UsageStatsManager m=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);long end=System.currentTimeMillis(),start=end-7L*86400000L;
            java.util.List<UsageStats> data=m.queryUsageStats(UsageStatsManager.INTERVAL_DAILY,start,end);
            if(data==null||data.isEmpty())return "Android hasn't provided enough usage history yet. Check again after using your phone normally.";
            java.util.Map<String,Long> totals=new java.util.HashMap<>();long all=0;
            for(UsageStats u:data){long ms=Math.max(0,u.getTotalTimeInForeground());if(ms>0){totals.put(u.getPackageName(),totals.getOrDefault(u.getPackageName(),0L)+ms);all+=ms;}}
            if(all==0)return "No app-usage records were available for the last seven days. You can check again later.";
            java.util.List<java.util.Map.Entry<String,Long>> ranked=new java.util.ArrayList<>(totals.entrySet());ranked.sort((a,b)->Long.compare(b.getValue(),a.getValue()));
            StringBuilder out=new StringBuilder("Measured app foreground time · last 7 days\n\nDaily average: ").append(formatDuration(all/7L)).append("\n\nMost-used apps:");
            int shown=0;for(java.util.Map.Entry<String,Long> e:ranked){if(shown==4)break;try{String label=getPackageManager().getApplicationLabel(getPackageManager().getApplicationInfo(e.getKey(),0)).toString();out.append("\n• ").append(label).append(" — ").append(formatDuration(e.getValue()/7L)).append(" / day");shown++;}catch(Exception ignored){}}
            out.append("\n\nAndroid usage totals can vary by device and may not include every system activity.");return out.toString();
        }catch(Exception e){return "Cadence couldn't read the usage report right now. You can enable or review Usage Access later in Settings.";}
    }
    private final class ShreyaMascotView extends View{
        private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);private final android.graphics.RectF r=new android.graphics.RectF();
        ShreyaMascotView(Context c){super(c);setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
        private void circle(Canvas c,float x,float y,float rad,int color){p.setColor(color);p.setStyle(Paint.Style.FILL);p.clearShadowLayer();c.drawCircle(x,y,rad,p);}
        @Override protected void onDraw(Canvas c){super.onDraw(c);float k=Math.min(getWidth(),getHeight())/220f;c.save();c.translate((getWidth()-220*k)/2f,(getHeight()-220*k)/2f);c.scale(k,k);
            p.setColor(0x33200b35);c.drawOval( r.set(35,194,185,214)?r:r,p);
            // Soft seated purple body and oversized head.
            p.setColor(0xff8b50c7);p.setShadowLayer(12,0,3,0x997f35d1);c.drawRoundRect(48,105,172,199,54,54,p);p.clearShadowLayer();
            // Curly hair silhouette.
            int[] curls={0xff7138ad,0xff8548c4,0xff9a5bd2,0xff6b329e};for(int i=0;i<18;i++){double a=i*Math.PI*2/18.0;float x=110+(float)Math.cos(a)*72,y=82+(float)Math.sin(a)*62;circle(c,x,y,25,curls[i%4]);}
            circle(c,110,91,70,0xff9454cc);circle(c,110,103,58,0xffaa6bdd);
            // Forehead curls.
            for(int i=0;i<7;i++)circle(c,57+i*18,47+(i%2)*7,17,0xff7a3db4);
            // Face details.
            circle(c,80,96,13,0xff32164e);circle(c,140,96,13,0xff32164e);circle(c,80,96,9,0xffd9aaff);circle(c,140,96,9,0xffd9aaff);circle(c,80,96,5,0xff6e28b5);circle(c,140,96,5,0xff6e28b5);circle(c,83,92,3,Color.WHITE);circle(c,143,92,3,Color.WHITE);
            p.setColor(0xff51205e);p.setStrokeWidth(3);p.setStyle(Paint.Style.STROKE);c.drawArc(94,115,126,137,15,150,false,p);p.setStyle(Paint.Style.FILL);
            // Signature star marks.
            star(c,57,120,7);star(c,161,121,7);star(c,110,165,6);
            c.restore();
        }
        private void star(Canvas c,float x,float y,float z){android.graphics.Path path=new android.graphics.Path();for(int i=0;i<10;i++){double a=-Math.PI/2+i*Math.PI/5;float rr=i%2==0?z:z*.42f;float px=x+(float)Math.cos(a)*rr,py=y+(float)Math.sin(a)*rr;if(i==0)path.moveTo(px,py);else path.lineTo(px,py);}path.close();p.setColor(0xffffd4ff);p.setShadowLayer(8,0,0,0xffd58cff);c.drawPath(path,p);p.clearShadowLayer();}
    }
"""
 anchor='''        private void renderFocus() {'''
 if anchor not in s: raise SystemExit("Focus renderer insertion anchor missing")
 s=s.replace(anchor,method+"\n"+anchor,1)
p.write_text(s)
# Ensure the feature is included once in the build and version is advanced.
g=Path("app/build.gradle"); t=g.read_text()
import re
t,n=re.subn(r'versionCode\s+\d+','versionCode 28',t,count=1)
t2,n2=re.subn(r"versionName\s+'[^']+'","versionName '1.27'",t,count=1)
if n!=1 or n2!=1: raise SystemExit("Version markers not found")
g.write_text(t2)
for token in ['renderShreyaOnboarding()','shreyaUsageAllowed()','shreyaReport()','ShreyaMascotView','shreya_onboarding']:
 if token not in s: raise SystemExit("Missing onboarding integration: "+token)
print("Shreya onboarding applied; version 1.27.")
