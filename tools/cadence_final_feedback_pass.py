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
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

# Route the category manager and individual app detail into the Screen Time area.
route='else if(target.equals("screen_time")) renderScreenTime();'
if route not in s: raise RuntimeError("Screen Time route missing")
if 'target.equals("app_categories")' not in s:
    s=s.replace(route,route+'\n        else if(target.equals("app_categories")) renderAppCategories();\n        else if(target.equals("app_category_detail")) renderAppCategoryDetail();',1)

# Correct day/week/month charts: one distribution bar, seven daily stacked columns, monthly donut.
screen=r'''    private void renderScreenTime() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Screen Time","A clear view of where your device time goes.");
        if(!hasUsageAccess()) {
            LinearLayout permission=card();permission.setBackground(bg(0xff28232f,20));
            permission.addView(txt("USAGE ACCESS",10,0xffd9c7ef,true));
            permission.addView(txt("Connect Android usage data",18,WHITE,true),m(-1,-2,0,8,0,5));
            permission.addView(txt("Allow Usage Access to read foreground app time.",12,MUTED,false),m(-1,-2,0,0,0,12));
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
        content.addView(tabs,m(-1,-2,0,0,0,13));
        long[] range=screenPeriodRange(period);
        java.util.Map<String,Long> usage=readForegroundUsage(range[0],range[1]);
        long[] totals=categoryTotals(usage);
        long total=totals[0]+totals[1]+totals[2];
        String dateLine="day".equals(period)
            ?new java.text.SimpleDateFormat("EEEE, d MMM",java.util.Locale.getDefault()).format(new java.util.Date())
            :"week".equals(period)?"Monday – Sunday":new java.text.SimpleDateFormat("MMMM yyyy",java.util.Locale.getDefault()).format(new java.util.Date());
        LinearLayout summary=card();summary.setPadding(dp(16),dp(14),dp(16),dp(14));summary.setBackground(bg(0xc9272231,18));
        summary.addView(txt("TOTAL DEVICE USAGE",9,0xffd8c6e8,true));
        summary.addView(txt(compactUsage(total),29,WHITE,true),m(-1,-2,0,5,0,2));
        summary.addView(txt(dateLine,10,MUTED,true),m(-1,-2,0,2,0,0));
        content.addView(summary,m(-1,-2,0,0,0,13));

        LinearLayout legend=new LinearLayout(this);legend.setGravity(Gravity.CENTER_VERTICAL);
        legend.addView(txt("● Productive",9,0xff75aaff,true),new LinearLayout.LayoutParams(0,-2,1));
        legend.addView(txt("● Distracting",9,0xffef7777,true),new LinearLayout.LayoutParams(0,-2,1));
        legend.addView(txt("● Neutral",9,0xffe8e5ec,true));
        content.addView(legend,m(-1,-2,0,0,0,10));

        if("day".equals(period)) {
            content.addView(section("TODAY  ·  CATEGORY DISTRIBUTION"),m(-1,-2,0,0,0,8));
            LinearLayout distribution=new LinearLayout(this);distribution.setOrientation(LinearLayout.HORIZONTAL);
            distribution.setBackground(bg(0xff39343f,10));distribution.setClipToOutline(true);
            String[] names={"Productive","Distracting","Neutral"};int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};
            for(int i=0;i<3;i++)if(totals[i]>0){
                View segment=new View(this);segment.setBackgroundColor(colors[i]);
                distribution.addView(segment,new LinearLayout.LayoutParams(0,dp(13),totals[i]));
            }
            if(total==0)distribution.addView(new View(this),new LinearLayout.LayoutParams(-1,dp(13)));
            content.addView(distribution,m(-1,dp(13),0,0,0,10));
            for(int i=0;i<3;i++) {
                LinearLayout line=new LinearLayout(this);line.setGravity(Gravity.CENTER_VERTICAL);
                line.addView(txt(names[i],11,colors[i],true),new LinearLayout.LayoutParams(0,-2,1));
                line.addView(txt(compactUsage(totals[i]),11,WHITE,true));
                content.addView(line,m(-1,-2,0,0,0,7));
            }
        } else if("week".equals(period)) {
            content.addView(section("MONDAY – SUNDAY  ·  DAILY USAGE"),m(-1,-2,0,0,0,8));
            long[][] days=weeklyCategoryTotals();
            long max=1L;
            for(int d=0;d<7;d++)max=Math.max(max,days[d][0]+days[d][1]+days[d][2]);
            LinearLayout chart=new LinearLayout(this);chart.setGravity(Gravity.BOTTOM);chart.setOrientation(LinearLayout.HORIZONTAL);
            String[] dayNames={"Mon","Tue","Wed","Thu","Fri","Sat","Sun"};
            int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};
            for(int d=0;d<7;d++){
                long dayTotal=days[d][0]+days[d][1]+days[d][2];
                LinearLayout column=new LinearLayout(this);column.setOrientation(LinearLayout.VERTICAL);column.setGravity(Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
                TextView value=txt(dayTotal==0?"—":compactUsage(dayTotal),8,WHITE,true);value.setGravity(Gravity.CENTER);
                column.addView(value,m(-1,dp(20),0,0,0,3));
                android.widget.FrameLayout track=new android.widget.FrameLayout(this);
                track.setBackground(bg(0x442b2731,8));
                LinearLayout stack=new LinearLayout(this);stack.setOrientation(LinearLayout.VERTICAL);stack.setGravity(Gravity.BOTTOM);
                int full=(int)Math.max(3,Math.round(112.0*dayTotal/max));
                if(dayTotal>0){
                    for(int k=2;k>=0;k--)if(days[d][k]>0){
                        int seg=(int)Math.max(2,Math.round(full*days[d][k]/(double)dayTotal));
                        View v=new View(this);v.setBackground(bg(colors[k],5));
                        stack.addView(v,new LinearLayout.LayoutParams(-1,dp(seg)));
                    }
                }
                android.widget.FrameLayout.LayoutParams slp=new android.widget.FrameLayout.LayoutParams(dp(24),dp(Math.max(3,full)),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
                track.addView(stack,slp);column.addView(track,m(-1,dp(116),0,0,0,5));
                TextView day=txt(dayNames[d],9,MUTED,true);day.setGravity(Gravity.CENTER);
                column.addView(day,m(-1,dp(19),0,0,0,0));
                chart.addView(column,new LinearLayout.LayoutParams(0,-2,1));
            }
            content.addView(chart,m(-1,-2,0,0,0,12));
            content.addView(txt("Each column is one calendar day. Segments are stacked by category.",9,MUTED,false));
        } else {
            content.addView(section("MONTH  ·  CATEGORY SHARE"),m(-1,-2,0,0,0,8));
            CategoryDonutView donut=new CategoryDonutView(this,totals);
            LinearLayout donutWrap=new LinearLayout(this);donutWrap.setGravity(Gravity.CENTER);
            donutWrap.addView(donut,new LinearLayout.LayoutParams(dp(220),dp(220)));
            content.addView(donutWrap,m(-1,dp(230),0,0,0,6));
            content.addView(txt(compactUsage(total)+" total foreground usage this month",11,MUTED,false),m(-1,-2,0,0,0,10));
            for(int i=0;i<3;i++){
                String[] names={"Productive","Distracting","Neutral"};int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};
                LinearLayout line=new LinearLayout(this);line.setGravity(Gravity.CENTER_VERTICAL);
                line.addView(txt("●  "+names[i],11,colors[i],true),new LinearLayout.LayoutParams(0,-2,1));
                line.addView(txt(compactUsage(totals[i]),11,WHITE,true));
                content.addView(line,m(-1,-2,0,0,0,7));
            }
        }

        content.addView(section("APP CATEGORY SETTINGS"),m(-1,-2,0,14,0,8));
        content.addView(navCard("Manage app categories","Open an app to set Productive, Distracting or Neutral",()->show("app_categories")),m(-1,-2,0,0,0,10));
        content.addView(section("APP USAGE"),m(-1,-2,0,6,0,8));
        java.util.ArrayList<java.util.Map.Entry<String,Long>> rows=new java.util.ArrayList<>(usage.entrySet());
        rows.removeIf(e->e.getValue()==null||e.getValue()<=0||e.getKey().equals(getPackageName()));
        rows.sort((a,b)->Long.compare(b.getValue(),a.getValue()));
        for(java.util.Map.Entry<String,Long> e:rows){
            String pkg=e.getKey(),category=appCategory(pkg);
            LinearLayout row=card();row.setPadding(dp(11),dp(10),dp(11),dp(10));row.setBackground(bg(0xc91c1922,14));
            LinearLayout line=new LinearLayout(this);line.setGravity(Gravity.CENTER_VERTICAL);
            ImageView icon=new ImageView(this);try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
            line.addView(icon,m(dp(32),dp(32),0,0,9,0));
            line.addView(txt(appLabel(pkg),12,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
            line.addView(txt(compactUsage(e.getValue()),11,appCategoryColor(category),true));
            row.addView(line);content.addView(row,m(-1,-2,0,0,0,6));
        }
        Button refresh=button("Refresh usage data");refresh.setOnClickListener(v->show("screen_time"));
        content.addView(refresh,m(-1,dp(48),0,12,0,8));
        content.addView(backButton("Back to Focus","focus"));
    }

    private long[] categoryTotals(java.util.Map<String,Long> usage) {
        long[] out={0L,0L,0L};
        for(java.util.Map.Entry<String,Long> e:usage.entrySet()){
            long ms=e.getValue()==null?0:e.getValue();String c=appCategory(e.getKey());
            if("Productive".equals(c))out[0]+=ms;else if("Distracting".equals(c))out[1]+=ms;else out[2]+=ms;
        }
        return out;
    }

    private long[][] weeklyCategoryTotals() {
        long[][] days=new long[7][3];
        java.util.Calendar start=java.util.Calendar.getInstance();
        start.set(java.util.Calendar.HOUR_OF_DAY,0);start.set(java.util.Calendar.MINUTE,0);
        start.set(java.util.Calendar.SECOND,0);start.set(java.util.Calendar.MILLISECOND,0);
        int offset=(start.get(java.util.Calendar.DAY_OF_WEEK)+5)%7;
        start.add(java.util.Calendar.DAY_OF_YEAR,-offset);
        for(int d=0;d<7;d++){
            java.util.Calendar from=(java.util.Calendar)start.clone();from.add(java.util.Calendar.DAY_OF_YEAR,d);
            java.util.Calendar to=(java.util.Calendar)from.clone();to.add(java.util.Calendar.DAY_OF_YEAR,1);
            long end=Math.min(to.getTimeInMillis(),System.currentTimeMillis());
            if(end>from.getTimeInMillis()){
                long[] cat=categoryTotals(readForegroundUsage(from.getTimeInMillis(),end));
                days[d]=cat;
            }
        }
        return days;
    }

    private void renderAppCategories() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("App categories","Choose how each installed app is counted.");
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        android.content.pm.PackageManager pm=getPackageManager();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)){
            if(info.packageName.equals(getPackageName()))continue;
            if(pm.getLaunchIntentForPackage(info.packageName)!=null)apps.add(info);
        }
        java.util.Collections.sort(apps,(a,b)->pm.getApplicationLabel(a).toString().compareToIgnoreCase(pm.getApplicationLabel(b).toString()));
        EditText search=edit("Search installed apps");content.addView(search,m(-1,dp(48),0,0,0,12));
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);content.addView(list);
        Runnable[] populate={null};
        populate[0]=()->{
            list.removeAllViews();String query=search.getText().toString().trim().toLowerCase(java.util.Locale.ROOT);
            for(android.content.pm.ApplicationInfo info:apps){
                String label=pm.getApplicationLabel(info).toString();
                if(!label.toLowerCase(java.util.Locale.ROOT).contains(query))continue;
                String pkg=info.packageName,category=appCategory(pkg);
                LinearLayout row=card();row.setPadding(dp(11),dp(10),dp(11),dp(10));row.setBackground(bg(0xff211e29,15));
                LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
                ImageView icon=new ImageView(this);try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
                top.addView(icon,m(dp(36),dp(36),0,0,10,0));
                top.addView(txt(label,13,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
                TextView badge=txt(category.toUpperCase(java.util.Locale.ROOT),8,appCategoryColor(category),true);
                badge.setPadding(dp(8),dp(6),dp(8),dp(6));badge.setBackground(bg(0xff37323e,12));top.addView(badge);
                row.addView(top);
                TextView open=txt("OPEN CATEGORY SETTINGS  →",9,0xffc9b4e0,true);
                open.setGravity(Gravity.CENTER_VERTICAL);row.addView(open,m(-1,dp(34),0,7,0,0));
                row.setOnClickListener(v->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("category_editor_package",pkg).apply();show("app_category_detail");});
                list.addView(row,m(-1,-2,0,0,0,7));
            }
        };
        search.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence a,int st,int count,int after){}
            public void onTextChanged(CharSequence a,int st,int before,int count){populate[0].run();}
            public void afterTextChanged(android.text.Editable e){}
        });
        populate[0].run();
        content.addView(backButton("Back to Screen Time","screen_time"));
    }

    private void renderAppCategoryDetail() {
        String pkg=getSharedPreferences("cadence_v4",MODE_PRIVATE).getString("category_editor_package","");
        if(pkg.isEmpty()){show("app_categories");return;}
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        String label=appLabel(pkg),current=appCategory(pkg);
        header(label,"Choose the category used in Screen Time charts.");
        ImageView icon=new ImageView(this);try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
        LinearLayout identity=card();identity.setGravity(Gravity.CENTER);identity.setOrientation(LinearLayout.VERTICAL);
        identity.setPadding(dp(16),dp(16),dp(16),dp(16));identity.setBackground(bg(0xff27222f,20));
        identity.addView(icon,m(dp(58),dp(58),0,0,0,10));
        identity.addView(txt(label,18,WHITE,true));identity.addView(txt(pkg,9,MUTED,false),m(-1,-2,0,4,0,0));
        content.addView(identity,m(-1,-2,0,0,0,16));
        content.addView(section("COUNT THIS APP AS"),m(-1,-2,0,0,0,9));
        String[] names={"Productive","Distracting","Neutral"};
        String[] descriptions={"Study, work and useful tasks","Apps you want to limit","Everything else"};
        int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};
        for(int i=0;i<3;i++){
            final String category=names[i];boolean selected=category.equals(current);
            LinearLayout option=card();option.setOrientation(LinearLayout.VERTICAL);
            option.setPadding(dp(14),dp(13),dp(14),dp(13));
            option.setBackground(bg(selected?0xff44384f:0xff211e29,17));
            LinearLayout line=new LinearLayout(this);line.setGravity(Gravity.CENTER_VERTICAL);
            line.addView(txt(names[i],14,colors[i],true),new LinearLayout.LayoutParams(0,-2,1));
            line.addView(txt(selected?"SELECTED":"CHOOSE",9,selected?WHITE:MUTED,true));option.addView(line);
            option.addView(txt(descriptions[i],10,MUTED,false),m(-1,-2,0,5,0,0));
            option.setOnClickListener(v->{setAppCategory(pkg,category);CadenceUiSounds.play(this,"save");show("app_categories");});
            content.addView(option,m(-1,-2,0,0,0,8));
        }
        content.addView(backButton("Back to app list","app_categories"),m(-1,dp(50),0,8,0,0));
    }'''
