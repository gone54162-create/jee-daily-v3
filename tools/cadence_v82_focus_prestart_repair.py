from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",start); depth=0; quote=False; esc=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quote:
            if esc: esc=False
            elif ch=="\\": esc=True
            elif ch=='"': quote=False
            continue
        if ch=='"': quote=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method: "+signature)

# 1) Add a pre-session app-selection entry point to the session setup sheet.
anchor='''        refresh[0].run();
        Button go=button("START FOCUS  ↗");'''
insert='''        refresh[0].run();
        LinearLayout shieldEntry=new LinearLayout(this);shieldEntry.setGravity(Gravity.CENTER_VERTICAL);
        shieldEntry.setPadding(dp(13),dp(11),dp(12),dp(11));shieldEntry.setBackground(bg(0xff292235,17));
        TextView shieldGlyph=txt("◈",23,0xffd8b8ff,true);shieldGlyph.setGravity(Gravity.CENTER);
        shieldEntry.addView(shieldGlyph,m(dp(42),dp(42),0,0,dp(11),0));
        LinearLayout shieldCopy=new LinearLayout(this);shieldCopy.setOrientation(LinearLayout.VERTICAL);
        shieldCopy.addView(txt("CHOOSE APPS TO BLOCK",9,0xffd8b8ff,true),m(-1,-2,0,0,0,3));
        int blockedCount=CadenceEnforcement.selectedPackages(this).size();
        TextView shieldStatus=txt(blockedCount+" apps selected  ·  Change before starting",10,WHITE,false);
        shieldCopy.addView(shieldStatus,m(-1,-2,0,0,0,0));
        shieldEntry.addView(shieldCopy,new LinearLayout.LayoutParams(0,-2,1));
        TextView shieldArrow=txt("›",27,0xffc7a6ef,true);shieldEntry.addView(shieldArrow,m(dp(24),dp(36),0,0,0,0));
        shieldEntry.setOnClickListener(v->{
            prefs.edit().putBoolean("return_to_session_sheet",true).apply();
            dialog.dismiss();show("apps");
        });
        panel.addView(shieldEntry,m(-1,-2,0,dp(11),0,0));
        Button go=button("START FOCUS  ↗");'''
if anchor not in s: raise RuntimeError("Session sheet insertion anchor missing")
s=s.replace(anchor,insert,1)

# If the user tries to start with no selected apps, take them to the pre-session chooser and return.
s=s.replace('''            if(CadenceEnforcement.selectedPackages(this).isEmpty()){dialog.dismiss();show("apps");return;}''',
'''            if(CadenceEnforcement.selectedPackages(this).isEmpty()){
                prefs.edit().putBoolean("return_to_session_sheet",true).apply();
                dialog.dismiss();show("apps");return;
            }''',1)

# 2) Improve the installed app gallery's app icon rendering and row interaction.
old='''            ImageView icon=new ImageView(this);try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
            icon.setScaleType(ImageView.ScaleType.FIT_CENTER);iconPlate.addView(icon,new android.widget.FrameLayout.LayoutParams(dp(34),dp(34),Gravity.CENTER));
            row.addView(iconPlate,m(dp(48),dp(48),0,0,dp(11),0));'''
new='''            ImageView icon=new ImageView(this);
            try{icon.setImageDrawable(pm.getApplicationIcon(pkg));}
            catch(Exception first){try{icon.setImageDrawable(info.loadIcon(pm));}catch(Exception ignored){icon.setImageResource(android.R.drawable.sym_def_app_icon);}}
            icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            iconPlate.setBackground(bg(0xff302a39,15));
            iconPlate.addView(icon,new android.widget.FrameLayout.LayoutParams(dp(40),dp(40),Gravity.CENTER));
            row.addView(iconPlate,m(dp(54),dp(54),0,0,dp(12),0));'''
