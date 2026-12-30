# Rebuild after fixing Piper WAV header initialization.
# Rebuild with response-body diagnostics for hosted neural voice synthesis.
# Rebuild with stricter emulator startup and app smoke verification.
# Rebuild after aligning the required-answer gate with all nine onboarding steps.
# Rebuild after syntax correction in mandatory interview gate.
# Rebuild after aligning Shreya onboarding validation with the actual six-step interview.
# Trigger a clean rebuild after correcting the required neural voice endpoint test.
from pathlib import Path
import re
p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
def replace_method(src, signature, replacement):
    start=src.index(signature); brace=src.index("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise SystemExit("Method boundary missing: "+signature)
analysis=r'''    private void renderShreyaAnalysis(LinearLayout box){
        android.content.SharedPreferences a=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        String phone=a.getString("phone_time","Not answered"),pull=a.getString("distraction","Not answered"),window=a.getString("distraction_time","Not answered");
        String goal=a.getString("study_goal","Not answered"),pattern=a.getString("phone_pattern","Not answered"),recovery=a.getString("return_time","Not answered");
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);heading.setPadding(dp(15),dp(14),dp(15),dp(14));heading.setBackground(bg(0xff211a2b,18));
        heading.addView(txt("✦  FOCUS INTELLIGENCE",10,0xffd7b7ff,true));
        heading.addView(txt("Your habits, translated into action",19,WHITE,true),m(-1,-2,0,dp(5),0,4));
        heading.addView(txt("Five focused views · measured data is labelled separately from your answers.",10,MUTED,false));box.addView(heading,m(-1,-2,0,dp(4),0,10));
        android.widget.HorizontalScrollView scroll=new android.widget.HorizontalScrollView(this);scroll.setHorizontalScrollBarEnabled(false);
        LinearLayout tabs=new LinearLayout(this);tabs.setOrientation(LinearLayout.HORIZONTAL);scroll.addView(tabs,new android.widget.HorizontalScrollView.LayoutParams(-2,-2));box.addView(scroll,m(-1,-2,0,0,0,9));
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);box.addView(panel,m(-1,-2,0,0,0,10));
        String[] names={"Overview","Usage","Distractions","Reduction plan","Shreya's insights"};final int[] chosen={0};final Runnable[] render={null};
        render[0]=()->{
            tabs.removeAllViews();panel.removeAllViews();
            for(int i=0;i<names.length;i++){final int ix=i;TextView t=txt(names[i],10,i==chosen[0]?WHITE:0xffc9bfd3,true);t.setGravity(Gravity.CENTER);t.setPadding(dp(13),dp(10),dp(13),dp(10));t.setBackground(bg(i==chosen[0]?0xff5a3977:0xff292232,18));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,dp(39));lp.rightMargin=dp(6);tabs.addView(t,lp);t.setOnClickListener(v->{chosen[0]=ix;render[0].run();});}
            if(chosen[0]==0)shreyaOverviewTab(panel,phone,goal);
            else if(chosen[0]==1)shreyaUsageTab(panel,phone);
            else if(chosen[0]==2)shreyaDistractionTab(panel,pull,window,pattern,recovery);
            else if(chosen[0]==3)shreyaReductionTab(panel,pattern,window,goal);
            else shreyaInsightsTab(panel,phone,pull,window,goal,pattern,recovery);
        };render[0].run();
    }'''
s=replace_method(s,"    private void renderShreyaAnalysis(",analysis)
helpers=r'''
    private LinearLayout shreyaTabCard(String eyebrow,String title,String detail){
        LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(14),dp(13),dp(14),dp(13));c.setBackground(bg(0xff292232,16));
        c.addView(txt(eyebrow.toUpperCase(java.util.Locale.ROOT),9,0xffd7b7ff,true),m(-1,-2,0,0,0,6));
        c.addView(txt(title,17,WHITE,true),m(-1,-2,0,0,0,5));
        TextView body=txt(detail,11,0xffc9bfd3,false);body.setLineSpacing(dp(2),1f);c.addView(body);return c;
    }
    private long shreyaMeasuredUsage(long begin,long end){
        if(!shreyaUsageAllowed())return -1L;
        try{UsageStatsManager u=(UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);java.util.List<UsageStats> rows=u.queryUsageStats(UsageStatsManager.INTERVAL_DAILY,begin,end);long total=0;if(rows!=null)for(UsageStats x:rows)if(!getPackageName().equals(x.getPackageName())&&x.getLastTimeUsed()>=begin&&x.getFirstTimeStamp()<=end)total+=Math.max(0,x.getTotalTimeInForeground());return total;}catch(Exception e){return -1L;}
    }
    private void shreyaOverviewTab(LinearLayout p,String phone,String goal){
        long now=System.currentTimeMillis(),total=shreyaMeasuredUsage(now-7L*86400000L,now);
        if(total>=0){LinearLayout row=new LinearLayout(this);row.setOrientation(LinearLayout.HORIZONTAL);row.addView(shreyaMetric("DAILY AVG",formatDuration(total/7L),"ANDROID · 7 DAYS"),new LinearLayout.LayoutParams(0,-2,1));View gap=new View(this);row.addView(gap,new LinearLayout.LayoutParams(dp(7),1));row.addView(shreyaMetric("WEEK TOTAL",formatDuration(total),"MEASURED"),new LinearLayout.LayoutParams(0,-2,1));p.addView(row,m(-1,-2,0,0,0,9));}
        else p.addView(shreyaTabCard("Starting point","Your phone-use estimate: "+phone,"Self-reported. Enable Usage Access to see actual Android foreground-time data."),m(-1,-2,0,0,0,9));
        p.addView(shreyaTabCard("Your focus target",goal,"This is your chosen target, not measured focus time."),m(-1,-2,0,0,0,9));
        p.addView(shreyaTabCard("How Cadence helps","Measure → identify → intervene → compare","Usage shows where time goes. App allowances add boundaries, Blocks enforce the limits you choose, and Focus protects planned work."),m(-1,-2,0,0,0,9));
        p.addView(shreyaTabCard("Data quality","Measured ≠ estimated","Android foreground time is device telemetry. Your onboarding answers are self-reported. Cadence never labels all phone use as wasted time."),m(-1,-2,0,0,0,0));
    }
    private void shreyaUsageTab(LinearLayout p,String phone){
        if(!shreyaUsageAllowed()){p.addView(shreyaTabCard("Android Usage Access","Usage data is not connected","Current estimate: "+phone+". This is self-reported, not measured. Enable Usage Access to see app totals."),m(-1,-2,0,0,0,9));Button b=button("Enable Usage Access");b.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});p.addView(b,m(-1,dp(46),0,0,0,0));return;}
        p.addView(shreyaTabCard("Last 7 days","App foreground time","Ranked apps from Android UsageStats. These are device measurements, not estimates of productive time."),m(-1,-2,0,0,0,9));
        try{long now=System.currentTimeMillis();java.util.Map<String,UsageStats> map=((UsageStatsManager)getSystemService(USAGE_STATS_SERVICE)).queryAndAggregateUsageStats(now-7L*86400000L,now);java.util.List<UsageStats> rows=new java.util.ArrayList<>();if(map!=null)for(UsageStats x:map.values())if(x.getTotalTimeInForeground()>0&&!getPackageName().equals(x.getPackageName()))rows.add(x);java.util.Collections.sort(rows,(x,y)->Long.compare(y.getTotalTimeInForeground(),x.getTotalTimeInForeground()));int n=Math.min(8,rows.size());long max=n==0?1:rows.get(0).getTotalTimeInForeground();for(int i=0;i<n;i++){UsageStats x=rows.get(i);String label=x.getPackageName();try{label=getPackageManager().getApplicationLabel(getPackageManager().getApplicationInfo(label,0)).toString();}catch(Exception ignored){}LinearLayout c=shreyaTabCard("APP "+(i+1),label,formatDuration(x.getTotalTimeInForeground()));android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);bar.setMax(100);bar.setProgress((int)Math.max(1,x.getTotalTimeInForeground()*100L/max));bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffb58be8));c.addView(bar,m(-1,dp(5),0,dp(8),0,0));p.addView(c,m(-1,-2,0,0,0,6));}if(n==0)p.addView(shreyaTabCard("No history","Waiting for Android records","Check again after the device has collected usage history."),m(-1,-2,0,0,0,0));}catch(Exception e){p.addView(shreyaTabCard("Usage unavailable","Android did not return history","No measured app breakdown is shown."),m(-1,-2,0,0,0,0));}
    }
    private void shreyaDistractionTab(LinearLayout p,String pull,String window,String pattern,String recovery){
        p.addView(shreyaTabCard("Reported distraction",pull,"Source: your onboarding answer."),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("Likely time window",window,"Source: your answer, not inferred hourly telemetry."),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("Behaviour pattern",pattern,"A self-reported pattern used to select an intervention."),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("Return-to-task time",recovery,"Your estimate of how long it takes to resume after a distraction."),m(-1,-2,0,0,0,8));
    }
    private void shreyaReductionTab(LinearLayout p,String pattern,String window,String goal){
        String advice=pattern.startsWith("I keep scrolling")?"Set a modest daily allowance for short-form apps and choose a stopping point before opening them.":pattern.startsWith("I switch")?"Review your top distracting apps together; limiting only one may shift usage elsewhere.":pattern.startsWith("Notifications")?"Silence selected notifications during planned study blocks.":pattern.startsWith("I unlock")?"Add a deliberate pause before opening selected apps and keep your next task visible.":pattern.startsWith("I avoid")?"Define one tiny first action, then start a protected Focus session.":"Track your app and time patterns for one week before setting strict limits.";
        p.addView(shreyaTabCard("First intervention","Start with one change",advice),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("Focus target",goal,"Keep the target realistic and increase it only after consistency improves."),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("Best time to test",window,"Try the first experiment in this period and review after seven days."),m(-1,-2,0,0,0,8));
        Button blocks=button("Review app allowances in Blocks");blocks.setOnClickListener(v->show("blocks"));p.addView(blocks,m(-1,dp(46),0,0,0,7));
        Button focus=button("Open Focus");focus.setOnClickListener(v->show("focus"));p.addView(focus,m(-1,dp(46),0,0,0,0));
    }
    private void shreyaInsightsTab(LinearLayout p,String phone,String pull,String window,String goal,String pattern,String recovery){
        String note=pattern.startsWith("I keep scrolling")?"The main friction appears to be stopping when intended. A clear end-point and app allowance may help.":pattern.startsWith("I switch")?"Blocking one app may simply move the distraction. Consider a category-level plan.":pattern.startsWith("Notifications")?"Interruptions seem to be the trigger. Reduce notification exposure during planned work.":pattern.startsWith("I unlock")?"This sounds like automatic checking. Make the next task visible and add friction to selected apps.":pattern.startsWith("I avoid")?"Start with one small task to reduce the friction of getting back to work.":"Your trigger varies. Track which app and time window repeatedly interrupts your plan.";
        p.addView(shreyaTabCard("Shreya's annotation","The pattern I notice",note),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("First 7-day experiment","Protect one study window","Try one Focus session during "+window.toLowerCase(java.util.Locale.ROOT)+". Pick one task and review what interrupted you."),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("Your baseline","Keep the numbers honest","Phone use: "+phone+" (self-reported)\nMain distraction: "+pull+"\nFocus target: "+goal+"\nReturn-to-task estimate: "+recovery),m(-1,-2,0,0,0,8));
        p.addView(shreyaTabCard("Measure progress","Compare like with like","Compare seven-day Android foreground-time averages. Cadence should not claim a reduction until measured totals show one."),m(-1,-2,0,0,0,0));
    }
'''
if "private void shreyaOverviewTab" not in s:
    end=s.rfind("}")
    if end<0: raise SystemExit("CadenceActivity class boundary missing")
    support=""
    if "private boolean shreyaUsageAllowed(" not in s:
        support+=r'''    private boolean shreyaUsageAllowed(){try{android.app.AppOpsManager ops=(android.app.AppOpsManager)getSystemService(APP_OPS_SERVICE);int mode=ops.checkOpNoThrow(android.app.AppOpsManager.OPSTR_GET_USAGE_STATS,android.os.Process.myUid(),getPackageName());return mode==android.app.AppOpsManager.MODE_ALLOWED;}catch(Exception e){return false;}}
'''
    if "private LinearLayout shreyaMetric(" not in s:
        support+=r'''    private LinearLayout shreyaMetric(String label,String value,String source){LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(12),dp(12),dp(12),dp(12));c.setBackground(bg(0xff292232,16));c.addView(txt(label,9,0xffd7b7ff,true));c.addView(txt(value,19,WHITE,true),m(-1,-2,0,dp(5),0,3));c.addView(txt(source,8,MUTED,true));return c;}
'''
    s=s[:end]+support+helpers+"\n"+s[end:]
# This patch is limited to Shreya's analysis and her local data helpers.
if "FOCUS INTELLIGENCE" not in s or "shreyaUsageTab" not in s: raise SystemExit("Analytics tabs verification failed")
p.write_text(s)
print("Shreya Data Interpretation tabs installed")