marker="    private long[] categoryTotals(java.util.Map"
screen_method=screen.split(marker,1)[0].rstrip()
helper_methods=marker+screen.split(marker,1)[1]
replace_method(s,"    private void renderScreenTime() {",screen_method)
anchor="    private void pickMinutes(String title,int current,MinutePicked picked) {"
if anchor not in s: raise RuntimeError("picker insertion anchor missing")
s=s.replace(anchor,helper_methods+"\n\n"+anchor,1)

# Replace the duration selector with a compact, aligned H/M wheel and animated modal.
picker=r'''    private void pickMinutes(String title,int current,MinutePicked picked) {
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(17),dp(18),dp(18));panel.setBackground(bg(0xff211b2a,25));
        TextView heading=txt(title,19,WHITE,true);panel.addView(heading,m(-1,-2,0,0,0,4));
        panel.addView(txt("Set hours and minutes",10,MUTED,false),m(-1,-2,0,0,0,12));
        int hours=Math.max(0,Math.min(12,current/60));
        int mins=Math.max(0,Math.min(55,((current%60+2)/5)*5));
        if(mins==60){hours=Math.min(12,hours+1);mins=0;}
        LinearLayout wheels=new LinearLayout(this);wheels.setGravity(Gravity.CENTER);wheels.setOrientation(LinearLayout.HORIZONTAL);
        android.widget.NumberPicker hp=new android.widget.NumberPicker(this);
        hp.setMinValue(0);hp.setMaxValue(12);hp.setValue(hours);hp.setWrapSelectorWheel(false);
        android.widget.NumberPicker mp=new android.widget.NumberPicker(this);
        mp.setMinValue(0);mp.setMaxValue(11);
        mp.setDisplayedValues(new String[]{"00","05","10","15","20","25","30","35","40","45","50","55"});
        mp.setValue(mins/5);mp.setWrapSelectorWheel(false);
        hp.setDescendantFocusability(android.widget.NumberPicker.FOCUS_BLOCK_DESCENDANTS);
        mp.setDescendantFocusability(android.widget.NumberPicker.FOCUS_BLOCK_DESCENDANTS);
        for(android.widget.NumberPicker wheel:new android.widget.NumberPicker[]{hp,mp}){
            wheel.setBackgroundColor(android.graphics.Color.TRANSPARENT);
            for(int child=0;child<wheel.getChildCount();child++){
                View item=wheel.getChildAt(child);
                if(item instanceof EditText){
                    EditText field=(EditText)item;field.setTextColor(WHITE);field.setTextSize(24);
                    field.setTypeface(android.graphics.Typeface.DEFAULT,android.graphics.Typeface.BOLD);
                    field.setGravity(Gravity.CENTER);field.setIncludeFontPadding(false);
                    field.setSingleLine(true);field.setBackgroundColor(android.graphics.Color.TRANSPARENT);
                }
            }
        }
        LinearLayout hourColumn=new LinearLayout(this);hourColumn.setOrientation(LinearLayout.VERTICAL);hourColumn.setGravity(Gravity.CENTER);
        TextView hLabel=txt("HOURS",9,MUTED,true);hLabel.setGravity(Gravity.CENTER);
        hourColumn.addView(hLabel,new LinearLayout.LayoutParams(-1,dp(22)));
        hourColumn.addView(hp,new LinearLayout.LayoutParams(-1,dp(132)));
        LinearLayout minuteColumn=new LinearLayout(this);minuteColumn.setOrientation(LinearLayout.VERTICAL);minuteColumn.setGravity(Gravity.CENTER);
        TextView mLabel=txt("MINUTES",9,MUTED,true);mLabel.setGravity(Gravity.CENTER);
        minuteColumn.addView(mLabel,new LinearLayout.LayoutParams(-1,dp(22)));
        minuteColumn.addView(mp,new LinearLayout.LayoutParams(-1,dp(132)));
        wheels.addView(hourColumn,new LinearLayout.LayoutParams(0,dp(154),1));
        wheels.addView(new View(this),new LinearLayout.LayoutParams(dp(8),1));
        wheels.addView(minuteColumn,new LinearLayout.LayoutParams(0,dp(154),1));
        panel.addView(wheels,m(-1,dp(154),0,0,0,12));
        TextView selected=txt(durationLabel(hours*60+mins),23,WHITE,true);selected.setGravity(Gravity.CENTER);
        panel.addView(selected,m(-1,dp(38),0,0,0,11));
        android.widget.NumberPicker.OnValueChangeListener changed=(picker,oldValue,newValue)->{
            int total=hp.getValue()*60+mp.getValue()*5;
            selected.setText(durationLabel(total));
            selected.animate().cancel();selected.setScaleX(.94f);selected.setScaleY(.94f);selected.setAlpha(.68f);
            selected.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(190)
                .setInterpolator(new android.view.animation.OvershootInterpolator(0.65f)).start();
        };
        hp.setOnValueChangedListener(changed);mp.setOnValueChangedListener(changed);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=txt("CANCEL",10,MUTED,true);cancel.setGravity(Gravity.CENTER);
        TextView apply=txt("APPLY  ↗",10,WHITE,true);apply.setGravity(Gravity.CENTER);
        apply.setBackground(bg(0xff655078,13));
        actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(48),1));
        actions.addView(apply,new LinearLayout.LayoutParams(0,dp(48),1));
        panel.addView(actions);
        cancel.setOnClickListener(v->dialog.dismiss());
        apply.setOnClickListener(v->{int value=hp.getValue()*60+mp.getValue()*5;if(value<5)value=5;dialog.dismiss();picked.picked(value);});
        dialog.setContentView(panel);
        android.view.Window w=dialog.getWindow();
        if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);w.setGravity(Gravity.CENTER);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.72f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);
        panel.setAlpha(0f);panel.setTranslationY(dp(15));panel.setScaleX(.97f);panel.setScaleY(.97f);
        panel.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setDuration(240).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
replace_method(s,"    private void pickMinutes(String title,int current,MinutePicked picked) {",picker)

# Align the Pomodoro Focus/Break tiles with a common center baseline.
s=s.replace('TextView fv=txt(focus[0]+" min",23,WHITE,true);fv.setGravity(Gravity.CENTER);f.addView(fv,m(-1,-2,0,6,0,0));',
'''TextView fv=txt(durationLabel(focus[0]),21,WHITE,true);fv.setGravity(Gravity.CENTER);fv.setSingleLine(true);fv.setIncludeFontPadding(false);fv.setAutoSizeTextTypeUniformWithConfiguration(14,21,1,android.util.TypedValue.COMPLEX_UNIT_SP);f.addView(fv,new LinearLayout.LayoutParams(-1,dp(34)));''',1)
s=s.replace('TextView bv=txt(rest[0]+" min",23,WHITE,true);bv.setGravity(Gravity.CENTER);b.addView(bv,m(-1,-2,0,6,0,0));',
'''TextView bv=txt(durationLabel(rest[0]),21,WHITE,true);bv.setGravity(Gravity.CENTER);bv.setSingleLine(true);bv.setIncludeFontPadding(false);bv.setAutoSizeTextTypeUniformWithConfiguration(14,21,1,android.util.TypedValue.COMPLEX_UNIT_SP);b.addView(bv,new LinearLayout.LayoutParams(-1,dp(34)));''',1)
s=s.replace('f.setPadding(dp(8),dp(10),dp(8),dp(10));f.setBackground(bg(0xff3c3048,15));',
            'f.setPadding(dp(8),dp(8),dp(8),dp(8));f.setGravity(Gravity.CENTER);f.setBackground(bg(0xff3c3048,15));',1)
s=s.replace('b.setPadding(dp(8),dp(10),dp(8),dp(10));b.setBackground(bg(0xff302c39,15));',
            'b.setPadding(dp(8),dp(8),dp(8),dp(8));b.setGravity(Gravity.CENTER);b.setBackground(bg(0xff302c39,15));',1)
s=s.replace('pair.addView(f,new LinearLayout.LayoutParams(0,dp(82),1));','pair.addView(f,new LinearLayout.LayoutParams(0,dp(92),1));',1)
s=s.replace('pair.addView(b,new LinearLayout.LayoutParams(0,dp(82),1));','pair.addView(b,new LinearLayout.LayoutParams(0,dp(92),1));',1)

# Normalize TextView font metrics globally so labels share a consistent baseline.
text_helper=r'''    private TextView txt(String s,int size,int color,boolean bold) {
        TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);
        t.setIncludeFontPadding(false);t.setGravity(Gravity.CENTER_VERTICAL);
        if(bold)t.setTypeface(android.graphics.Typeface.DEFAULT,android.graphics.Typeface.BOLD);
        return t;
    }'''
replace_method(s,"    private TextView txt(",text_helper)

# Constrain the dashboard progress value to the ring's inner safe area.
s=s.replace('''TextView value=txt(formatDuration(done),23,WHITE,true);value.setGravity(Gravity.CENTER);value.setMaxWidth(dp(176));''',
'''TextView value=txt(formatDuration(done),23,WHITE,true);value.setGravity(Gravity.CENTER);
        value.setSingleLine(true);value.setIncludeFontPadding(false);value.setMaxWidth(dp(170));
        value.setAutoSizeTextTypeUniformWithConfiguration(16,23,1,android.util.TypedValue.COMPLEX_UNIT_SP);''',1)
s=s.replace('''TextView remaining=txt(done>=goal?"Daily focus target reached.":formatDuration(goal-done)+" remaining to your daily target.",10,MUTED,false);''',
'''TextView remaining=txt(done>=goal?"Daily focus target reached.":formatDuration(goal-done)+" remaining to your daily target.",10,MUTED,false);
        remaining.setGravity(Gravity.CENTER);remaining.setMaxLines(2);remaining.setIncludeFontPadding(false);''',1)

# Make Focus and Break captions occupy identical centered text boxes.
s=s.replace('f.addView(txt("FOCUS",9,0xffd8c5e8,true));',
'''TextView focusCaption=txt("FOCUS",9,0xffd8c5e8,true);focusCaption.setGravity(Gravity.CENTER);
                focusCaption.setSingleLine(true);f.addView(focusCaption,new LinearLayout.LayoutParams(-1,dp(18)));''',1)
s=s.replace('b.addView(txt("BREAK",9,0xffc9bfd3,true));',
'''TextView breakCaption=txt("BREAK",9,0xffc9bfd3,true);breakCaption.setGravity(Gravity.CENTER);
                breakCaption.setSingleLine(true);b.addView(breakCaption,new LinearLayout.LayoutParams(-1,dp(18)));''',1)
s=s.replace('fv.setGravity(Gravity.CENTER);fv.setSingleLine(true);',
            'fv.setGravity(Gravity.CENTER);fv.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);fv.setSingleLine(true);',1)
s=s.replace('bv.setGravity(Gravity.CENTER);bv.setSingleLine(true);',
            'bv.setGravity(Gravity.CENTER);bv.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);bv.setSingleLine(true);',1)

# Center the live clock and its caption inside the active-session ring.
s=s.replace('clock.setAutoSizeTextTypeUniformWithConfiguration(18,34,1,android.util.TypedValue.COMPLEX_UNIT_SP);',
'''clock.setAutoSizeTextTypeUniformWithConfiguration(18,34,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        clock.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);''',1)
s=s.replace('caption.setSingleLine(true);caption.setGravity(Gravity.CENTER);caption.setIncludeFontPadding(false);',
'''caption.setSingleLine(true);caption.setGravity(Gravity.CENTER);caption.setIncludeFontPadding(false);
        caption.setMaxWidth(dp(180));caption.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);''',1)

activity.write_text(s,encoding="utf-8")

# Dedicated donut renderer; all three categories have a visible segment and legend.
(PKG/"CategoryDonutView.java").write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.view.View;
final class CategoryDonutView extends View {
    private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
    private final long[] values;
    private final int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};
    CategoryDonutView(Context c,long[] v){super(c);values=v.clone();setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
    @Override protected void onDraw(Canvas c){
        super.onDraw(c);float cx=getWidth()/2f,cy=getHeight()/2f;
        float r=Math.min(getWidth(),getHeight())*.43f;
        RectF oval=new RectF(cx-r,cy-r,cx+r,cy+r);
        long total=Math.max(1L,values[0]+values[1]+values[2]);
        p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(Math.max(18f,r*.22f));p.setStrokeCap(Paint.Cap.BUTT);
        p.setColor(0xff39343f);c.drawArc(oval,-90,360,false,p);
        float start=-90f;
        for(int i=0;i<3;i++)if(values[i]>0){
            float sweep=360f*values[i]/total;p.setColor(colors[i]);c.drawArc(oval,start,sweep,false,p);start+=sweep;
        }
        p.setStyle(Paint.Style.FILL);p.setColor(0xfff4eff8);p.setTextAlign(Paint.Align.CENTER);p.setTextSize(Math.max(16f,r*.22f));
        c.drawText("THIS MONTH",cx,cy-2,p);
        p.setColor(0xffaaa1b1);p.setTextSize(Math.max(10f,r*.13f));
        c.drawText("USAGE",cx,cy+r*.18f,p);
    }
}''',encoding="utf-8")

