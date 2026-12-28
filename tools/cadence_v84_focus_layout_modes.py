from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
enforcement=ROOT/"CadenceEnforcement.java"
s=activity.read_text(encoding="utf-8")
e=enforcement.read_text(encoding="utf-8")

def method_span(src, signature):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",start); depth=0; quoted=False; escaped=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quoted:
            if escaped: escaped=False
            elif ch=="\\": escaped=True
            elif ch=='"': quoted=False
            continue
        if ch=='"': quoted=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return start,i+1
    raise RuntimeError("Unclosed method: "+signature)

def replace_method(src, signature, replacement):
    a,b=method_span(src,signature)
    return src[:a]+replacement+src[b:]

# Make Active Focus block selections genuinely independent from general Blocks.
helpers=[]
if "static Set<String> focusSelectedPackages(Context c)" not in e:
    helpers.append('''
    static Set<String> focusSelectedPackages(Context c){
        return new HashSet<>(prefs(c).getStringSet("active_focus_blocked_packages",new HashSet<String>()));
    }
''')
if "static void saveFocusSelectedPackages(Context c,Set<String> packages)" not in e:
    helpers.append('''
    static void saveFocusSelectedPackages(Context c,Set<String> packages){
        prefs(c).edit().putStringSet("active_focus_blocked_packages",new HashSet<>(packages)).apply();
    }
''')
if helpers:
    pos=e.rfind("}")
    e=e[:pos]+"".join(helpers)+e[pos:]
    enforcement.write_text(e,encoding="utf-8")

# The setup sheet must open its own per-session chooser and must not require a
# block-list selection in order to start an otherwise valid focus session.
a,b=method_span(s,"    private void showSessionSheet()")
sheet=s[a:b]
sheet=sheet.replace("CadenceEnforcement.selectedPackages(this)","CadenceEnforcement.focusSelectedPackages(this)")
# Session app restrictions are optional and are configured independently of General Blocks.
sheet=sheet.replace('''            if(CadenceEnforcement.focusSelectedPackages(this).isEmpty() && !blockHome[0]){dialog.dismiss();show("focus_apps");return;}
''','')
sheet=sheet.replace('''            if(CadenceEnforcement.focusSelectedPackages(this).isEmpty()){dialog.dismiss();show("focus_apps");return;}''','')
focus_row='''        TextView focusApps=optionRow("Apps to block for this session","CHOOSE APPS  ›");
        focusApps.setOnClickListener(v->{dialog.dismiss();show("focus_apps");});
        panel.addView(focusApps,m(-1,dp(48),0,dp(10),0,0));
'''
if 'TextView focusApps=optionRow(' not in sheet:
    anchor='''        panel.addView(extraOptions,m(-1,-2,0,10,0,0));'''
    if anchor not in sheet:
        raise RuntimeError("Session settings insertion point missing")
    sheet=sheet.replace(anchor,anchor+"\\n"+focus_row.rstrip(),1)

sheet=sheet.replace('show("apps")','show("focus_apps")')
sheet=sheet.replace('''            if(CadenceEnforcement.focusSelectedPackages(this).isEmpty() && !blockHome[0]){dialog.dismiss();show("focus_apps");return;}
''','')
sheet=sheet.replace('''            if(CadenceEnforcement.focusSelectedPackages(this).isEmpty()){dialog.dismiss();show("focus_apps");return;}''','')
# Strengthen mode hit targets: every visible part of each tab routes to the same selection callback.
pattern=r'(?m)^\s*tile\.setOnClickListener\(v->\{mode\[0\]=(\w+);.*?\}\);'
match=re.search(pattern,sheet)
if not match:
    raise RuntimeError("Session mode tab handler missing; candidates: "+repr([line.strip() for line in sheet.splitlines() if "mode[0]" in line or "setOnClickListener" in line][:12]))
index_name=match.group(1)
new=f'''            View.OnClickListener chooseMode=v->{{mode[0]={index_name};refresh[0].run();CadenceUiSounds.play(this,"select");}};
            tile.setClickable(true);tile.setFocusable(true);tile.setOnClickListener(chooseMode);
            symbol.setOnClickListener(chooseMode);title.setOnClickListener(chooseMode);hint.setOnClickListener(chooseMode);'''
