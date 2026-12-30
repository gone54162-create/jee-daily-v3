from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a); depth=0; quote=False; esc=False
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
            if depth==0:return a,i+1
    raise RuntimeError("Unclosed method "+signature)

def replace_method(src, signature, replacement):
    a,b=span(src,signature)
    return src[:a]+replacement+src[b:]

# Focus-only icon controls: large enough touch targets, no cards, no captions.
helper=r'''
    private android.widget.FrameLayout focusIconOnly(String glyph,String description){
        android.widget.FrameLayout hit=new android.widget.FrameLayout(this);
        hit.setContentDescription(description);
        hit.setClickable(true);hit.setFocusable(true);
        TextView icon=txt(glyph,23,0xffd8c3ec,true);
        icon.setGravity(Gravity.CENTER);
        hit.addView(icon,new android.widget.FrameLayout.LayoutParams(dp(48),dp(44),Gravity.CENTER));
        hit.setAlpha(.82f);
        hit.setOnTouchListener((v,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){v.animate().scaleX(.90f).scaleY(.90f).setDuration(75).start();}
            else if(event.getAction()==android.view.MotionEvent.ACTION_UP||event.getAction()==android.view.MotionEvent.ACTION_CANCEL){v.animate().scaleX(1f).scaleY(1f).setDuration(130).start();}
            return false;
        });
        return hit;
    }
'''
if "private android.widget.FrameLayout focusIconOnly(" not in s:
    pos=s.rfind("}")
    s=s[:pos]+helper+s[pos:]

# Make every part of each mode tile route to the same state-changing click callback.
wire=r'''
    private void wireFocusModeTree(View node,View.OnClickListener listener){
        node.setClickable(true);node.setFocusable(true);node.setOnClickListener(listener);
        if(node instanceof android.view.ViewGroup){
            android.view.ViewGroup group=(android.view.ViewGroup)node;
            for(int i=0;i<group.getChildCount();i++)wireFocusModeTree(group.getChildAt(i),listener);
        }
    }
'''
if "private void wireFocusModeTree(" not in s:
    pos=s.rfind("}")
    s=s[:pos]+wire+s[pos:]

a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
# The v84 picker attached listeners only to the tile and its immediate children.
# Replace that with recursive wiring so nested labels/icons also select the mode.
if "tile.setOnClickListener(pick);" in sheet:
    sheet=sheet.replace("tile.setClickable(true);tile.setFocusable(true);tile.setOnClickListener(pick);",
                        "wireFocusModeTree(tile,pick);")
    sheet=re.sub(r"(?m)^[ \t]*for\\(int j=0;j<tile\\.getChildCount\\(\\);j\\+\\+\\)tile\\.getChildAt\\(j\\)\\.setOnClickListener\\(pick\\);\\n?", "", sheet)
    s=s[:a]+sheet+s[b:]
elif "mode[0]" not in sheet or "refresh[0].run()" not in sheet:
    raise RuntimeError("Focus mode selector callback is missing")