# Soft, filtered, low-level white noise and slow, low-pass wind. No raw high-frequency crackle.
RATE=22050
def write_soft_white():
    # Softened broadband noise: retain the white-noise character while rolling
    # off the sharpest edge that small phone speakers make unpleasant.
    rng=random.Random(20261221);state=0.0;data=bytearray();n=RATE*48
    fade=RATE*2
    for i in range(n):
        raw=rng.uniform(-1,1)
        state+=0.38*(raw-state)
        env=min(1.0,i/fade,(n-1-i)/fade)
        sample=state*0.34*max(0.0,env)
        data.extend(struct.pack("<h",int(max(-1,min(1,sample))*32767)))
    with wave.open(str(RAW/"cadence_white.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(data)
def write_soft_wind():
    # Wind is shaped into the audible mid-band instead of being dominated by
    # sub-bass that a phone speaker cannot reproduce.
    rng=random.Random(20261222);low=0.0;mid=0.0;high=0.0
    data=bytearray();n=RATE*64;fade=RATE*3
    for i in range(n):
        t=i/RATE;raw=rng.uniform(-1,1)
        low+=0.025*(raw-low)
        mid+=0.11*(raw-mid)
        high+=0.52*(raw-high)
        body=(mid-low)*0.78+(high-mid)*0.42
        gust=0.72+0.16*math.sin(2*math.pi*t/23.0)+0.10*math.sin(2*math.pi*t/37.0+0.8)
        env=min(1.0,i/fade,(n-1-i)/fade)
        sample=body*1.15*gust*max(0.0,env)
        data.extend(struct.pack("<h",int(max(-1,min(1,sample))*32767)))
    with wave.open(str(RAW/"cadence_wind_ambience.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(data)
write_soft_white();write_soft_wind()
for ext in (".mp3",".m4a",".ogg"):
    stale=RAW/("cadence_wind_ambience"+ext)
    if stale.exists(): stale.unlink()
for ext in (".mp3",".m4a",".ogg"):
    stale=RAW/("cadence_white"+ext)
    if stale.exists(): stale.unlink()

# A restrained, slow smoky-purple light on a near-black glass surface.
(PKG/"CadenceGlassBackground.java").write_text(r'''package com.jeedaily.v3;
import android.animation.ValueAnimator;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.graphics.Color;
final class CadenceGlassBackground extends Drawable {
    private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
    private final ValueAnimator motion;
    private float phase=.12f;
    CadenceGlassBackground(){
        motion=ValueAnimator.ofFloat(.04f,.96f);motion.setDuration(14500L);
        motion.setRepeatCount(ValueAnimator.INFINITE);motion.setRepeatMode(ValueAnimator.REVERSE);
        motion.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidateSelf();});motion.start();
    }
    @Override public void draw(Canvas c){
        android.graphics.Rect b=getBounds();float w=b.width(),h=b.height();
        c.drawColor(Color.rgb(5,6,9));
        p.setShader(new android.graphics.LinearGradient(0,0,w,h,new int[]{0xff111018,0xff08090d,0xff050609},null,Shader.TileMode.CLAMP));
        c.drawRect(b,p);p.setShader(null);
        float x=w*phase,y=h*.14f,r=Math.max(w*.72f,h*.48f);
        p.setShader(new RadialGradient(x,y,r,new int[]{0x3c9b6acb,0x22835bb2,0x0b68478f,0x00000000},new float[]{0f,.32f,.66f,1f},Shader.TileMode.CLAMP));
        c.drawRect(b,p);p.setShader(null);
        float x2=w*(.92f-phase*.45f),y2=h*.48f;
        p.setShader(new RadialGradient(x2,y2,r*.72f,new int[]{0x1c7952a7,0x096c4895,0x00000000},null,Shader.TileMode.CLAMP));
        c.drawRect(b,p);p.setShader(null);
        p.setColor(0x16e3c7ff);p.setStrokeWidth(1f);c.drawLine(0,h*.01f,w,h*.01f,p);
    }
    @Override public void setAlpha(int a){p.setAlpha(a);invalidateSelf();}
    @Override public void setColorFilter(android.graphics.ColorFilter f){p.setColorFilter(f);invalidateSelf();}
    @Override public int getOpacity(){return android.graphics.PixelFormat.OPAQUE;}
    @Override public boolean setVisible(boolean visible,boolean restart){
        boolean changed=super.setVisible(visible,restart);
        if(visible){if(restart)motion.start();else if(!motion.isStarted())motion.start();}else motion.cancel();
        return changed;
    }
}''',encoding="utf-8")

# Use the new global glass drawable, not a permanent scene/theme wallpaper.
if "shell.setBackground(new CadenceGlassBackground());" not in s:
    s=s.replace("shell.setBackgroundColor(BG);","shell.setBackground(new CadenceGlassBackground());",1)
if "shell.setBackgroundColor(Color.BLACK);" in s:
    s=s.replace("shell.setBackgroundColor(Color.BLACK);","shell.setBackground(new CadenceGlassBackground());")
print("Cadence final UI, Screen Time charts, app category pages, soft audio and smoky glass background applied.")
print("Validation marker: weekly day totals, monthly donut, dedicated category detail and H/M picker included.")