sheet=sheet[:match.start()]+new+sheet[match.end():]
# More obvious active-state contrast and selection feedback.
old='''                tabTitles[i].setTextColor(active?WHITE:0xffc9c0d2);'''
new='''                tabTitles[i].setTextColor(active?WHITE:0xffaaa1b5);
                tile.setAlpha(active?1f:.72f);
                tile.setScaleX(active?1f:.98f);tile.setScaleY(active?1f:.98f);'''
if old in sheet:
    sheet=sheet.replace(old,new,1)
else:
    # Some baseline revisions use a different title view name; retain the
    # actual mode refresh callback without making cosmetic styling fatal.
    pass
s=s[:a]+sheet+s[b:]

# Add a dedicated page route for Active Focus-only app selection.
route='''        else if(target.equals("apps")) renderApps();'''
if route not in s: raise RuntimeError("App page route missing")
s=s.replace(route,'''        else if(target.equals("apps")) renderApps();
        else if(target.equals("focus_apps")) renderFocusApps();''',1)

focus_apps=r'''
    private void renderFocusApps() {
        content.setPadding(dp(18),dp(16),dp(18),dp(24));
        header("Apps to block","Only these apps are blocked during the next Focus session. General Blocks stay unchanged.");
        android.content.pm.PackageManager pm=getPackageManager();
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)){
            if(info.packageName.equals(getPackageName())||pm.getLaunchIntentForPackage(info.packageName)==null)continue;
            apps.add(info);
        }
        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        java.util.Set<String> saved=CadenceEnforcement.focusSelectedPackages(this);
        java.util.ArrayList<String> packages=new java.util.ArrayList<>();
        java.util.ArrayList<android.widget.CheckBox> checks=new java.util.ArrayList<>();
        LinearLayout summary=card();summary.setOrientation(LinearLayout.VERTICAL);summary.setPadding(dp(14),dp(12),dp(14),dp(12));
        summary.addView(txt("SESSION-ONLY APP BLOCKING",9,0xffd8b8ff,true));
        TextView count=txt(saved.size()+" apps selected",18,WHITE,true);summary.addView(count,m(-1,-2,0,4,0,2));
        summary.addView(txt("This list does not change your general Blocks settings or Screen Time categories.",10,MUTED,false));
        content.addView(summary,m(-1,-2,0,0,0,12));
        EditText search=edit("Search installed apps");search.setSingleLine(true);content.addView(search,m(-1,dp(48),0,0,0,10));
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);
        android.widget.ScrollView scroll=new android.widget.ScrollView(this);scroll.setFillViewport(false);
        scroll.setClipToPadding(false);scroll.setPadding(0,0,0,dp(4));scroll.addView(list);
        content.addView(scroll,m(-1,dp(420),0,0,0,8));
        for(android.content.pm.ApplicationInfo info:apps){
            String pkg=info.packageName,label=pm.getApplicationLabel(info).toString();
            boolean checked=saved.contains(pkg);packages.add(pkg);
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(11),dp(8),dp(11),dp(8));row.setBackground(bg(checked?0xff30243b:0xff1c1a23,15));
            ImageView icon=new ImageView(this);icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            try{icon.setImageDrawable(pm.getApplicationIcon(pkg));}catch(Exception ex){icon.setImageResource(android.R.drawable.sym_def_app_icon);}
            FrameLayout plate=new FrameLayout(this);plate.setBackground(bg(0xff302a39,12));
            plate.addView(icon,new FrameLayout.LayoutParams(dp(36),dp(36),Gravity.CENTER));
            row.addView(plate,m(dp(48),dp(48),0,0,dp(11),0));
            LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);
            copy.addView(txt(label,12,WHITE,true),m(-1,-2,0,0,0,2));
            copy.addView(txt("BLOCK DURING FOCUS ONLY",7,0xffb9a9ca,true),m(-1,-2,0,0,0,0));
            row.addView(copy,new LinearLayout.LayoutParams(0,-2,1));
            android.widget.CheckBox check=new android.widget.CheckBox(this);check.setButtonTintList(android.content.res.ColorStateList.valueOf(checked?0xffc7a6ef:0xff81798d));
            check.setChecked(checked);row.addView(check,m(dp(42),dp(48),0,0,0,0));checks.add(check);
            check.setOnCheckedChangeListener((button,isChecked)->{
                row.setBackground(bg(isChecked?0xff30243b:0xff1c1a23,15));
                int n=0;for(android.widget.CheckBox c:checks)if(c.isChecked())n++;
                count.setText(n+" apps selected");
            });
            row.setOnClickListener(v->check.setChecked(!check.isChecked()));
            list.addView(row,m(-1,dp(64),0,0,0,6));
        }
        search.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence c,int st,int n,int after){}
            public void onTextChanged(CharSequence c,int st,int before,int n){
                String q=c.toString().trim().toLowerCase(java.util.Locale.ROOT);
                for(int i=0;i<apps.size();i++){
                    String label=pm.getApplicationLabel(apps.get(i)).toString().toLowerCase(java.util.Locale.ROOT);
                    list.getChildAt(i).setVisibility(label.contains(q)?View.VISIBLE:View.GONE);
                }
            }
            public void afterTextChanged(android.text.Editable e){}
        });
        Button save=button("Save for this Focus session");content.addView(save,m(-1,dp(48),0,dp(8),0,7));
        save.setOnClickListener(v->{
            java.util.HashSet<String> chosen=new java.util.HashSet<>();
            for(int i=0;i<packages.size();i++)if(checks.get(i).isChecked())chosen.add(packages.get(i));
            CadenceEnforcement.saveFocusSelectedPackages(this,chosen);
            CadenceUiSounds.play(this,"save");show("focus");showSessionSheet();
        });
        Button cancel=button("Cancel");cancel.setAlpha(.72f);content.addView(cancel,m(-1,dp(42),0,0,0,0));
        cancel.setOnClickListener(v->{show("focus");showSessionSheet();});
    }
'''
# Insert the dedicated page before renderApps.
insert_at=s.index("    private void renderApps() {")
s=s[:insert_at]+focus_apps+"\n"+s[insert_at:]