# Rebuild the live session screen with icon-only controls and compact bottom actions.
active=r'''    private void renderActiveFocus() {
        CadenceDevicePolicy.enterFocusRestrictions(this);
        content.setPadding(dp(18),dp(10),dp(18),dp(16));
        String mode=CadenceStore.sessionMode(this);
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);heading.setGravity(Gravity.CENTER);
        TextView brand=txt("CADENCE  ·  FOCUS ACTIVE",9,0xffd8c3ec,true);brand.setGravity(Gravity.CENTER);
        heading.addView(brand,m(-1,dp(19),0,0,0,4));
        TextView title=txt("Stay with the task.",21,WHITE,true);title.setGravity(Gravity.CENTER);
        heading.addView(title,m(-1,dp(32),0,0,0,3));
        TextView modeLabel=txt(mode.toUpperCase(java.util.Locale.ROOT)+" SESSION",9,MUTED,true);modeLabel.setGravity(Gravity.CENTER);
        heading.addView(modeLabel,m(-1,dp(16),0,0,0,0));
        content.addView(heading,m(-1,dp(76),0,0,0,3));

        android.widget.FrameLayout dial=new android.widget.FrameLayout(this);
        float fraction=.18f;
        if(!"stopwatch".equals(mode)){
            long total=Math.max(1L,CadenceStore.focusEnd(this)-CadenceStore.sessionStarted(this));
            long left=Math.max(0L,CadenceStore.focusEnd(this)-System.currentTimeMillis());
            fraction=Math.max(0f,Math.min(1f,1f-left/(float)total));
        }else fraction=Math.max(0f,Math.min(1f,(System.currentTimeMillis()-CadenceStore.sessionStarted(this))/(6f*60f*60f*1000f)));
        PenroseProgressView penrose=new PenroseProgressView(this,fraction);activeSessionPenrose=penrose;
        dial.setClipChildren(false);dial.setClipToPadding(false);
        dial.addView(penrose,new android.widget.FrameLayout.LayoutParams(dp(258),dp(214),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        TextView clock=txt(CadenceStore.sessionPaused(this)?"PAUSED":remaining(),28,WHITE,true);
        clock.setGravity(Gravity.CENTER);clock.setSingleLine(true);clock.setMaxLines(1);clock.setIncludeFontPadding(false);
        clock.setAutoSizeTextTypeUniformWithConfiguration(13,28,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        centre.addView(clock,new LinearLayout.LayoutParams(-1,dp(38)));
        TextView caption=txt(CadenceStore.sessionPaused(this)?"SESSION ON HOLD":"TIME REMAINING",8,MUTED,true);
        caption.setGravity(Gravity.CENTER);caption.setSingleLine(true);caption.setMaxLines(1);caption.setIncludeFontPadding(false);
        centre.addView(caption,new LinearLayout.LayoutParams(-1,dp(16)));
        dial.addView(centre,new android.widget.FrameLayout.LayoutParams(dp(144),dp(82),Gravity.CENTER));
        content.addView(dial,m(-1,dp(222),0,0,0,2));
        dial.setAlpha(0f);dial.setScaleX(.97f);dial.setScaleY(.97f);dial.setTranslationY(dp(6));
        dial.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(300)
            .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        TextView state=txt(CadenceStore.sessionPaused(this)?"Your session is paused":"One task. One session.",10,MUTED,false);
        state.setGravity(Gravity.CENTER);content.addView(state,m(-1,dp(19),0,0,0,5));
        if(!CadenceStore.sessionPaused(this))startActiveTicker(clock);

        LinearLayout tools=new LinearLayout(this);tools.setOrientation(LinearLayout.HORIZONTAL);tools.setGravity(Gravity.CENTER);
        android.widget.FrameLayout scene=focusIconOnly("◈","Scene");
        android.widget.FrameLayout sound=focusIconOnly("♫","Sound");
        android.widget.FrameLayout settings=focusIconOnly("⚙","Settings");
        android.widget.FrameLayout[] icons={scene,sound,settings};
        for(int i=0;i<icons.length;i++){
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(54),dp(46));
            if(i>0)lp.leftMargin=dp(17);
            tools.addView(icons[i],lp);
            icons[i].setAlpha(.80f);
        }
        content.addView(tools,m(-1,dp(46),0,0,0,7));
        scene.setOnClickListener(v->{CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        sound.setOnClickListener(v->{CadenceUiSounds.play(this,"select");getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});
        settings.setOnClickListener(v->showActiveFocusSettings(settings));

        LinearLayout actions=new LinearLayout(this);actions.setOrientation(LinearLayout.HORIZONTAL);actions.setGravity(Gravity.CENTER);
        Button pause=button(CadenceStore.sessionPaused(this)?"Resume":"Pause");
        pause.setTextSize(12);pause.setAllCaps(false);pause.setAlpha(.74f);
        pause.setTextColor(0xfff4edfb);pause.setBackground(bg(0x997d6498,16));
        LinearLayout.LayoutParams pp=new LinearLayout.LayoutParams(dp(116),dp(36));
        actions.addView(pause,pp);
        Button end=button("End session");
        end.setTextSize(11);end.setAllCaps(false);end.setAlpha(.66f);
        end.setTextColor(0xffeee8f4);end.setBackground(bg(0x77766d80,16));
        LinearLayout.LayoutParams ep=new LinearLayout.LayoutParams(dp(116),dp(36));ep.leftMargin=dp(10);
        actions.addView(end,ep);
        content.addView(actions,m(-1,dp(40),0,0,0,0));
        pause.setOnClickListener(v->{
            if(CadenceStore.sessionPaused(this))CadenceStore.resumeFocus(this);else CadenceStore.pauseFocus(this);
            if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}
            CadenceDevicePolicy.leaveFocusRestrictions(this);show("active_focus");
        });
        end.setOnClickListener(v->showEndFocusDialog());
        if(CadenceStore.strictMode(this)){
            end.setVisibility(View.GONE);
            View lock=note("STRICT MODE IS ON · Normal exit is locked until the timer completes.");
            content.addView(lock,m(-1,-2,0,dp(6),0,0));
            Button emergency=button("Emergency override");emergency.setTextSize(11);emergency.setAlpha(.72f);
            content.addView(emergency,m(-1,dp(36),0,dp(6),0,0));emergency.setOnClickListener(v->showEndFocusDialog());
        }
    }'''