if old not in s: raise RuntimeError("App icon block not found")
s=s.replace(old,new,1)
old='''            TextView annotation=txt(category+"  ·  INSTALLED APP",7,0xffb9a9ca,true);annotation.setLetterSpacing(.07f);labels.addView(annotation,m(-1,dp(12),0,0,0,0));'''
new='''            String categoryGlyph="VIDEO".equals(category)?"▶":("SOCIAL".equals(category)?"◎":("GAMES".equals(category)?"✦":"◌"));
            TextView annotation=txt(categoryGlyph+"  "+category+"  ·  INSTALLED",8,0xffc6b3dc,true);
            annotation.setLetterSpacing(.045f);labels.addView(annotation,m(-1,dp(14),0,dp(2),0,0));'''
if old not in s: raise RuntimeError("App annotation block not found")
s=s.replace(old,new,1)
old='''            row.setOnClickListener(v->check.setChecked(!check.isChecked()));
            list.addView(row,m(-1,dp(66),0,0,0,7));checks.add(check);row.setTag(lower);'''
new='''            row.setOnClickListener(v->{
                check.setChecked(!check.isChecked());
                row.animate().cancel();row.setScaleX(.985f);row.setScaleY(.985f);
                row.animate().scaleX(1f).scaleY(1f).setDuration(190)
                    .setInterpolator(new android.view.animation.OvershootInterpolator(.8f)).start();
            });
            list.addView(row,m(-1,dp(74),0,0,0,7));checks.add(check);row.setTag(lower);'''
if old not in s: raise RuntimeError("App row interaction block not found")
s=s.replace(old,new,1)

# 3) Return to the pending setup sheet after saving the pre-session app selection.
old='''        save.setOnClickListener(v->{java.util.HashSet<String> chosen=new java.util.HashSet<>();for(android.widget.CheckBox cb:checks)if(cb.isChecked())chosen.add((String)cb.getTag());CadenceEnforcement.saveSelectedPackages(this,chosen);CadenceUiSounds.play(this,"save");show("blocks");});'''
new='''        save.setOnClickListener(v->{
            java.util.HashSet<String> chosen=new java.util.HashSet<>();
            for(android.widget.CheckBox cb:checks)if(cb.isChecked())chosen.add((String)cb.getTag());
            CadenceEnforcement.saveSelectedPackages(this,chosen);
            for(android.content.pm.ApplicationInfo info:apps){
                String pkg=info.packageName;
                if(chosen.contains(pkg))setAppCategory(pkg,"Distracting");
                else if("Distracting".equals(appCategory(pkg)))setAppCategory(pkg,"Neutral");
            }
            CadenceUiSounds.play(this,"save");
            android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            boolean returnToSession=prefs.getBoolean("return_to_session_sheet",false);
            prefs.edit().putBoolean("return_to_session_sheet",false).apply();
            if(returnToSession){show("focus");showSessionSheet();}else show("blocks");
        });'''
if old not in s: raise RuntimeError("App gallery save handler not found")
s=s.replace(old,new,1)
old='''        content.addView(backButton("Back to Blocks","blocks"));'''
new='''        Button back=button("Back");
        back.setOnClickListener(v->{
            android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            boolean returnToSession=prefs.getBoolean("return_to_session_sheet",false);
            prefs.edit().putBoolean("return_to_session_sheet",false).apply();
            if(returnToSession){show("focus");showSessionSheet();}else show("blocks");
        });
        content.addView(back,m(-1,dp(48),0,0,0,0));'''
if old not in s: raise RuntimeError("App gallery back button not found")
s=s.replace(old,new,1)

# 4) Give the Long Break After control a Cadence-native, non-scrolling cycle selector.
old='''row2.addView(pomodoroTile("⟳","LONG BREAK AFTER",cycles[0]+" cycles","Before long rest",()->new android.app.AlertDialog.Builder(this).setTitle("Long break after").setItems(new String[]{"2 cycles","3 cycles","4 cycles","5 cycles","6 cycles","7 cycles","8 cycles"},(d,w)->{cycles[0]=w+2;refresh[0].run();}).show()),new LinearLayout.LayoutParams(0,dp(108),1));'''
new='''row2.addView(pomodoroTile("⟳","LONG BREAK AFTER",cycles[0]+" cycles","Before long rest",()->showPomodoroCyclePicker(cycles[0],n->{cycles[0]=n;refresh[0].run();})),new LinearLayout.LayoutParams(0,dp(108),1));'''
if old not in s: raise RuntimeError("Long break after selector anchor missing")
s=s.replace(old,new,1)