# Replace Active Focus layout: centered heading and Penrose, compact three-control toolbar
# immediately above smaller translucent Pause/End actions.
active=r'''    private void renderActiveFocus() {
        CadenceDevicePolicy.enterFocusRestrictions(this);
        content.setPadding(dp(18),dp(12),dp(18),dp(18));
        String mode=CadenceStore.sessionMode(this);
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);heading.setGravity(Gravity.CENTER);
        TextView brand=txt("CADENCE  ·  FOCUS ACTIVE",9,0xffd8c3ec,true);brand.setGravity(Gravity.CENTER);
        heading.addView(brand,m(-1,dp(20),0,0,0,5));
        TextView title=txt("Stay with the task.",22,WHITE,true);title.setGravity(Gravity.CENTER);
        heading.addView(title,m(-1,dp(34),0,0,0,3));
        TextView modeLabel=txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true);modeLabel.setGravity(Gravity.CENTER);
        heading.addView(modeLabel,m(-1,dp(17),0,0,0,0));
        content.addView(heading,m(-1,dp(86),0,0,0,5));

        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        float fraction=.18f;
        if(!"stopwatch".equals(mode)){
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));
        }else fraction=Math.max(0f,Math.min(1f,(System.currentTimeMillis()-CadenceStore.sessionStarted(this))/(6f*60f*60f*1000f)));
        PenroseProgressView penrose=new PenroseProgressView(this,fraction);activeSessionPenrose=penrose;
        dial.setClipChildren(false);dial.setClipToPadding(false);
        dial.addView(penrose,new android.widget.FrameLayout.LayoutParams(dp(260),dp(218),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.setPadding(dp(3),dp(2),dp(3),dp(2));
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),29,WHITE,true);
        clock.setGravity(Gravity.CENTER);clock.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);clock.setSingleLine(true);
        clock.setMaxLines(1);clock.setIncludeFontPadding(false);
        clock.setAutoSizeTextTypeUniformWithConfiguration(13,29,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(clock,new LinearLayout.LayoutParams(-1,dp(39)));
        TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);
        caption.setGravity(Gravity.CENTER);caption.setSingleLine(true);caption.setMaxLines(1);caption.setIncludeFontPadding(false);
        centre.addView(caption,new LinearLayout.LayoutParams(-1,dp(16)));
        dial.addView(centre,new android.widget.FrameLayout.LayoutParams(dp(142),dp(86),Gravity.CENTER));
        content.addView(dial,m(-1,dp(226),0,0,0,4));
        dial.setAlpha(0f);dial.setScaleX(.96f);dial.setScaleY(.96f);dial.setTranslationY(dp(7));
        dial.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setStartDelay(55).setDuration(330)
            .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"One task. One session.",10,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,dp(20),0,0,0,8));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);

        LinearLayout tools=new LinearLayout(this);tools.setOrientation(LinearLayout.HORIZONTAL);tools.setGravity(Gravity.CENTER);
        LinearLayout scene=focusControl("◈","SCENE"),music=focusControl("♫","MUSIC"),settings=focusControl("⋮","SETTINGS");
        LinearLayout[] controls={scene,music,settings};
        for(int i=0;i<controls.length;i++){
            LinearLayout control=controls[i];control.setAlpha(.78f);
            LinearLayout.LayoutParams cp=new LinearLayout.LayoutParams(0,dp(48),1);
            if(i>0)cp.leftMargin=dp(9);tools.addView(control,cp);
            animateFocusControl(control,35+i*45);
        }
        content.addView(tools,m(-1,dp(48),0,0,0,8));
        scene.setOnClickListener(v->{wobbleFocusControl(scene);CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        music.setOnClickListener(v->{wobbleFocusControl(music);CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        settings.setOnClickListener(v->{wobbleFocusControl(settings);showActiveFocusSettings(settings);});

        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");
        pause.setTextSize(14);pause.setAlpha(.86f);pause.setBackground(bg(0xd8c7a6e8,18));pause.setTextColor(0xff17131d);
        content.addView(pause,m(-1,dp(46),0,0,0,7));
        pause.setOnClickListener(v->{if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}CadenceDevicePolicy.leaveFocusRestrictions(this);show("active_focus");});
        Button end=button("End session");end.setTextSize(13);end.setAlpha(.78f);end.setBackground(bg(0x8c8b7c96,18));end.setTextColor(WHITE);
        content.addView(end,m(-1,dp(42),0,0,0,0));end.setOnClickListener(v->showEndFocusDialog());
        if(CadenceStore.strictMode(this)){
            end.setVisibility(View.GONE);
            content.addView(note("STRICT MODE IS ON · Normal exit is locked until the timer completes. Emergency override remains available."),m(-1,-2,0,dp(5),0,0));
            Button emergency=button("Emergency override");emergency.setBackground(bg(0x9949313b,16));emergency.setTextColor(0xffffdbe2);emergency.setAlpha(.86f);
            content.addView(emergency,m(-1,dp(42),0,dp(6),0,0));emergency.setOnClickListener(v->showEndFocusDialog());
        }
    }'''