s=replace_method(s,"    private void renderActiveFocus() {",active)


# Daily allowances are an independent Block-page feature, not a side effect of
# marking an app Distracting. Persist a separate package set and enforce it directly.
enforcement=ROOT/"CadenceEnforcement.java"
e=enforcement.read_text(encoding="utf-8")
if "static Set<String> allowancePackages(Context c)" not in e:
    anchor="    static boolean isBlockingEnabled(Context c)"
    idx=e.find(anchor)
    if idx<0: raise RuntimeError("Could not locate enforcement preference helpers")
    methods=r'''
    static Set<String> allowancePackages(Context c){
        android.content.SharedPreferences p=prefs(c);
        Set<String> saved=new HashSet<>(p.getStringSet("daily_allowance_packages",new HashSet<String>()));
        if(saved.isEmpty()){
            for(String key:p.getAll().keySet())if(key.startsWith("daily_limit_"))saved.add(key.substring("daily_limit_".length()));
            if(p.getBoolean("youtube_allowance_enabled",false))saved.add(YOUTUBE);
            if(!saved.isEmpty())p.edit().putStringSet("daily_allowance_packages",new HashSet<>(saved)).apply();
        }
        return saved;
    }
    static void saveAllowancePackages(Context c,Set<String> packages){
        prefs(c).edit().putStringSet("daily_allowance_packages",new HashSet<>(packages)).apply();
    }
'''
    e=e[:idx]+methods+e[idx:]

# Assigning a limit adds the app to the allowance list, never to Distracting.
a,b=span(e,"    static void setDailyLimitMinutes(Context c,String pkg,int minutes)")
set_method=r'''    static void setDailyLimitMinutes(Context c,String pkg,int minutes){
        int value=Math.max(5,Math.min(720,minutes));
        android.content.SharedPreferences.Editor editor=prefs(c).edit().putInt("daily_limit_"+pkg,value);
        if(YOUTUBE.equals(pkg))editor.putInt("youtube_limit_minutes",value).putBoolean("youtube_allowance_enabled",true);
        Set<String> assigned=allowancePackages(c);assigned.add(pkg);
        editor.putStringSet("daily_allowance_packages",new HashSet<>(assigned)).apply();
        CadenceDevicePolicy.reconcileSuspensions(c);
    }'''
e=e[:a]+set_method+e[b:]