cycle_method=r'''
    private void showPomodoroCyclePicker(int current,MinutePicked picked){
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(19),dp(17),dp(19),dp(17));panel.setBackground(bg(0xff1d1926,24));panel.setElevation(dp(20));
        TextView handle=txt("━━━━",10,0xff8f7e9f,true);handle.setGravity(Gravity.CENTER);
        panel.addView(handle,m(-1,dp(15),0,0,0,9));
        panel.addView(txt("POMODORO  /  RECOVERY RHYTHM",8,0xffc7a6ef,true),m(-1,-2,0,0,0,4));
        panel.addView(txt("Long break after",22,WHITE,true),m(-1,-2,0,0,0,4));
        panel.addView(txt("Choose how many completed focus cycles come before a longer recovery.",10,MUTED,false),m(-1,-2,0,0,0,13));
        final int[] selected={Math.max(2,Math.min(8,current))};
        LinearLayout grid=new LinearLayout(this);grid.setOrientation(LinearLayout.VERTICAL);
        TextView[] cells=new TextView[7];
        Runnable refresh=()->{
            for(int i=0;i<7;i++){
                int value=i+2;boolean active=value==selected[0];
                cells[i].setText(value+"  CYCLES"+(active?"   ✓":""));
                cells[i].setTextColor(active?WHITE:0xffc9bfd4);
                cells[i].setBackground(bg(active?0xff59416f:0xff292531,14));
                cells[i].setScaleX(active?1.015f:1f);cells[i].setScaleY(active?1.015f:1f);
            }
        };
        for(int r=0;r<2;r++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            int count=r==0?4:3;
            for(int c=0;c<count;c++){
                int ix=r==0?c:4+c;final int value=ix+2;
                TextView cell=txt(value+"  CYCLES",10,WHITE,true);cell.setGravity(Gravity.CENTER);
                cell.setPadding(dp(4),dp(8),dp(4),dp(8));cells[ix]=cell;
                cell.setOnClickListener(v->{selected[0]=value;refresh.run();CadenceUiSounds.play(this,"select");cell.animate().scaleX(1.06f).scaleY(1.06f).setDuration(90).withEndAction(()->cell.animate().scaleX(1.015f).scaleY(1.015f).setDuration(130).start()).start();});
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(58),1);if(c>0)lp.leftMargin=dp(6);line.addView(cell,lp);
            }
            LinearLayout.LayoutParams lineLp=new LinearLayout.LayoutParams(-1,dp(58));if(r>0)lineLp.topMargin=dp(7);grid.addView(line,lineLp);
        }
        panel.addView(grid,m(-1,-2,0,0,0,14));
        TextView summary=txt("A long break follows every "+selected[0]+" focus cycles.",10,0xffc9b7dc,false);
        summary.setGravity(Gravity.CENTER);panel.addView(summary,m(-1,-2,0,0,0,14));
        Runnable syncSummary=()->summary.setText("A long break follows every "+selected[0]+" focus cycles.");
        // Keep the summary and selected tile in sync after each tap.
        for(TextView cell:cells)cell.setOnClickListener(v->{int value=Integer.parseInt(cell.getText().toString().trim().substring(0,1));selected[0]=value;refresh.run();syncSummary.run();CadenceUiSounds.play(this,"select");cell.animate().scaleX(1.06f).scaleY(1.06f).setDuration(90).withEndAction(()->cell.animate().scaleX(1.015f).scaleY(1.015f).setDuration(130).start()).start();});
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER_VERTICAL);
        TextView cancel=txt("CANCEL",10,MUTED,true);cancel.setGravity(Gravity.CENTER);cancel.setBackground(bg(0xff292531,13));
        TextView apply=txt("APPLY  ↗",10,WHITE,true);apply.setGravity(Gravity.CENTER);apply.setBackground(bg(0xff684d84,13));
        actions.addView(cancel,new LinearLayout.LayoutParams(0,dp(47),1));
        LinearLayout.LayoutParams applyLp=new LinearLayout.LayoutParams(0,dp(47),1);applyLp.leftMargin=dp(8);actions.addView(apply,applyLp);panel.addView(actions);
        refresh.run();
        cancel.setOnClickListener(v->dialog.dismiss());
        apply.setOnClickListener(v->{dialog.dismiss();picked.picked(selected[0]);CadenceUiSounds.play(this,"save");});
        dialog.setContentView(panel);android.view.Window w=dialog.getWindow();
        if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);w.setGravity(Gravity.CENTER);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.78f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);
        panel.setAlpha(0f);panel.setScaleX(.94f);panel.setScaleY(.94f);panel.setTranslationY(dp(15));
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(300).setInterpolator(new android.view.animation.OvershootInterpolator(.65f)).start();
    }

'''
anchor='''    private void showInlineCategoryPicker(String pkg) {'''
if anchor not in s: raise RuntimeError("Category picker method anchor missing")
s=s.replace(anchor,cycle_method+anchor,1)