s=replace_method(s,"    private void renderActiveFocus() {",active)

activity.write_text(s,encoding="utf-8")
gradle=Path("app/build.gradle");g=gradle.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+\d+","versionCode 84",g,count=1)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.84'",g,count=1)
gradle.write_text(g,encoding="utf-8")

# Structural regression guards.
assert 'else if(target.equals("focus_apps")) renderFocusApps();' in s
assert 'CadenceEnforcement.focusSelectedPackages(this)' in s
assert 'CadenceEnforcement.saveFocusSelectedPackages(this,chosen)' in s
a,b=method_span(s,"    private void renderActiveFocus()")
focus=s[a:b]
for token in ("PenroseProgressView","TIME REMAINING","Pause session","End session","focusControl(\"◈\",\"SCENE\")","focusControl(\"♫\",\"MUSIC\")"):
    assert token in focus,token
a,b=method_span(s,"    private void showSessionSheet()")
sheet=s[a:b]
assert 'focus_apps' in s and 'renderFocusApps()' in s
assert 'chooseMode' in sheet and 'refresh[0].run()' in sheet
assert 'show("focus_apps")' in sheet and 'Apps to block for this session' in sheet
assert 'CadenceEnforcement.selectedPackages(this)' not in sheet
assert 'setAppCategory(' not in focus
print("PASS v84: independent session-only app chooser; compact translucent Focus controls; reliable mode-tab hit targets")