a,b=span(e,"    static boolean allowanceExceeded(Context c,String pkg)")
e=e[:a]+r'''    static boolean allowanceExceeded(Context c,String pkg){
        return allowancePackages(c).contains(pkg)&&hasUsageAccess(c)
            &&usageTodayMs(c,pkg)>=dailyLimitMinutes(c,pkg)*60000L;
    }'''+e[b:]

a,b=span(e,"    static boolean shouldMonitor(Context c,String pkg)")
e=e[:a]+r'''    static boolean shouldMonitor(Context c,String pkg){
        return YOUTUBE.equals(pkg)||isSelectedPackage(c,pkg)||allowancePackages(c).contains(pkg);
    }'''+e[b:]

a,b=span(e,"    static String blockingReason(Context c,String packageName,boolean shortsVisible)")
e=e[:a]+r'''    static String blockingReason(Context c,String packageName,boolean shortsVisible){
        if(packageName==null||packageName.equals(c.getPackageName()))return null;
        if(YOUTUBE.equals(packageName)&&shortsVisible&&prefs(c).getBoolean("youtube_shorts_enabled",false))return "youtube_shorts";
        if(allowanceExceeded(c,packageName))return "daily_allowance";
        boolean selected=selectedPackages(c).contains(packageName);
        if(selected&&(CadenceStore.focusActive(c)||isBlockingEnabled(c)))return "selected_app";
        return null;
    }'''+e[b:]
enforcement.write_text(e,encoding="utf-8")

# Block page allowance list reads its own saved set and provides a dedicated app picker.
s=s.replace("new java.util.ArrayList<>(CadenceEnforcement.selectedPackages(this))",
            "new java.util.ArrayList<>(CadenceEnforcement.allowancePackages(this))",1)
nav='''        content.addView(section("INDIVIDUAL DAILY ALLOWANCES"),m(-1,-2,0,12,0,7));'''
s=s.replace(nav,nav+'''
        content.addView(navCard("Choose apps for daily allowances","Set limits independently of Productive, Distracting or Neutral categories.",()->show("allowance_apps")),m(-1,-2,0,0,0,8));''',1)
route='''        else if(target.equals("focus_apps")) renderFocusApps();'''
if route not in s: raise RuntimeError("Focus-only route missing")
s=s.replace(route,route+'''
        else if(target.equals("allowance_apps")) renderAllowanceApps();''',1)