# 5) Replace the ugly platform single-choice category popup with a branded animated selector.
category_method=r'''
    private void showInlineCategoryPicker(String pkg){
        final String[] labels={"Productive","Distracting","Neutral"};
        final String[] glyphs={"✦","◉","○"};
        final int[] colors={0xff6daeff,0xffff7189,0xffe6e2ec};
        final String[] descriptions={"Study, learning and useful work","Apps you want to keep within limits","Everything that does not fit the other two"};
        final String current=appCategory(pkg);
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(19),dp(18),dp(19),dp(17));panel.setBackground(bg(0xff1d1926,24));panel.setElevation(dp(20));
        TextView handle=txt("━━━━",10,0xff8f7e9f,true);handle.setGravity(Gravity.CENTER);panel.addView(handle,m(-1,dp(15),0,0,0,8));
        LinearLayout appHead=new LinearLayout(this);appHead.setGravity(Gravity.CENTER_VERTICAL);
        ImageView appIcon=new ImageView(this);
        try{appIcon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){appIcon.setImageResource(android.R.drawable.sym_def_app_icon);}
        appHead.addView(appIcon,m(dp(43),dp(43),0,0,dp(11),0));
        LinearLayout appText=new LinearLayout(this);appText.setOrientation(LinearLayout.VERTICAL);
        appText.addView(txt("SCREEN TIME  /  APP CATEGORY",8,0xffc7a6ef,true));
        appText.addView(txt(appLabel(pkg),17,WHITE,true),m(-1,-2,0,3,0,0));
        appHead.addView(appText,new LinearLayout.LayoutParams(0,-2,1));panel.addView(appHead,m(-1,-2,0,0,0,13));
        panel.addView(txt("Where should this app be counted?",11,MUTED,false),m(-1,-2,0,0,0,10));
        for(int i=0;i<labels.length;i++){
            final int ix=i;boolean active=labels[i].equals(current);
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(12),dp(10),dp(12),dp(10));
            android.graphics.drawable.GradientDrawable bgRow=bg(active?0xff34283f:0xff292531,16);
            bgRow.setStroke(dp(1),active?0xff9c78c1:0xff393341);row.setBackground(bgRow);
            TextView glyph=txt(glyphs[i],22,colors[i],true);glyph.setGravity(Gravity.CENTER);
            glyph.setBackground(bg(active?0xff49365d:0xff35303d,12));row.addView(glyph,m(dp(42),dp(42),0,0,dp(11),0));
            LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);
            copy.addView(txt(labels[i].toUpperCase(java.util.Locale.ROOT),10,colors[i],true));
            copy.addView(txt(descriptions[i],9,MUTED,false),m(-1,-2,0,3,0,0));
            row.addView(copy,new LinearLayout.LayoutParams(0,-2,1));
            TextView mark=txt(active?"✓":"›",18,active?0xffd9baff:0xffa99bb9,true);mark.setGravity(Gravity.CENTER);
            row.addView(mark,m(dp(27),dp(35),0,0,0,0));
            row.setOnClickListener(v->{
                setAppCategory(pkg,labels[ix]);
                dialog.dismiss();CadenceUiSounds.play(this,"save");show("screen_time");
            });
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);if(i>0)lp.topMargin=dp(7);panel.addView(row,lp);
            row.setAlpha(0f);row.setTranslationY(dp(7));row.animate().alpha(1f).translationY(0f).setStartDelay(i*45L).setDuration(210).start();
        }
        TextView cancel=txt("CANCEL",10,MUTED,true);cancel.setGravity(Gravity.CENTER);cancel.setBackground(bg(0xff292531,13));
        panel.addView(cancel,m(-1,dp(45),0,13,0,0));cancel.setOnClickListener(v->dialog.dismiss());
        dialog.setContentView(panel);android.view.Window w=dialog.getWindow();
        if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);w.setGravity(Gravity.CENTER);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.78f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(34),-2);
        panel.setAlpha(0f);panel.setScaleX(.95f);panel.setScaleY(.95f);panel.setTranslationY(dp(14));
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(290).setInterpolator(new android.view.animation.OvershootInterpolator(.6f)).start();
    }
'''
s=replace_method(s,"    private void showInlineCategoryPicker(String pkg) {",category_method)