allowance_page=r'''
    private void renderAllowanceApps(){
        content.setPadding(dp(18),dp(16),dp(18),dp(24));
        header("Daily allowance apps","Choose apps that have their own daily time limit. This does not change their Screen Time category or Focus block list.");
        android.content.pm.PackageManager pm=getPackageManager();
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)){
            if(info.packageName.equals(getPackageName())||pm.getLaunchIntentForPackage(info.packageName)==null)continue;
            apps.add(info);
        }
        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        java.util.Set<String> saved=CadenceEnforcement.allowancePackages(this);
        java.util.ArrayList<String> packages=new java.util.ArrayList<>();
        java.util.ArrayList<android.widget.CheckBox> checks=new java.util.ArrayList<>();
        EditText search=edit("Search installed apps");search.setSingleLine(true);content.addView(search,m(-1,dp(48),0,0,0,10));
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);
        android.widget.ScrollView scroll=new android.widget.ScrollView(this);scroll.setFillViewport(false);scroll.addView(list);
        content.addView(scroll,m(-1,dp(430),0,0,0,8));
        TextView count=txt(saved.size()+" apps have daily allowances",11,0xffc7a6ef,true);
        content.addView(count,m(-1,dp(24),0,0,0,7));
        for(android.content.pm.ApplicationInfo info:apps){
            String pkg=info.packageName,label=pm.getApplicationLabel(info).toString();
            boolean checked=saved.contains(pkg);packages.add(pkg);
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(11),dp(7),dp(11),dp(7));row.setBackground(bg(checked?0xff30243b:0xff1c1a23,14));
            ImageView icon=new ImageView(this);icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            try{icon.setImageDrawable(pm.getApplicationIcon(pkg));}catch(Exception ex){icon.setImageResource(android.R.drawable.sym_def_app_icon);}
            row.addView(icon,m(dp(42),dp(42),0,0,dp(11),0));
            LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
            labels.addView(txt(label,12,WHITE,true),m(-1,-2,0,0,0,2));
            labels.addView(txt(CadenceEnforcement.formatLimit(CadenceEnforcement.dailyLimitMinutes(this,pkg))+" daily limit · category unchanged",8,MUTED,false));
            row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
            android.widget.CheckBox check=new android.widget.CheckBox(this);
            check.setButtonTintList(android.content.res.ColorStateList.valueOf(checked?0xffc7a6ef:0xff81798d));
            check.setChecked(checked);row.addView(check,m(dp(42),dp(46),0,0,0,0));checks.add(check);
            check.setOnCheckedChangeListener((button,on)->{
                row.setBackground(bg(on?0xff30243b:0xff1c1a23,14));
                int n=0;for(android.widget.CheckBox c:checks)if(c.isChecked())n++;
                count.setText(n+" apps have daily allowances");
            });
            row.setOnClickListener(v->check.setChecked(!check.isChecked()));
            list.addView(row,m(-1,dp(58),0,0,0,5));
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
        Button save=button("Save allowance apps");content.addView(save,m(-1,dp(46),0,dp(8),0,7));
        save.setOnClickListener(v->{
            java.util.HashSet<String> chosen=new java.util.HashSet<>();
            for(int i=0;i<packages.size();i++)if(checks.get(i).isChecked())chosen.add(packages.get(i));
            CadenceEnforcement.saveAllowancePackages(this,chosen);
            for(String pkg:chosen)if(!getSharedPreferences("cadence_v4",MODE_PRIVATE).contains("daily_limit_"+pkg))
                CadenceEnforcement.setDailyLimitMinutes(this,pkg,60);
            CadenceUiSounds.play(this,"save");show("blocks");
        });
        content.addView(backButton("Back to Blocks","blocks"),m(-1,dp(42),0,dp(5),0,0));
    }
'''
idx=s.index("    private void renderFocusApps()")
s=s[:idx]+allowance_page+"\n"+s[idx:]

# The previous widget patch replaced refreshSessionOptions with a visual alpha
# effect, leaving mode[0] changed without rebuilding the selected mode panel.
a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
mode_match=re.search(r'tile\.setOnClickListener\(v->\{mode\[0\]=(\w+);[^}]*\}\);',sheet)
if mode_match:
    line_start=sheet.rfind("\n",0,mode_match.start())+1
    indent=re.match(r'[ \t]*',sheet[line_start:]).group(0)
    value=mode_match.group(1)
    replacement=f'''{indent}final int selectedMode={value};
{indent}View.OnClickListener modeClick=v->{{mode[0]=selectedMode;getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putInt("session_setup_mode",selectedMode).apply();CadenceUiSounds.play(this,"select");dialog.dismiss();showSessionSheet();}};
{indent}wireFocusModeTree(tile,modeClick);'''
    sheet=sheet[:mode_match.start()]+replacement+sheet[mode_match.end():]
else:
    mode_match=re.search(r'View\.OnClickListener pick=v->\{mode\[0\]=(\w+);[^}]*\};',sheet)
    if mode_match:
        line_start=sheet.rfind("\n",0,mode_match.start())+1
        block_end=sheet.index("};",mode_match.start())+2
        indent=re.match(r'[ \t]*',sheet[line_start:]).group(0)
        value=mode_match.group(1)
        replacement=f'''{indent}final int selectedMode={value};
{indent}View.OnClickListener modeClick=v->{{mode[0]=selectedMode;refresh[0].run();CadenceUiSounds.play(this,"select");}};
{indent}wireFocusModeTree(tile,modeClick);'''
        sheet=sheet[:line_start]+replacement+sheet[block_end:]
    else: raise RuntimeError("No mode tile listener found; legacy alpha-only handler not repaired")
s=s[:a]+sheet+s[b:]

# Enforce explicit independence in source validation.
assert 'daily_allowance_packages' in e
assert 'allowancePackages(c).contains(pkg)' in e
assert 'allowancePackages(this)' in s
assert 'else if(target.equals("allowance_apps")) renderAllowanceApps();' in s
assert 'else if(target.equals("focus_apps")) renderFocusApps();' in s
assert 'private void renderApps()' in s


# Managed-device suspension reconciliation must include allowance-only apps too.
device=ROOT/"CadenceDevicePolicy.java"
d=device.read_text(encoding="utf-8")
a,b=span(d," static void reconcileSuspensions(Context c)")
reconcile=r''' static void reconcileSuspensions(Context c){
  if(!isDeviceOwner(c)||Build.VERSION.SDK_INT<24)return;
  boolean focusBlock=CadenceStore.focusActive(c)&&!"stopwatch".equals(CadenceStore.sessionMode(c))&&enabled(c,"advanced_block_split");
  Set<String> selected=CadenceEnforcement.selectedPackages(c);
  Set<String> tracked=new java.util.HashSet<>(selected);
  tracked.addAll(CadenceEnforcement.allowancePackages(c));
  for(String pkg:tracked){if(pkg==null||pkg.equals(c.getPackageName()))continue;
   boolean suspend=(selected.contains(pkg)&&focusBlock)||CadenceEnforcement.allowanceExceeded(c,pkg);
   try{dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},suspend);}catch(Exception ignored){}
  }
 }'''
d=d[:a]+reconcile+d[b:]
a,b=span(d," static void unsuspendIfManaged(Context c,String pkg)")
unsuspend=r''' static void unsuspendIfManaged(Context c,String pkg){
  if(Build.VERSION.SDK_INT<24||!isDeviceOwner(c))return;
  try{boolean selected=CadenceEnforcement.selectedPackages(c).contains(pkg);
   boolean focus=selected&&CadenceStore.focusActive(c)&&!"stopwatch".equals(CadenceStore.sessionMode(c))&&enabled(c,"advanced_block_split");
   boolean limit=CadenceEnforcement.allowanceExceeded(c,pkg);
   if(!focus&&!limit)dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},false);
  }catch(Exception ignored){}
 }'''
d=d[:a]+unsuspend+d[b:]
device.write_text(d,encoding="utf-8")
assert "tracked.addAll(CadenceEnforcement.allowancePackages(c))" in d

# Verify page separation and mode callback wiring in the compiled source tree.
a,b=span(s,"    private void showSessionSheet()")
sheet=s[a:b]
assert "wireFocusModeTree(tile,modeClick)" in sheet
assert "mode[0]=selectedMode" in sheet and "refresh[0].run()" in sheet
a,b=span(s,"    private void renderActiveFocus()")
focus=s[a:b]
for token in ("PenroseProgressView","startActiveTicker(clock)","focusIconOnly(\"◈\",\"Scene\")","focusIconOnly(\"♫\",\"Sound\")","Pause","End session"):
    assert token in focus,token
assert "focusControl(" not in focus
assert "new LinearLayout.LayoutParams(dp(116),dp(36))" in focus
assert 'else if(target.equals("focus_apps")) renderFocusApps();' in s
assert "CadenceEnforcement.focusSelectedPackages(this)" in s
assert "CadenceEnforcement.saveFocusSelectedPackages(this,chosen)" in s
# General Block page and allowance/category methods are deliberately not rewritten.
assert "private void renderApps()" in s
assert "private void showInlineCategoryPicker(String pkg)" in s
activity.write_text(s,encoding="utf-8")

gpath=Path("app/build.gradle")
g=gpath.read_text(encoding="utf-8")
g=re.sub(r"versionCode\s+\d+","versionCode 85",g,count=1)
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.85'",g,count=1)
gpath.write_text(g,encoding="utf-8")
print("PASS v85: recursive real mode hit-targets; Focus-only app preferences; icon-only Scene/Sound/Settings; compact bottom Pause/End controls")