# 6) Classification and block-list membership must stay in sync for all classification paths.
old='''    private void setAppCategory(String pkg,String category) {
        getSharedPreferences("cadence_app_categories",MODE_PRIVATE)
            .edit().putString("category_"+pkg,category).apply();
        if(!"Distracting".equals(category))CadenceDevicePolicy.unsuspendIfManaged(this,pkg);
    }'''
new='''    private void setAppCategory(String pkg,String category) {
        getSharedPreferences("cadence_app_categories",MODE_PRIVATE)
            .edit().putString("category_"+pkg,category).apply();
        java.util.HashSet<String> selected=new java.util.HashSet<>(CadenceEnforcement.selectedPackages(this));
        if("Distracting".equals(category))selected.add(pkg);else selected.remove(pkg);
        CadenceEnforcement.saveSelectedPackages(this,selected);
        if(!"Distracting".equals(category))CadenceDevicePolicy.unsuspendIfManaged(this,pkg);
    }'''
if old not in s: raise RuntimeError("setAppCategory body anchor missing")
s=s.replace(old,new,1)

activity.write_text(s,encoding="utf-8")

# 7) Setting a daily allowance automatically classifies and selects the app as distracting.
enf=ROOT/"CadenceEnforcement.java"
e=enf.read_text(encoding="utf-8")
old='''        if(YOUTUBE.equals(pkg))e.putInt("youtube_limit_minutes",value).putBoolean("youtube_allowance_enabled",true);
        e.apply();
        CadenceDevicePolicy.reconcileSuspensions(c);'''
new='''        if(YOUTUBE.equals(pkg))e.putInt("youtube_limit_minutes",value).putBoolean("youtube_allowance_enabled",true);
        e.apply();
        java.util.HashSet<String> selected=new java.util.HashSet<>(selectedPackages(c));
        selected.add(pkg);
        saveSelectedPackages(c,selected);
        c.getSharedPreferences("cadence_app_categories",Context.MODE_PRIVATE)
            .edit().putString("category_"+pkg,"Distracting").apply();
        CadenceDevicePolicy.reconcileSuspensions(c);'''
if old not in e: raise RuntimeError("daily allowance enforcement anchor missing")
e=e.replace(old,new,1)
enf.write_text(e,encoding="utf-8")

# Bump the version after the v81 baseline repair step.
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+\d+","versionCode 82",g,count=1)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.82'",g,count=1)
gradle.write_text(g,encoding="utf-8")

# Structural assertions: all requested navigation and state invariants must be present.
activity=s
assert 'CHOOSE APPS TO BLOCK' in activity
assert 'return_to_session_sheet' in activity
assert 'showPomodoroCyclePicker' in activity
assert 'A long break follows every' in activity
assert 'INSTALLED' in activity and 'getApplicationIcon(pkg)' in activity
assert 'new android.app.AlertDialog.Builder(this)\n            .setTitle("Classify "' not in activity
assert 'versionCode 82' in g
assert 'saveSelectedPackages(c,selected)' in e and 'category_'+pkg in e
print("PASS v82: app chooser before session start, branded icon gallery, allowance auto-classification, category selector, cycle picker")
