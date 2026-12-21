from pathlib import Path

PKG = Path("app/src/main/java/com/jeedaily/v3")
activity = PKG / "CadenceActivity.java"
s = activity.read_text()

# Attach the animated glass drawable to the scrolling viewport itself.
if "scroll.setBackground(new CadenceGlassBackground())" not in s:
    lines = s.splitlines()
    for i, line in enumerate(lines):
        if "ScrollView scroll=new ScrollView(this);" in line:
            line = line.replace("scroll.setBackgroundColor(Color.TRANSPARENT);", "")
            line = line.replace("scroll.setFillViewport(true);", "scroll.setFillViewport(true); scroll.setClipToPadding(false); scroll.setBackground(new CadenceGlassBackground()); scroll.setOverScrollMode(View.OVER_SCROLL_NEVER);")
            lines[i] = line
            break
    else:
        raise RuntimeError("ScrollView declaration not found")
    s = "\n".join(lines) + "\n"
s = s.replace("content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL);",
              "content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL); content.setBackgroundColor(Color.TRANSPARENT);", 1)

# Neon, slightly muted category palette and animated selection cards.
s = s.replace("int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};",
              "int[] colors={0xff55b7ff,0xffff526f,0xfff1f3ff};")
s = s.replace("0xff75aaff", "0xff55b7ff").replace("0xffef7777", "0xffff526f").replace("0xffe8e5ec", "0xfff1f3ff").replace("0xff76aaff", "0xff55b7ff")
s = s.replace("option.setBackground(bg(selected?0xff44384f:0xff211e29,17));",
'''android.graphics.drawable.GradientDrawable categorySurface=bg(selected?0xff29283b:0xff171923,17);
            categorySurface.setStroke(dp(selected?2:1),selected?colors[i]:0xff34394a);
            option.setBackground(categorySurface);option.setElevation(dp(selected?9:2));''')
s = s.replace('''option.setOnClickListener(v->{setAppCategory(pkg,category);CadenceUiSounds.play(this,"save");show("app_categories");});''',
'''option.setOnClickListener(v->{
                CadenceUiSounds.play(this,"select");
                option.animate().cancel();option.setScaleX(.965f);option.setScaleY(.965f);option.setAlpha(.82f);
                option.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(260).setInterpolator(new android.view.animation.OvershootInterpolator(1.35f)).withEndAction(()->{
                    setAppCategory(pkg,category);CadenceUiSounds.play(this,"save");show("app_categories");
                }).start();
            });''')

# One-way protections available during timed active sessions; they cannot be switched off.
anchor = '        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");'
if anchor not in s:
    raise RuntimeError("Active Focus controls insertion point not found")
if "LOCKED ON UNTIL SESSION ENDS" not in s:
    block = '''        if(!"stopwatch".equals(mode)){
            LinearLayout protections=new LinearLayout(this);protections.setOrientation(LinearLayout.VERTICAL);
            protections.setPadding(dp(12),dp(10),dp(12),dp(10));protections.setBackground(bg(0xff171923,16));
            TextView strictOption=optionRow("Strict mode",CadenceStore.strictMode(this)?"LOCKED ON":"OFF   ·   ENABLE");
            TextView homeOption=optionRow("Block home screen",CadenceStore.blockHomeScreen(this)?"LOCKED ON":"OFF   ·   ENABLE");
            strictOption.setOnClickListener(v->{if(!CadenceStore.strictMode(this)){CadenceStore.configureSessionOptions(this,true,CadenceStore.blockHomeScreen(this));CadenceUiSounds.play(this,"save");show("active_focus");}});
            homeOption.setOnClickListener(v->{if(!CadenceStore.blockHomeScreen(this)){CadenceStore.configureSessionOptions(this,CadenceStore.strictMode(this),true);CadenceUiSounds.play(this,"save");show("active_focus");}});
            protections.addView(strictOption,m(-1,dp(48),0,0,0,6));protections.addView(homeOption,m(-1,dp(48),0,0,0,0));
            protections.addView(txt("Once enabled, a protection stays on until this session ends.",9,0xffa9a8bb,false),m(-1,-2,0,6,0,0));
            content.addView(protections,m(-1,-2,0,dp(8),0,dp(8)));
        }
'''
    s = s.replace(anchor, block + anchor, 1)

# Route both the ordinary and strict emergency exit through the custom animated confirmation.
lines = s.splitlines()
replacements = 0
for i, line in enumerate(lines):
    if "end.setOnClickListener(v->new android.app.AlertDialog.Builder(this)" in line:
        lines[i] = '        end.setOnClickListener(v->showEndFocusDialog());'
        replacements += 1
    elif "emergency.setOnClickListener(v->new android.app.AlertDialog.Builder(this)" in line:
        lines[i] = '            emergency.setOnClickListener(v->showEndFocusDialog());'
        replacements += 1
s = "\n".join(lines) + "\n"
if replacements == 0 and "showEndFocusDialog()" not in s:
    raise RuntimeError("End Focus confirmation listener not found")

if "private void showEndFocusDialog()" not in s:
    method = '''
    private void showEndFocusDialog(){
        final android.app.Dialog dialog=new android.app.Dialog(this);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(22),dp(20),dp(22),dp(18));panel.setBackground(bg(0xff191923,24));panel.setElevation(dp(20));
        TextView glyph=txt("◈",26,0xffc99bff,true);glyph.setGravity(Gravity.CENTER);
        panel.addView(glyph,m(-1,dp(42),0,0,0,8));
        TextView title=txt(CadenceStore.strictMode(this)?"Emergency session exit":"End this focus session?",20,WHITE,true);title.setGravity(Gravity.CENTER);
        panel.addView(title,m(-1,-2,0,0,0,7));
        TextView detail=txt(CadenceStore.strictMode(this)?"This overrides the active strict lock. Use only when you need to stop immediately.":"Your completed focus time will be saved. You can return to Focus whenever you're ready.",11,0xffb8b7c8,false);detail.setGravity(Gravity.CENTER);
        panel.addView(detail,m(-1,-2,0,0,0,18));
        TextView keep=txt("KEEP FOCUSING",11,0xffe2d6f5,true);keep.setGravity(Gravity.CENTER);keep.setBackground(bg(0xff30283b,14));
        panel.addView(keep,m(-1,dp(48),0,0,0,8));
        TextView finish=txt(CadenceStore.strictMode(this)?"END SESSION ANYWAY":"END SESSION",11,0xffff8da4,true);finish.setGravity(Gravity.CENTER);
        finish.setBackground(bg(0xff3a202d,14));panel.addView(finish,m(-1,dp(48),0,0,0,0));
        keep.setOnClickListener(v->dialog.dismiss());
        finish.setOnClickListener(v->{dialog.dismiss();if(focusTicker!=null){focusTicker.cancel();focusTicker=null;}CadenceStore.stopFocus(this);show("focus");});
        dialog.setContentView(panel);android.view.Window w=dialog.getWindow();
        if(w!=null){w.setBackgroundDrawableResource(android.R.color.transparent);w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(36),-2);w.setGravity(Gravity.CENTER);w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);android.view.WindowManager.LayoutParams lp=w.getAttributes();lp.dimAmount=.78f;w.setAttributes(lp);}
        dialog.show();if(w!=null)w.setLayout(getResources().getDisplayMetrics().widthPixels-dp(36),-2);
        panel.setAlpha(0f);panel.setScaleX(.92f);panel.setScaleY(.92f);panel.setTranslationY(dp(18));
        panel.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f).setDuration(320).setInterpolator(new android.view.animation.OvershootInterpolator(.72f)).start();
    }
'''
    pos = s.find("    private void startActiveTicker(")
    if pos < 0:
        raise RuntimeError("Ticker method insertion point not found")
    s = s[:pos] + method + s[pos:]

activity.write_text(s)

# Strengthen the smoke so it remains visible across the full viewport.
bg = PKG / "CadenceGlassBackground.java"
b = bg.read_text()
b = b.replace("new int[]{0x3c9b6acb,0x22835bb2,0x0b68478f,0x00000000}",
              "new int[]{0x789b6acb,0x52835bb2,0x2b68478f,0x00000000}")
b = b.replace("new int[]{0x1c7952a7,0x096c4895,0x00000000}",
              "new int[]{0x407952a7,0x286c4895,0x00000000}")
b = b.replace("float x=w*phase,y=h*.14f,r=Math.max(w*.72f,h*.48f);",
              "float x=w*(.12f+.76f*phase),y=h*.16f,r=Math.max(w*.92f,h*.68f);")
b = b.replace("float x2=w*(.92f-phase*.45f),y2=h*.48f;",
              "float x2=w*(.88f-phase*.52f),y2=h*.58f;")
b = b.replace("motion.setDuration(14500L);","motion.setDuration(19000L);")
bg.write_text(b)
print("Cadence visual and Focus interaction repair applied")


# Replace the confusing one-dialog permission path with the actual Android 13+
# restricted-settings sequence: trigger warning, allow restricted settings, then enable service.
start = s.find("    private void renderPermissions() {")
end = s.find("    private void renderShorts() {", start)
if start < 0 or end < 0:
    raise RuntimeError("Could not locate permission setup screen for guided repair")
permission_method = r'''    private void renderPermissions() {
        header("Permission setup","Cadence needs your approval for usage monitoring and app blocking. Android controls these permissions; Cadence cannot switch them on itself.");
        content.addView(settingInfo("1 · Usage access", "Reads foreground app usage so daily limits can be calculated. It does not read passwords or message contents.",hasUsageAccess()?"Permission granted":"Permission required"));
        Button usage=button(hasUsageAccess()?"Review usage access":"Open Usage Access settings");
        usage.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
        content.addView(usage,m(-1,dp(50),0,10,0,18));

        content.addView(settingInfo("2 · Accessibility service", "Required for Cadence to detect the foreground app and enforce the app rules you selected.",hasAccessibilityAccess()?"Permission granted":"Permission required"));
        if(Build.VERSION.SDK_INT>=33 && !hasAccessibilityAccess()) {
            content.addView(settingInfo("Why Android blocks it","Because this Cadence build was installed as an APK, Android may classify its Accessibility service as a restricted setting. This is Android's security check, not a Cadence error.","Android 13 and newer"));
            content.addView(txt("Follow these steps in order. Don't skip Step 1.",12,0xffd9c7ef,true),m(-1,-2,0,2,0,8));

            Button step1=button("1 · Trigger Android's restriction notice");
            step1.setOnClickListener(v->openAccessibilitySettings());
            content.addView(step1,m(-1,dp(50),0,7,0,5));
            content.addView(txt("In Accessibility → Installed apps, tap Cadence. If Android shows “Restricted setting”, press OK. Then return to Cadence.",11,MUTED,false),m(-1,-2,0,0,0,12));

            Button step2=button("2 · Allow restricted settings");
            step2.setOnClickListener(v->openCadenceAppInfo());
            content.addView(step2,m(-1,dp(50),0,0,0,5));
            content.addView(txt("On Cadence App info, tap ⋮ in the top-right → Allow restricted settings → confirm. If the option is missing, make sure you completed Step 1 first.",11,MUTED,false),m(-1,-2,0,0,0,12));

            Button step3=button("3 · Enable Cadence Accessibility");
            step3.setOnClickListener(v->openAccessibilitySettings());
            content.addView(step3,m(-1,dp(50),0,0,0,8));
            content.addView(note("Back in Accessibility → Installed apps → Cadence, switch the service on and approve Android's confirmation. Return to Cadence; this page refreshes and checks the permission again."));
        } else {
            Button accessibility=button(hasAccessibilityAccess()?"Review Accessibility settings":"Open Accessibility settings");
            accessibility.setOnClickListener(v->openAccessibilitySettings());
            content.addView(accessibility,m(-1,dp(50),0,10,0,8));
            content.addView(note(hasAccessibilityAccess()?"Accessibility is enabled.":"Find Cadence under Installed apps and enable its service. Android will show a confirmation before granting access."));
        }
        content.addView(backButton("Back to Blocks","blocks"));
    }
'''
s = s[:start] + permission_method + s[end:]
activity.write_text(s)



# Cadence Blocks redesign: usage-first, distracting-only app selection, compact icon tiles,
# separate Reels / YouTube Shorts / other Shorts controls, and neon text/bar treatment.
from pathlib import Path
p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()

def replace_method(source, signature, next_signature, body):
    a = source.find(signature)
    b = source.find(next_signature, a + len(signature))
    if a < 0 or b < 0:
        raise RuntimeError("Missing method boundary: " + signature)
    return source[:a] + body + "\n\n" + source[b:]

blocks = r'''    private void renderBlocks() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Blocks","Review today's distracting-app usage before choosing what to restrict.");
        if(!hasUsageAccess()) {
            content.addView(settingInfo("Daily usage","Grant Usage Access to see today's time for distracting apps.","Permission required"));
            content.addView(backButton("Set up Usage Access","permissions"),m(-1,dp(48),0,8,0,12));
        } else {
            java.util.Calendar day=java.util.Calendar.getInstance();
            day.set(java.util.Calendar.HOUR_OF_DAY,0);day.set(java.util.Calendar.MINUTE,0);
            day.set(java.util.Calendar.SECOND,0);day.set(java.util.Calendar.MILLISECOND,0);
            java.util.Map<String,Long> today=readForegroundUsage(day.getTimeInMillis(),System.currentTimeMillis());
            java.util.ArrayList<java.util.Map.Entry<String,Long>> distracting=new java.util.ArrayList<>();
            for(java.util.Map.Entry<String,Long> e:today.entrySet())
                if(e.getValue()!=null&&e.getValue()>0&&"Distracting".equals(appCategory(e.getKey())))
                    distracting.add(e);
            distracting.sort((a,b)->Long.compare(b.getValue(),a.getValue()));
            long total=0;for(java.util.Map.Entry<String,Long> e:distracting)total+=e.getValue();
            LinearLayout summary=card();summary.setPadding(dp(14),dp(13),dp(14),dp(13));
            summary.setBackground(bg(0xff2c202d,18));
            summary.addView(txt("DISTRACTING APPS · TODAY",9,0xffff7189,true));
            summary.addView(txt(compactUsage(total),27,0xffff6b85,true),m(-1,-2,0,4,0,2));
            summary.addView(txt("Only apps you categorise as Distracting appear here.",10,MUTED,false));
            content.addView(summary,m(-1,-2,0,0,0,12));
            content.addView(section("TODAY'S APP USAGE"),m(-1,-2,0,2,0,8));
            if(distracting.isEmpty()) {
                content.addView(note("No distracting-app usage yet. Open App categories and mark the apps you want to monitor as Distracting."),m(-1,-2,0,0,0,8));
            } else {
                int limit=Math.min(12,distracting.size());
                for(int i=0;i<limit;i++) {
                    java.util.Map.Entry<String,Long> e=distracting.get(i);String pkg=e.getKey();
                    LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);
                    tile.setPadding(dp(10),dp(5),dp(11),dp(5));tile.setBackground(bg(0xff211e29,13));
                    ImageView icon=new ImageView(this);try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
                    tile.addView(icon,m(dp(32),dp(32),0,0,10,0));
                    LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
                    labels.addView(txt(appLabel(pkg),12,WHITE,true));
                    labels.addView(txt("DISTRACTING",8,0xffff667f,true),m(-1,-2,0,2,0,0));
                    tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
                    tile.addView(txt(compactUsage(e.getValue()),12,0xffff7189,true));
                    content.addView(tile,m(-1,dp(48),0,0,0,5));
                }
            }
            content.addView(navCard("Daily usage allowance","Choose a daily limit with the animated time picker",()->show("limit")),m(-1,-2,0,10,0,8));
        }
        java.util.Set<String> selected=CadenceEnforcement.selectedPackages(this);
        content.addView(section("APP BLOCKING"),m(-1,-2,0,10,0,8));
        content.addView(navCard("Choose distracting apps",selected.size()+" selected · Productive and Neutral apps are excluded",()->show("apps")),m(-1,-2,0,0,0,8));
        content.addView(section("SHORT-FORM CONTROLS"),m(-1,-2,0,12,0,8));
        content.addView(navCard("Instagram Reels","Separate Reels controls and daily usage",()->show("reels")),m(-1,-2,0,0,0,7));
        content.addView(navCard("YouTube Shorts","Separate Shorts controls from regular YouTube",()->show("shorts")),m(-1,-2,0,0,0,7));
        content.addView(navCard("Other Shorts","Other short-video apps and feeds",()->show("other_shorts")),m(-1,-2,0,0,0,7));
        content.addView(section("STATUS"),m(-1,-2,0,12,0,8));
        boolean active=CadenceEnforcement.isBlockingEnabled(this);
        Button toggle=button(active?"Pause app blocking":"Enable selected app blocking");
        toggle.setOnClickListener(v->{
            if(active){CadenceEnforcement.setBlockingEnabled(this,false);show("blocks");return;}
            if(!hasAccessibilityAccess()){show("permissions");return;}
            if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}
            CadenceEnforcement.setBlockingEnabled(this,true);show("blocks");
        });
        content.addView(toggle,m(-1,dp(50),0,0,0,8));
        content.addView(navCard("App categories","Choose Productive, Distracting or Neutral for each app",()->show("app_categories")),m(-1,-2,0,0,0,8));
        content.addView(navCard("Permissions & special access","Usage Access and Accessibility",()->show("permissions")),m(-1,-2,0,0,0,0));
    }'''
s = replace_method(s, "    private void renderBlocks() {", "    private void renderApps() {", blocks)

apps = r'''    private void renderApps() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Choose distracting apps","Only apps marked Distracting can be selected. Productive and Neutral apps stay untouched.");
        java.util.Set<String> selected=CadenceEnforcement.selectedPackages(this);
        android.content.pm.PackageManager pm=getPackageManager();
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)) {
            if(info.packageName.equals(getPackageName())||pm.getLaunchIntentForPackage(info.packageName)==null)continue;
            if("Distracting".equals(appCategory(info.packageName)))apps.add(info);
        }
        java.util.Collections.sort(apps,(a,b)->pm.getApplicationLabel(a).toString().compareToIgnoreCase(pm.getApplicationLabel(b).toString()));
        LinearLayout top=card();top.setPadding(dp(12),dp(10),dp(12),dp(10));
        top.addView(txt(selected.size()+" selected",14,0xffff7189,true));
        top.addView(txt("No app is preselected. You decide what to restrict.",10,MUTED,false),m(-1,-2,0,3,0,0));
        content.addView(top,m(-1,-2,0,0,0,10));
        content.addView(navCard("Manage app categories","Mark only genuinely distracting apps as Distracting",()->show("app_categories")),m(-1,-2,0,0,0,10));
        EditText search=edit("Search distracting apps");content.addView(search,m(-1,dp(46),0,0,0,10));
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);content.addView(list);
        java.util.ArrayList<android.widget.CheckBox> checks=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:apps) {
            String label=pm.getApplicationLabel(info).toString();
            LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);
            tile.setPadding(dp(9),dp(4),dp(9),dp(4));tile.setBackground(bg(0xff211e29,12));
            ImageView icon=new ImageView(this);try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
            tile.addView(icon,m(dp(30),dp(30),0,0,9,0));
            LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
            labels.addView(txt(label,12,WHITE,true));
            labels.addView(txt(compactUsage(readTodayPackageUsage(info.packageName)),8,MUTED,false),m(-1,-2,0,2,0,0));
            tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
            android.widget.CheckBox check=new android.widget.CheckBox(this);
            check.setButtonTintList(android.content.res.ColorStateList.valueOf(0xffff647e));
            check.setChecked(selected.contains(info.packageName));check.setTag(info.packageName);
            tile.addView(check,m(dp(38),dp(42),2,0,0,0));
            tile.setOnClickListener(v->check.setChecked(!check.isChecked()));
            list.addView(tile,m(-1,dp(46),0,0,0,4));checks.add(check);
            tile.setTag(label.toLowerCase(java.util.Locale.ROOT));
        }
        search.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence c,int st,int n,int after){}
            public void onTextChanged(CharSequence c,int st,int before,int count){String q=c.toString().trim().toLowerCase(java.util.Locale.ROOT);for(int i=0;i<list.getChildCount();i++){View row=list.getChildAt(i);row.setVisibility(((String)row.getTag()).contains(q)?View.VISIBLE:View.GONE);}}
            public void afterTextChanged(android.text.Editable e){}
        });
        if(apps.isEmpty())content.addView(note("No apps are categorised as Distracting yet. Open App categories, choose an app, and set its category to Distracting. YouTube is not suggested or preselected."),m(-1,-2,0,0,0,8));
        Button save=button("Save selected apps");
        content.addView(save,m(-1,dp(50),0,12,0,8));
        save.setOnClickListener(v->{java.util.HashSet<String> chosen=new java.util.HashSet<>();for(android.widget.CheckBox cb:checks)if(cb.isChecked())chosen.add((String)cb.getTag());CadenceEnforcement.saveSelectedPackages(this,chosen);show("blocks");});
        content.addView(backButton("Back to Blocks","blocks"));
    }

    private long readTodayPackageUsage(String pkg) {
        if(!hasUsageAccess())return 0L;
        java.util.Calendar day=java.util.Calendar.getInstance();
        day.set(java.util.Calendar.HOUR_OF_DAY,0);day.set(java.util.Calendar.MINUTE,0);
        day.set(java.util.Calendar.SECOND,0);day.set(java.util.Calendar.MILLISECOND,0);
        return readForegroundUsage(day.getTimeInMillis(),System.currentTimeMillis()).getOrDefault(pkg,0L);
    }'''
s = replace_method(s, "    private void renderApps() {", "    private void restoreCadenceFocusAudio() {", apps)

# Dedicated independent short-form configuration windows.
s = s.replace('else if(target.equals("shorts")) renderShorts();',
              'else if(target.equals("shorts")) renderShorts();\n        else if(target.equals("reels")) renderReels();\n        else if(target.equals("other_shorts")) renderOtherShorts();',1)

shorts = r'''    private void renderShorts() {
        renderShortSurface("YouTube Shorts","com.google.android.youtube","youtube_shorts_enabled",
            "Only the Shorts surface is targeted; regular YouTube video browsing is intended to remain available.",
            "YouTube's interface changes frequently. The rule uses the selected Shorts navigation surface, not a blanket YouTube app block.");
    }
    private void renderReels() {
        renderShortSurface("Instagram Reels","com.instagram.android","instagram_reels_enabled",
            "Only the Reels surface is targeted; the rest of Instagram is intended to remain available.",
            "Instagram may change its accessibility labels between releases. If the Reels tab cannot be identified, Cadence leaves the app open rather than blocking all Instagram.");
    }
    private void renderOtherShorts() {
        header("Other Shorts","Manage additional short-video apps separately.");
        content.addView(settingInfo("Other short-video apps","Choose a specific app in App categories and mark it Distracting if you want to restrict the whole app.","Separate from Reels and YouTube Shorts"));
        content.addView(note("This window is kept separate so other short-video apps can be added without mixing them with Instagram Reels or YouTube Shorts. No third-party app is selected automatically."));
        content.addView(navCard("Choose distracting apps","Select only apps you have categorised as Distracting",()->show("apps")),m(-1,-2,0,8,0,8));
        content.addView(backButton("Back to Blocks","blocks"));
    }
    private void renderShortSurface(String title,String pkg,String key,String detail,String caveat) {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header(title,"A dedicated control for this short-form feed.");
        boolean installed=getPackageManager().getLaunchIntentForPackage(pkg)!=null;
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean enabled=prefs.getBoolean(key,false);
        ImageView icon=new ImageView(this);try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
        LinearLayout identity=card();identity.setGravity(Gravity.CENTER_VERTICAL);identity.setOrientation(LinearLayout.HORIZONTAL);
        if(installed)identity.addView(icon,m(dp(42),dp(42),0,0,12,0));
        LinearLayout name=new LinearLayout(this);name.setOrientation(LinearLayout.VERTICAL);
        name.addView(txt(title,15,WHITE,true));name.addView(txt(installed?"APP INSTALLED":"APP NOT INSTALLED",8,MUTED,true),m(-1,-2,0,3,0,0));
        identity.addView(name,new LinearLayout.LayoutParams(0,-2,1));
        TextView state=txt(enabled?"ON":"OFF",10,enabled?0xffff7189:MUTED,true);identity.addView(state);
        content.addView(identity,m(-1,-2,0,0,0,12));
        content.addView(note(detail),m(-1,-2,0,0,0,8));
        Button toggle=button(enabled?"Turn off this feed rule":"Turn on this feed rule");
        toggle.setOnClickListener(v->{if(!hasAccessibilityAccess()){show("permissions");return;}prefs.edit().putBoolean(key,!prefs.getBoolean(key,false)).apply();CadenceUiSounds.play(this,"save");show(page);});
        content.addView(toggle,m(-1,dp(50),0,8,0,8));
        content.addView(note(caveat),m(-1,-2,0,0,0,8));
        content.addView(backButton("Back to Blocks","blocks"),m(-1,dp(50),0,12,0,0));
    }'''
s = replace_method(s, "    private void renderShorts() {", "    private View settingInfo(", shorts)

# Use the animated hour/minute picker for the daily allowance instead of a static list.
limit = r'''    private void renderLimit() {
        header("Daily usage allowance","Set the daily usage allowance for distracting-app monitoring.");
        LinearLayout box=card();
        box.addView(txt("DAILY ALLOWANCE",10,MUTED,true));
        int current=Math.max(5,Math.min(720,CadenceStore.limitMinutes(this)));
        TextView chosen=optionRow("Daily allowance",compactUsage(current*60000L));
        chosen.setOnClickListener(v->pickMinutes("Daily allowance",current,value->{
            CadenceStore.setLimitMinutes(this,value);
            show("limit");
        }));
        box.addView(chosen,m(-1,dp(58),0,10,0,10));
        box.addView(txt("Today's distracting-app usage: "+compactUsage(readDistractingUsageToday()),13,0xffff7189,true));
        Button save=button("Save allowance");
        save.setOnClickListener(v->{android.widget.Toast.makeText(this,"Daily allowance saved",android.widget.Toast.LENGTH_SHORT).show();show("blocks");});
        box.addView(save,m(-1,dp(50),0,12,0,0));content.addView(box);
        content.addView(note("Usage is measured from Android Usage Access. The allowance is currently a visible tracking target; automatic per-app limit enforcement is not enabled by this setting."));
        content.addView(backButton("Back to Blocks","blocks"));
    }
    private long readDistractingUsageToday() {
        if(!hasUsageAccess())return 0L;
        java.util.Calendar day=java.util.Calendar.getInstance();
        day.set(java.util.Calendar.HOUR_OF_DAY,0);day.set(java.util.Calendar.MINUTE,0);
        day.set(java.util.Calendar.SECOND,0);day.set(java.util.Calendar.MILLISECOND,0);
        long total=0L;
        for(java.util.Map.Entry<String,Long> e:readForegroundUsage(day.getTimeInMillis(),System.currentTimeMillis()).entrySet())
            if("Distracting".equals(appCategory(e.getKey()))&&e.getValue()!=null)total+=e.getValue();
        return total;
    }'''
s = replace_method(s, "    private void renderLimit() {", "    private void renderPermissions() {", limit)

# Add subtle neon glow to the exact blue/red category typography.
old = 'private TextView txt(String s,int size,int color,boolean bold) { TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return t; }'
new = '''private TextView txt(String s,int size,int color,boolean bold) { TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);if(color==0xff55b7ff)t.setShadowLayer(dp(5),0,0,0x9955b7ff);else if(color==0xffff526f||color==0xffff7189||color==0xffff667f)t.setShadowLayer(dp(5),0,0,0x99ff526f);return t; }'''
if old in s:s=s.replace(old,new,1)
else:raise RuntimeError("txt helper not found")

# Neon category bars: luminous gradients rather than flat fills.
s=s.replace('int[] colors={0xff568fe8,0xffe16d76,0xfff1f3ff};','int[] colors={0xff55b7ff,0xffff526f,0xfff1f3ff};')
s=s.replace('segment.setBackgroundColor(colors[i]);bar.addView(segment,new LinearLayout.LayoutParams(0,dp(14),(float)categories[i]));',
'''android.graphics.drawable.GradientDrawable glow=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{i==0?0xffa6e0ff:(i==1?0xffffa1b0:0xffffffff),colors[i]});glow.setCornerRadius(dp(8));segment.setBackground(glow);segment.setElevation(dp(5));bar.addView(segment,new LinearLayout.LayoutParams(0,dp(14),(float)categories[i]));''')
s=s.replace('v.setBackgroundColor(0xffe16d76);','v.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,new int[]{0xffffa1b0,0xffff526f}));')
s=s.replace('v.setBackgroundColor(0xff568fe8);','v.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,new int[]{0xffa6e0ff,0xff55b7ff}));')

p.write_text(s)

# Enforce selected app rules only for apps categorised as Distracting.
ep=Path("app/src/main/java/com/jeedaily/v3/CadenceEnforcement.java")
e=ep.read_text()
old='''        boolean selected=(CadenceStore.focusActive(c) || isBlockingEnabled(c)) && selectedPackages(c).contains(packageName);'''
new='''        boolean distracting=c.getSharedPreferences("cadence_app_categories",Context.MODE_PRIVATE)
            .getString("category_"+packageName,"Neutral").equals("Distracting");
        boolean selected=distracting && (CadenceStore.focusActive(c) || isBlockingEnabled(c)) && selectedPackages(c).contains(packageName);'''
if old not in e:raise RuntimeError("selected enforcement expression missing")
e=e.replace(old,new,1)
ep.write_text(e)

print("Cadence Blocks, usage-first UI, compact app tiles, short-form windows and neon glow applied")



# Surface-specific enforcement for Instagram Reels and YouTube Shorts.
from pathlib import Path
svc_path=Path("app/src/main/java/com/jeedaily/v3/CadenceAccessibilityService.java")
svc_path.write_text(r'''package com.jeedaily.v3;

import android.accessibilityservice.AccessibilityService;
import android.content.Intent;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;

public class CadenceAccessibilityService extends AccessibilityService {
    private String lastBlockedPackage = "";
    private String lastBlockedSurface = "";
    private long lastLaunchAt = 0L;

    @Override public void onAccessibilityEvent(AccessibilityEvent event) {
        if (event == null || event.getPackageName() == null) return;
        String foreground = event.getPackageName().toString();
        getSharedPreferences("cadence_v4", MODE_PRIVATE).edit()
            .putString("last_foreground_package", foreground)
            .putLong("last_foreground_seen_at", System.currentTimeMillis())
            .apply();

        String surface = matchingShortSurface(foreground, event);
        boolean appBlocked = CadenceEnforcement.shouldBlock(this, foreground);
        if (!appBlocked && surface == null) return;

        long now = System.currentTimeMillis();
        String identity = foreground + ":" + (surface == null ? "app" : surface);
        if (identity.equals(lastBlockedPackage + ":" + lastBlockedSurface) && now-lastLaunchAt < 1200L) return;
        lastBlockedPackage = foreground;
        lastBlockedSurface = surface == null ? "app" : surface;
        lastLaunchAt = now;
        try {
            if(CadenceEnforcement.isHomeScreenPackage(this,foreground)) {
                Intent focus=new Intent(this,CadenceActivity.class);
                focus.putExtra("cadence_return_to_focus",true);
                focus.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
                startActivity(focus);
            } else {
                Intent block = new Intent(this, CadenceBlockedActivity.class);
                block.putExtra("blocked_app", foreground);
                if(surface!=null) block.putExtra("blocked_surface",surface);
                block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
                startActivity(block);
            }
        } catch (Exception ignored) { }
    }

    private String matchingShortSurface(String pkg, AccessibilityEvent event) {
        android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        String label=null;
        if("com.google.android.youtube".equals(pkg) && p.getBoolean("youtube_shorts_enabled",false)) label="shorts";
        else if("com.instagram.android".equals(pkg) && p.getBoolean("instagram_reels_enabled",false)) label="reels";
        if(label==null)return null;
        AccessibilityNodeInfo source=event.getSource();
        if(source!=null && hasSelectedLabel(source,label,0,new int[]{0}))return label;
        AccessibilityNodeInfo root=getRootInActiveWindow();
        if(root!=null && hasSelectedLabel(root,label,0,new int[]{0}))return label;
        return null;
    }

    private boolean hasSelectedLabel(AccessibilityNodeInfo node,String label,int depth,int[] visited) {
        if(node==null||depth>12||visited[0]>250)return false;
        visited[0]++;
        CharSequence text=node.getText(),desc=node.getContentDescription();
        String a=text==null?"":text.toString().toLowerCase(java.util.Locale.ROOT);
        String b=desc==null?"":desc.toString().toLowerCase(java.util.Locale.ROOT);
        boolean matches=("shorts".equals(label)&&(a.equals("shorts")||b.equals("shorts")||a.contains("youtube shorts")||b.contains("youtube shorts")))
            ||("reels".equals(label)&&(a.equals("reels")||b.equals("reels")||a.contains("instagram reels")||b.contains("instagram reels")));
        if(matches && node.isSelected())return true;
        for(int i=0;i<node.getChildCount();i++){
            AccessibilityNodeInfo child=node.getChild(i);
            if(child!=null){
                boolean found=hasSelectedLabel(child,label,depth+1,visited);
                child.recycle();
                if(found)return true;
            }
        }
        return false;
    }

    @Override public void onInterrupt() { }
}
''')

blocked_path=Path("app/src/main/java/com/jeedaily/v3/CadenceBlockedActivity.java")
b=blocked_path.read_text()
b=b.replace('String app=getIntent().getStringExtra("blocked_app");','String app=getIntent().getStringExtra("blocked_app");\n        String surface=getIntent().getStringExtra("blocked_surface");\n        boolean feedBlocked=surface!=null&&!surface.isEmpty();')
b=b.replace('title.setText("This app is blocked");','title.setText(feedBlocked?"This feed is blocked":"This app is blocked");')
b=b.replace('detail.setText("Your Cadence restriction is active. The selected app"+(app==null?"":" ("+app+")")+" is unavailable during this block.");','detail.setText(feedBlocked?"Your Cadence "+surface+" restriction is active. The rest of the app is not selected for blocking.":"Your Cadence restriction is active. The selected app"+(app==null?"":" ("+app+")")+" is unavailable during this block.");')
blocked_path.write_text(b)
print("Cadence surface-specific Reels and Shorts enforcement applied")


# Final user-requested Cadence correction pass (fixed glass backdrop, Blocks flow, and vertical Schedule slides).
from pathlib import Path
PKG = Path("app/src/main/java/com/jeedaily/v3")
activity = PKG / "CadenceActivity.java"
s = activity.read_text()

def replace_method_final(source, signature, next_signature, body):
    a = source.find(signature)
    b = source.find(next_signature, a + len(signature))
    if a < 0 or b < 0:
        raise RuntimeError("Missing method boundary: " + signature)
    return source[:a] + body + "\n\n" + source[b:]

# Keep the animated glass glow on the fixed page shell only. The ScrollView stays transparent.
s = s.replace(
    'ScrollView scroll=new ScrollView(this); scroll.setFillViewport(true); scroll.setClipToPadding(false); scroll.setBackground(new CadenceGlassBackground()); scroll.setOverScrollMode(View.OVER_SCROLL_NEVER);scroll.setClipToPadding(false);scroll.addView(content);',
    'ScrollView scroll=new ScrollView(this); scroll.setFillViewport(true); scroll.setClipToPadding(false); scroll.setBackgroundColor(Color.TRANSPARENT); scroll.setOverScrollMode(View.OVER_SCROLL_NEVER);scroll.addView(content);',
    1
)
if 'scroll.setBackground(new CadenceGlassBackground())' in s:
    raise RuntimeError("ScrollView still owns a moving glass background")

# Blocks page: no app-blocking switch and no App Categories shortcut.
# App categorisation is handled directly by the all-apps picker.
blocks = r'''    private void renderBlocks() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Blocks","See distracting-app usage and manage short-form feeds separately.");

        if(!hasUsageAccess()) {
            content.addView(settingInfo("Daily app usage","Grant Usage Access to calculate today's usage accurately.","Permission required"));
            content.addView(backButton("Set up Usage Access","permissions"),m(-1,dp(48),0,8,0,12));
        } else {
            java.util.Calendar day=java.util.Calendar.getInstance();
            day.set(java.util.Calendar.HOUR_OF_DAY,0);day.set(java.util.Calendar.MINUTE,0);
            day.set(java.util.Calendar.SECOND,0);day.set(java.util.Calendar.MILLISECOND,0);
            java.util.Map<String,Long> today=readForegroundUsage(day.getTimeInMillis(),System.currentTimeMillis());
            java.util.ArrayList<java.util.Map.Entry<String,Long>> distracting=new java.util.ArrayList<>();
            for(java.util.Map.Entry<String,Long> e:today.entrySet())
                if(e.getValue()!=null&&e.getValue()>0&&"Distracting".equals(appCategory(e.getKey())))
                    distracting.add(e);
            distracting.sort((a,b)->Long.compare(b.getValue(),a.getValue()));
            long total=0L;for(java.util.Map.Entry<String,Long> e:distracting)total+=e.getValue();

            LinearLayout summary=card();summary.setPadding(dp(14),dp(12),dp(14),dp(12));
            summary.setBackground(bg(0xff2c202d,18));
            summary.addView(txt("DISTRACTING APPS · TODAY",9,0xffff7189,true));
            summary.addView(txt(compactUsage(total),25,0xffff6b85,true),m(-1,-2,0,3,0,2));
            summary.addView(txt("Usage from apps you have categorised as Distracting.",10,MUTED,false));
            content.addView(summary,m(-1,-2,0,0,0,12));

            content.addView(section("TODAY'S USAGE"),m(-1,-2,0,1,0,8));
            int count=Math.min(8,distracting.size());
            if(count==0) {
                content.addView(note("No apps are marked Distracting yet. Choose apps below to start tracking them here."),m(-1,-2,0,0,0,8));
            } else {
                for(int i=0;i<count;i++) {
                    java.util.Map.Entry<String,Long> e=distracting.get(i);String pkg=e.getKey();
                    LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);
                    tile.setPadding(dp(9),dp(4),dp(10),dp(4));tile.setBackground(bg(0xff211e29,12));
                    ImageView icon=new ImageView(this);
                    try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
                    tile.addView(icon,m(dp(29),dp(29),0,0,9,0));
                    LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
                    labels.addView(txt(appLabel(pkg),11,WHITE,true));
                    labels.addView(txt("DISTRACTING",7,0xffff667f,true),m(-1,-2,0,1,0,0));
                    tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
                    tile.addView(txt(compactUsage(e.getValue()),11,0xffff7189,true));
                    content.addView(tile,m(-1,dp(42),0,0,0,4));
                }
            }
            content.addView(navCard("Daily usage allowance","Adjust the daily tracking target",()->show("limit")),m(-1,-2,0,8,0,10));
        }

        content.addView(section("CHOOSE DISTRACTING APPS"),m(-1,-2,0,8,0,7));
        content.addView(navCard("Choose apps","Browse every installed app and mark the ones you want tracked as Distracting",()->show("apps")),m(-1,-2,0,0,0,12));

        content.addView(section("SHORT-FORM FEEDS"),m(-1,-2,0,4,0,8));
        addShortControlTile("Instagram Reels","Only the Reels feed · Instagram remains available","com.instagram.android","reels");
        addShortControlTile("YouTube Shorts","Only the Shorts feed · regular YouTube remains available","com.google.android.youtube","shorts");
        addShortControlTile("Other Shorts","Separate controls for other short-video feeds",null,"other_shorts");

        content.addView(navCard("Permissions","Usage Access and Accessibility status",()->show("permissions")),m(-1,-2,0,12,0,0));
    }

    private void addShortControlTile(String title,String subtitle,String pkg,String destination) {
        LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);
        tile.setPadding(dp(10),dp(6),dp(11),dp(6));tile.setBackground(bg(0xff211e29,13));
        ImageView icon=new ImageView(this);
        try {
            if(pkg!=null)icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));
            else icon.setImageResource(android.R.drawable.ic_media_play);
        } catch(Exception ignored) { icon.setImageResource(android.R.drawable.ic_media_play); }
        tile.addView(icon,m(dp(31),dp(31),0,0,10,0));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt(title,12,WHITE,true));
        labels.addView(txt(subtitle,9,MUTED,false),m(-1,-2,0,2,0,0));
        tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        tile.addView(txt("›",22,0xffc9b4e0,true));
        tile.setOnClickListener(v->show(destination));
        content.addView(tile,m(-1,dp(54),0,0,0,6));
    }'''
s = replace_method_final(s, "    private void renderBlocks() {", "    private void renderApps() {", blocks)

# All launchable apps are shown. Checking an app assigns it to Distracting; unchecking removes
# that classification. This picker does not enable whole-app blocking.
apps = r'''    private void renderApps() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        header("Choose distracting apps","All installed apps are listed. Select any app to add it to your Distracting category.");
        android.content.pm.PackageManager pm=getPackageManager();
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(android.content.pm.PackageManager.GET_META_DATA)) {
            if(info.packageName.equals(getPackageName()))continue;
            if(pm.getLaunchIntentForPackage(info.packageName)==null)continue;
            apps.add(info);
        }
        java.util.Collections.sort(apps,(a,b)->pm.getApplicationLabel(a).toString().compareToIgnoreCase(pm.getApplicationLabel(b).toString()));

        LinearLayout summary=card();summary.setPadding(dp(12),dp(10),dp(12),dp(10));
        summary.addView(txt("YOUR DISTRACTING LIST",9,0xffff7189,true));
        summary.addView(txt("Selected apps are categorised as Distracting for usage tracking. No app is blocked from this screen.",10,MUTED,false),m(-1,-2,0,3,0,0));
        content.addView(summary,m(-1,-2,0,0,0,10));

        EditText search=edit("Search all installed apps");
        content.addView(search,m(-1,dp(46),0,0,0,10));
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);
        content.addView(list);
        java.util.ArrayList<android.widget.CheckBox> checks=new java.util.ArrayList<>();
        java.util.ArrayList<String> packages=new java.util.ArrayList<>();

        for(android.content.pm.ApplicationInfo info:apps) {
            String pkg=info.packageName;
            String label=pm.getApplicationLabel(info).toString();
            LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);
            tile.setPadding(dp(9),dp(4),dp(9),dp(4));tile.setBackground(bg(0xff211e29,12));
            ImageView icon=new ImageView(this);
            try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
            tile.addView(icon,m(dp(30),dp(30),0,0,9,0));

            LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
            labels.addView(txt(label,12,WHITE,true));
            String category=appCategory(pkg);
            labels.addView(txt("DISTRACTING".equals(category)?"ADDED TO DISTRACTING":category.toUpperCase(java.util.Locale.ROOT),8,
                "Distracting".equals(category)?0xffff7189:MUTED,true),m(-1,-2,0,2,0,0));
            tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));

            android.widget.CheckBox check=new android.widget.CheckBox(this);
            check.setButtonTintList(android.content.res.ColorStateList.valueOf(0xffff647e));
            check.setChecked("Distracting".equals(category));
            tile.addView(check,m(dp(38),dp(42),2,0,0,0));
            tile.setOnClickListener(v->check.setChecked(!check.isChecked()));
            list.addView(tile,m(-1,dp(46),0,0,0,4));
            tile.setTag(label.toLowerCase(java.util.Locale.ROOT));
            checks.add(check);packages.add(pkg);
        }

        search.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence c,int st,int n,int after){}
            public void onTextChanged(CharSequence c,int st,int before,int count){
                String q=c.toString().trim().toLowerCase(java.util.Locale.ROOT);
                for(int i=0;i<list.getChildCount();i++){
                    View row=list.getChildAt(i);
                    row.setVisibility(((String)row.getTag()).contains(q)?View.VISIBLE:View.GONE);
                }
            }
            public void afterTextChanged(android.text.Editable e){}
        });

        if(apps.isEmpty())content.addView(note("No launchable apps were found on this device."),m(-1,-2,0,0,0,8));
        Button save=button("Save distracting apps");
        content.addView(save,m(-1,dp(50),0,12,0,8));
        save.setOnClickListener(v->{
            for(int i=0;i<packages.size();i++) {
                String pkg=packages.get(i);
                if(checks.get(i).isChecked())setAppCategory(pkg,"Distracting");
                else if("Distracting".equals(appCategory(pkg)))setAppCategory(pkg,"Neutral");
            }
            CadenceUiSounds.play(this,"save");
            show("blocks");
        });
        content.addView(backButton("Back to Blocks","blocks"));
    }'''
s = replace_method_final(s, "    private void renderApps() {", "    private void restoreCadenceFocusAudio() {", apps)

# Schedule: three recommended sessions, one vertical swipe per session, with a distinct create box.
schedule = r'''    private void renderSchedule() {
        content.setPadding(dp(20),dp(18),dp(20),dp(24));
        content.addView(txt("CADENCE  /  YOUR ROUTINE",10,GREEN,true),m(-1,-2,0,0,0,7));
        content.addView(txt("Schedules",28,WHITE,true));
        content.addView(txt("Start with a recommendation, then make it fit your day.",12,MUTED,false),m(-1,-2,0,4,0,15));
        content.addView(section("RECOMMENDED STUDY SESSIONS"),m(-1,-2,0,0,0,5));
        content.addView(txt("Swipe vertically to move between sessions.",10,MUTED,false),m(-1,-2,0,0,0,9));

        String[][] templates={
            {"Morning Session","08:00 AM","10:00 AM","Mon,Tue,Wed,Thu,Fri","01","A calm start · build momentum early"},
            {"Afternoon Session","12:00 PM","02:00 PM","Mon,Tue,Wed,Thu,Fri","02","A focused middle block · keep the day moving"},
            {"Evening Session","04:00 PM","06:00 PM","Mon,Tue,Wed,Thu,Fri","03","A final deep-work window · finish deliberately"}
        };

        android.widget.ViewFlipper carousel=new android.widget.ViewFlipper(this);
        carousel.setMeasureAllChildren(false);
        final float[] touchY={0f};
        final TextView pager=txt("01  /  03     ●  ○  ○",9,0xffd4c1e8,true);
        final String[] dots={"●  ○  ○","○  ●  ○","○  ○  ●"};
        final Runnable[] updatePager={()->pager.setText(String.format(java.util.Locale.ROOT,"%02d  /  03     %s",carousel.getDisplayedChild()+1,dots[carousel.getDisplayedChild()]))};

        for(int i=0;i<templates.length;i++) {
            String[] t=templates[i];
            LinearLayout slide=new LinearLayout(this);slide.setOrientation(LinearLayout.VERTICAL);
            slide.setPadding(dp(17),dp(17),dp(17),dp(16));
            android.graphics.drawable.GradientDrawable surface=bg(0xff292532,22);
            surface.setStroke(dp(1),i==0?0xff806a9a:(i==1?0xff5c587f:0xff80617e));
            slide.setBackground(surface);slide.setElevation(dp(8));

            LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
            TextView number=txt(t[4],9,0xffddc9f1,true);number.setGravity(Gravity.CENTER);
            number.setBackground(bg(0xff40364d,14));top.addView(number,m(dp(30),dp(28),0,0,9,0));
            top.addView(txt("RECOMMENDED",8,0xffd5c1e9,true));
            slide.addView(top);

            slide.addView(txt(t[0],22,WHITE,true),m(-1,-2,0,14,0,4));
            slide.addView(txt(t[5],10,MUTED,false),m(-1,-2,0,0,0,13));
            LinearLayout time=new LinearLayout(this);time.setGravity(Gravity.CENTER_VERTICAL);
            time.addView(txt(t[1],23,0xffe4d6f2,true),new LinearLayout.LayoutParams(0,-2,1));
            time.addView(txt("TO",8,MUTED,true));
            TextView end=txt(t[2],23,0xffe4d6f2,true);end.setGravity(Gravity.RIGHT);
            time.addView(end,new LinearLayout.LayoutParams(0,-2,1));
            slide.addView(time,m(-1,-2,0,0,0,7));
            slide.addView(txt("MONDAY  –  FRIDAY",8,MUTED,true),m(-1,-2,0,0,0,13));

            Button use=button("Use this recommendation");
            final String name=t[0],start=t[1],finish=t[2],days=t[3];
            use.setOnClickListener(v->openScheduleTemplate(name,start,finish,days));
            slide.addView(use,m(-1,dp(46),0,0,0,0));
            carousel.addView(slide,new android.widget.ViewFlipper.LayoutParams(-1,-2));
        }

        android.view.View.OnTouchListener swipeListener=(v,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){touchY[0]=event.getY();return true;}
            if(event.getAction()==android.view.MotionEvent.ACTION_UP){
                float delta=event.getY()-touchY[0];
                if(Math.abs(delta)>dp(42)){
                    if(delta<0 && carousel.getDisplayedChild()<2){
                        carousel.setInAnimation(new android.view.animation.TranslateAnimation(0,0,dp(70),0));
                        carousel.setOutAnimation(new android.view.animation.TranslateAnimation(0,0,0,-dp(55)));
                        carousel.getInAnimation().setDuration(230);carousel.getOutAnimation().setDuration(180);
                        carousel.showNext();
                    } else if(delta>0 && carousel.getDisplayedChild()>0){
                        carousel.setInAnimation(new android.view.animation.TranslateAnimation(0,0,-dp(70),0));
                        carousel.setOutAnimation(new android.view.animation.TranslateAnimation(0,0,0,dp(55)));
                        carousel.getInAnimation().setDuration(230);carousel.getOutAnimation().setDuration(180);
                        carousel.showPrevious();
                    }
                    updatePager[0].run();
                }
                return true;
            }
            return true;
        };
        carousel.setOnTouchListener(swipeListener);
        for(int i=0;i<carousel.getChildCount();i++)carousel.getChildAt(i).setOnTouchListener(swipeListener);
        content.addView(carousel,m(-1,-2,0,0,0,8));
        pager.setGravity(Gravity.CENTER);
        content.addView(pager,m(-1,dp(28),0,0,0,12));

        LinearLayout create=new LinearLayout(this);create.setOrientation(LinearLayout.HORIZONTAL);
        create.setGravity(Gravity.CENTER_VERTICAL);create.setPadding(dp(15),dp(14),dp(14),dp(14));
        android.graphics.drawable.GradientDrawable createSurface=bg(0xff30263a,20);
        createSurface.setStroke(dp(1),0xffa17dbb);
        create.setBackground(createSurface);create.setElevation(dp(12));create.setTranslationZ(dp(3));
        LinearLayout createText=new LinearLayout(this);createText.setOrientation(LinearLayout.VERTICAL);
        createText.addView(txt("YOUR ROUTINE · CUSTOM",8,0xffe0c8f5,true));
        createText.addView(txt("Create your own schedule",16,WHITE,true),m(-1,-2,0,4,0,3));
        createText.addView(txt("Choose your days, hours and study blocks.",9,0xffc7b7d1,false));
        create.addView(createText,new LinearLayout.LayoutParams(0,-2,1));
        TextView plus=txt("＋",24,0xffead9fa,true);plus.setGravity(Gravity.CENTER);
        plus.setBackground(bg(0xff51405f,16));create.addView(plus,m(dp(40),dp(40),8,0,0,0));
        create.setOnClickListener(v->{resetScheduleDraft();show("create_schedule");});
        content.addView(create,m(-1,-2,0,0,0,18));

        org.json.JSONArray routines=savedSchedules();
        content.addView(section("YOUR SCHEDULES  ·  "+routines.length()),m(-1,-2,0,0,0,9));
        if(routines.length()==0) {
            LinearLayout empty=card();empty.setPadding(dp(14),dp(14),dp(14),dp(14));
            empty.setBackground(bg(0xff211f27,16));
            empty.addView(txt("No custom schedules yet",13,WHITE,true));
            empty.addView(txt("Your saved routines will appear here.",10,MUTED,false),m(-1,-2,0,4,0,0));
            content.addView(empty,m(-1,-2,0,0,0,8));
        }
        for(int i=0;i<routines.length();i++) {
            org.json.JSONObject item=routines.optJSONObject(i);if(item==null)continue;
            final String id=item.optString("id");
            LinearLayout tile=card();tile.setPadding(dp(13),dp(12),dp(13),dp(12));
            tile.setBackground(bg(0xff25232b,17));
            LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
            top.addView(txt(item.optString("name","My schedule"),13,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
            top.addView(txt(item.optBoolean("active",true)?"ACTIVE":"PAUSED",8,item.optBoolean("active",true)?0xffd9c8e8:MUTED,true));
            tile.addView(top);
            tile.addView(txt(item.optString("start_label","")+"  –  "+item.optString("end_label",""),11,0xffd6c5e7,true),m(-1,-2,0,6,0,2));
            tile.addView(txt(item.optString("days_label",""),8,MUTED,true));
            tile.setOnClickListener(v->{selectedScheduleId=id;show("schedule_detail");});
            content.addView(tile,m(-1,-2,0,0,0,7));
        }
        content.addView(navCard("Study session presets","Save and reuse focus sessions",()->show("session_presets")),m(-1,-2,0,10,0,0));
    }'''
s = replace_method_final(s, "    private void renderSchedule() {", "    private String clockText(", schedule)

activity.write_text(s)

# Whole-app blocking is removed from this workflow. App categories are now for usage analytics;
# the separate Reels/Shorts surface rules remain independently opt-in.
ep=PKG / "CadenceEnforcement.java"
e=ep.read_text()
a=e.find("    static boolean shouldBlock(Context c, String packageName) {")
b=e.find("\n    }",a)
if a<0 or b<0:raise RuntimeError("Could not locate CadenceEnforcement.shouldBlock")
e=e[:a]+'''    static boolean shouldBlock(Context c, String packageName) {
        if(packageName==null || packageName.equals(c.getPackageName())) return false;
        // Selected apps are categorised for usage reporting only. Never block an entire app here.
        return CadenceStore.blockHomeScreen(c) && isHomeScreenPackage(c,packageName);
    }'''+e[b+6:]
ep.write_text(e)

# Accessibility needs the window tree to distinguish a selected Shorts/Reels tab from the app itself.
xml=Path("app/src/main/res/xml/cadence_accessibility_service.xml")
x=xml.read_text()
x=x.replace('android:accessibilityEventTypes="typeWindowStateChanged|typeWindowsChanged"',
            'android:accessibilityEventTypes="typeWindowStateChanged|typeWindowsChanged|typeViewClicked|typeViewSelected|typeViewScrolled"')
x=x.replace('android:canRetrieveWindowContent="false"','android:canRetrieveWindowContent="true"')
xml.write_text(x)

print("Cadence final UI correction pass applied")


# Follow-up fixes: avoid YouTube-wide false positives, keep the glass glow visible,
# and make schedule recommendations a genuine horizontal swipe carousel.
from pathlib import Path
PKG = Path("app/src/main/java/com/jeedaily/v3")
svc=PKG/"CadenceAccessibilityService.java"
x=svc.read_text()
x=x.replace(
'''        AccessibilityNodeInfo source=event.getSource();
        if(source!=null && hasSelectedLabel(source,label,0,new int[]{0}))return label;
        AccessibilityNodeInfo root=getRootInActiveWindow();
        if(root!=null && hasSelectedLabel(root,label,0,new int[]{0}))return label;
        return null;''',
'''        // Do not infer the active feed from the whole window tree: YouTube can retain a
        // selected Shorts navigation node while a normal video is open. Only act on the
        // explicit accessibility selection event for the Shorts/Reels tab itself.
        if(event.getEventType()!=AccessibilityEvent.TYPE_VIEW_SELECTED)return null;
        AccessibilityNodeInfo source=event.getSource();
        if(source==null)return null;
        boolean selected=hasSelectedLabel(source,label,0,new int[]{0});
        source.recycle();
        return selected?label:null;'''
)
svc.write_text(x)

# Start the glass animation as soon as the fixed shell background is constructed and
# spread low-opacity smoke across the full viewport so it remains visible behind scrolled content.
bg=PKG/"CadenceGlassBackground.java"
x=bg.read_text()
x=x.replace('motion.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidateSelf();});}',
'''motion.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidateSelf();});motion.start();}''')
x=x.replace('smoke(c,w*(.18f+.10f*d),h*.10f,Math.max(w*.88f,h*.54f)',
            'smoke(c,w*(.18f+.10f*d),h*.30f,Math.max(w*1.05f,h*.78f)')
x=x.replace('smoke(c,w*(.78f-.08f*d),h*.25f,Math.max(w*.72f,h*.48f)',
            'smoke(c,w*(.78f-.08f*d),h*.52f,Math.max(w*.95f,h*.72f)')
x=x.replace('smoke(c,w*(.42f+.12f*d),h*.53f,Math.max(w*.66f,h*.40f)',
            'smoke(c,w*(.42f+.12f*d),h*.78f,Math.max(w*.90f,h*.68f)')
bg.write_text(x)

activity=PKG/"CadenceActivity.java"
s=activity.read_text()
# Keep the background layer fixed and make its animated drawable explicitly visible.
s=s.replace('shell=new LinearLayout(this); shell.setOrientation(LinearLayout.VERTICAL); shell.setBackground(new CadenceGlassBackground());',
'''shell=new LinearLayout(this); shell.setOrientation(LinearLayout.VERTICAL);
        CadenceGlassBackground glassBackground=new CadenceGlassBackground();
        shell.setBackground(glassBackground);glassBackground.setVisible(true,true);''',1)

# Replace schedule pager with a horizontal swipe ViewFlipper. Interception occurs only for
# horizontal gestures; vertical gestures still bubble to the containing ScrollView and buttons
# inside each recommendation remain clickable.
a=s.find('        android.widget.ViewFlipper carousel=new android.widget.ViewFlipper(this);',s.find('    private void renderSchedule()'))
b=s.find('        content.addView(carousel,m(-1,-2,0,0,0,8));',a)
if a<0 or b<0: raise RuntimeError("Schedule carousel boundaries not found")
new=r'''        android.widget.ViewFlipper carousel=new android.widget.ViewFlipper(this) {
            float downX,downY;
            @Override public boolean onInterceptTouchEvent(android.view.MotionEvent ev) {
                if(ev.getAction()==android.view.MotionEvent.ACTION_DOWN){downX=ev.getX();downY=ev.getY();return false;}
                if(ev.getAction()==android.view.MotionEvent.ACTION_MOVE){
                    float dx=ev.getX()-downX,dy=ev.getY()-downY;
                    return Math.abs(dx)>dp(32)&&Math.abs(dx)>Math.abs(dy)*1.25f;
                }
                return super.onInterceptTouchEvent(ev);
            }
            @Override public boolean onTouchEvent(android.view.MotionEvent ev) {
                if(ev.getAction()==android.view.MotionEvent.ACTION_UP){
                    float dx=ev.getX()-downX;
                    if(Math.abs(dx)>dp(42)){
                        if(dx<0&&getDisplayedChild()<getChildCount()-1){
                            setInAnimation(new android.view.animation.TranslateAnimation(dp(70),0,0,0));
                            setOutAnimation(new android.view.animation.TranslateAnimation(0,-dp(55),0,0));
                            getInAnimation().setDuration(230);getOutAnimation().setDuration(180);showNext();
                        } else if(dx>0&&getDisplayedChild()>0){
                            setInAnimation(new android.view.animation.TranslateAnimation(-dp(70),0,0,0));
                            setOutAnimation(new android.view.animation.TranslateAnimation(0,dp(55),0,0));
                            getInAnimation().setDuration(230);getOutAnimation().setDuration(180);showPrevious();
                        }
                        updatePager[0].run();return true;
                    }
                }
                return true;
            }
        };
        carousel.setMeasureAllChildren(true);
        final TextView pager=txt("01  /  03     ●  ○  ○",10,0xffe1cdf5,true);
        final String[] dots={"●  ○  ○","○  ●  ○","○  ○  ●"};
        final Runnable[] updatePager={()->pager.setText(String.format(java.util.Locale.ROOT,
            "%02d  /  03     %s     ‹  SWIPE  ›",carousel.getDisplayedChild()+1,dots[carousel.getDisplayedChild()]))};

'''
s=s[:a]+new+s[b:]
# Emoji and icon-like visual labels for a warmer, more polished recommendation card.
s=s.replace('{"Morning Session","08:00 AM","10:00 AM","Mon,Tue,Wed,Thu,Fri","01","A calm start · build momentum early"},',
            '{"☀️  Morning Session","08:00 AM","10:00 AM","Mon,Tue,Wed,Thu,Fri","01","🌱  A calm start · build momentum early"},')
s=s.replace('{"Afternoon Session","12:00 PM","02:00 PM","Mon,Tue,Wed,Thu,Fri","02","A focused middle block · keep the day moving"},',
            '{"🌤️  Afternoon Session","12:00 PM","02:00 PM","Mon,Tue,Wed,Thu,Fri","02","⚡  A focused middle block · keep the day moving"},')
s=s.replace('{"Evening Session","04:00 PM","06:00 PM","Mon,Tue,Wed,Thu,Fri","03","A final deep-work window · finish deliberately"}',
            '{"🌙  Evening Session","04:00 PM","06:00 PM","Mon,Tue,Wed,Thu,Fri","03","✨  A final deep-work window · finish deliberately"}')
s=s.replace('content.addView(txt("Swipe vertically to move between sessions.",10,MUTED,false)',
            'content.addView(txt("👈  Swipe left or right to explore sessions  👉",10,MUTED,false)')
s=s.replace('slide.addView(txt("MONDAY  –  FRIDAY",8,MUTED,true)',
            'slide.addView(txt("📅  MONDAY  –  FRIDAY",8,MUTED,true)')
s=s.replace('Button use=button("Use this recommendation");',
            'Button use=button("✓  Use this recommendation");')
# Replace pager's stale gravity section with explicit initial text.
s=s.replace('pager.setGravity(Gravity.CENTER);\\n        content.addView(pager,m(-1,dp(28),0,0,0,12));',
            'pager.setGravity(Gravity.CENTER);pager.setText("01  /  03     ●  ○  ○     ‹  SWIPE  ›");\\n        content.addView(pager,m(-1,dp(32),0,0,0,12));')
activity.write_text(s)
print("YouTube false-positive, fixed animated glass background, and horizontal schedule carousel patches applied")


# Ensure the swipe ViewFlipper callback is declared before the anonymous subclass that uses it.
from pathlib import Path
_activity=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
_t=_activity.read_text()
_old='''        android.widget.ViewFlipper carousel=new android.widget.ViewFlipper(this) {'''
_new='''        final Runnable[] updatePager={()->{}};
        android.widget.ViewFlipper carousel=new android.widget.ViewFlipper(this) {'''
if _old not in _t: raise RuntimeError("Horizontal carousel declaration missing")
_t=_t.replace(_old,_new,1)
_old='''        final Runnable[] updatePager={()->pager.setText(String.format(java.util.Locale.ROOT,
            "%02d  /  03     %s     ‹  SWIPE  ›",carousel.getDisplayedChild()+1,dots[carousel.getDisplayedChild()]))};'''
_new='''        updatePager[0]=()->pager.setText(String.format(java.util.Locale.ROOT,
            "%02d  /  03     %s     ‹  SWIPE  ›",carousel.getDisplayedChild()+1,dots[carousel.getDisplayedChild()]));'''
if _old not in _t: raise RuntimeError("Pager callback declaration missing")
_t=_t.replace(_old,_new,1)
_activity.write_text(_t)



# === Cadence advanced enforcement + functional recommendations ===
from pathlib import Path
P=Path("app/src/main/java/com/jeedaily/v3")
a=P/"CadenceActivity.java"; s=a.read_text()

# Keep ambient glass on a fixed root layer, not inside the scrolling content.
s=s.replace(
'''        shell.setBackground(glassBackground);glassBackground.setVisible(true,true);''',
'''        shell.setBackgroundColor(Color.TRANSPARENT);''',1)
s=s.replace(
'''        setContentView(shell);
        applyFocusBackground();''',
'''        android.widget.FrameLayout root=new android.widget.FrameLayout(this);
        root.setBackground(glassBackground);root.setWillNotDraw(false);
        root.addView(shell,new android.widget.FrameLayout.LayoutParams(-1,-1));
        setContentView(root);glassBackground.setVisible(true,true);
        applyFocusBackground();''',1)

# The previous carousel had zero children. Add all three actual recommendation pages.
marker='''        content.addView(carousel,m(-1,-2,0,0,0,8));
        pager.setGravity(Gravity.CENTER);'''
cards='''        content.addView(carousel,m(-1,-2,0,0,0,8));
        for(int i=0;i<templates.length;i++){
            final int index=i;
            LinearLayout recommendation=new LinearLayout(this);recommendation.setOrientation(LinearLayout.VERTICAL);
            recommendation.setPadding(dp(18),dp(17),dp(18),dp(16));
            android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xff30253d,0xff1b1924});
            surface.setCornerRadius(dp(21));surface.setStroke(dp(1),0xff72558d);
            recommendation.setBackground(surface);recommendation.setElevation(dp(9));
            LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
            top.addView(txt(templates[i][0],15,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
            top.addView(txt("SESSION  "+templates[i][4],8,0xffc7a6ef,true));recommendation.addView(top);
            TextView time=txt(templates[i][1]+"  —  "+templates[i][2],24,0xffe4d3fa,true);
            time.setShadowLayer(dp(7),0,0,0x997b4be8);recommendation.addView(time,m(-1,-2,0,dp(14),0,dp(5)));
            recommendation.addView(txt(templates[i][5],10,0xffc7b7d1,false),m(-1,-2,0,0,0,dp(12)));
            recommendation.addView(txt("MON  ·  FRI     /     2 HOURS",8,0xff9c8da9,true),m(-1,-2,0,0,0,dp(12)));
            Button use=button("Use this recommendation  ↗");
            use.setOnClickListener(v->openScheduleTemplate(templates[index][0],templates[index][1],templates[index][2],templates[index][3]));
            recommendation.addView(use,new LinearLayout.LayoutParams(-1,dp(46)));
            carousel.addView(recommendation,new android.widget.FrameLayout.LayoutParams(-1,-2));
        }
        pager.setGravity(Gravity.CENTER);'''
if marker in s and "carousel.addView(recommendation" not in s:s=s.replace(marker,cards,1)

# Put individual allowance controls inside each distracting-app row area; remove the global target box.
s=s.replace('''            content.addView(navCard("Daily usage allowance","Adjust the daily tracking target",()->show("limit")),m(-1,-2,0,8,0,10));''',
'''            content.addView(section("INDIVIDUAL DAILY ALLOWANCES"),m(-1,-2,0,12,0,7));
            java.util.ArrayList<String> allowanceApps=new java.util.ArrayList<>(CadenceEnforcement.selectedPackages(this));
            java.util.Collections.sort(allowanceApps,(x,y)->appLabel(x).compareToIgnoreCase(appLabel(y)));
            for(String pkg:allowanceApps){
                final String target=pkg;long used=today.containsKey(pkg)?today.get(pkg):0L;
                LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dp(10),dp(7),dp(10),dp(7));row.setBackground(bg(0xff211e29,13));
                ImageView icon=new ImageView(this);try{icon.setImageDrawable(getPackageManager().getApplicationIcon(pkg));}catch(Exception ignored){}
                row.addView(icon,m(dp(32),dp(32),0,0,9,0));
                LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
                labels.addView(txt(appLabel(pkg),12,WHITE,true));
                int lim=CadenceEnforcement.dailyLimitMinutes(this,pkg);
                labels.addView(txt(compactUsage(used)+" used  /  "+CadenceEnforcement.formatLimit(lim)+" limit",9,used>=lim*60000L?0xffff526f:MUTED,false));
                row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
                row.addView(txt("EDIT  ›",9,0xffc7a6ef,true));row.setOnClickListener(v->showAppAllowanceDialog(target));
                content.addView(row,m(-1,dp(56),0,0,0,5));
            }''',1)

# Add managed-only controls to Blocks page.
anchor='''        addShortControlTile("Other Shorts","Separate controls for other short-video feeds",null,"other_shorts");

        content.addView(navCard("Permissions","Usage Access and Accessibility status",()->show("permissions")),m(-1,-2,0,12,0,0));'''
adv='''        addShortControlTile("Other Shorts","Separate controls for other short-video feeds",null,"other_shorts");

        content.addView(section("ADVANCED PROTECTION"),m(-1,-2,0,14,0,7));
        boolean managed=CadenceDevicePolicy.isDeviceOwner(this);
        if(!managed)content.addView(note("Advanced system restrictions require Cadence to be provisioned as Android device owner. A normal APK install cannot grant these powers. Standard blocking remains available; do not reset your everyday phone just to enable managed mode."),m(-1,-2,0,0,0,8));
        else content.addView(note("These restrictions apply only during a timed Focus session and are released when the session ends."),m(-1,-2,0,0,0,8));
        addAdvancedProtectionTile("Block floating windows","Suppress supported overlay windows during Focus.","advanced_block_windows",managed);
        addAdvancedProtectionTile("Block distracting apps in split screen","Use managed single-app Focus mode.","advanced_block_split",managed);
        addAdvancedProtectionTile("Protect Cadence from uninstallation","Temporarily block removal while Focus is active.","advanced_protect_uninstall",managed);

        content.addView(navCard("Permissions","Usage Access and Accessibility status",()->show("permissions")),m(-1,-2,0,12,0,0));'''
if anchor in s and "ADVANCED PROTECTION" not in s:s=s.replace(anchor,adv,1)

helpers='''    private void addAdvancedProtectionTile(String title,String detail,String key,boolean managed){
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(11),dp(9),dp(10),dp(9));row.setBackground(bg(0xff211e29,14));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt(title,12,WHITE,true));labels.addView(txt(detail,9,MUTED,false),m(-1,-2,0,3,0,0));
        row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch toggle=new android.widget.Switch(this);android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        toggle.setChecked(p.getBoolean(key,false));toggle.setEnabled(managed);
        toggle.setOnCheckedChangeListener((b,on)->p.edit().putBoolean(key,on).apply());row.addView(toggle);
        row.setOnClickListener(v->{if(!managed)new android.app.AlertDialog.Builder(this).setTitle("Managed-device setup required").setMessage("Android only allows these restrictions for an enrolled device owner. Standard installation cannot enable them.").setPositiveButton("OK",null).show();else toggle.setChecked(!toggle.isChecked());});
        content.addView(row,m(-1,-2,0,0,0,6));
    }
    private void showAppAllowanceDialog(String pkg){
        android.widget.NumberPicker picker=new android.widget.NumberPicker(this);picker.setMinValue(5);picker.setMaxValue(720);picker.setValue(CadenceEnforcement.dailyLimitMinutes(this,pkg));
        picker.setFormatter(v->v<60?v+" min":(v/60)+"h"+(v%60==0?"":" "+(v%60)+"m"));
        new android.app.AlertDialog.Builder(this).setTitle(appLabel(pkg)+" daily allowance").setView(picker)
          .setPositiveButton("Save",(d,w)->{CadenceEnforcement.setDailyLimitMinutes(this,pkg,picker.getValue());show("blocks");})
          .setNegativeButton("Cancel",null).show();
    }
'''
if 'private void showAppAllowanceDialog' not in s:
    s=s.replace('    private void addShortControlTile(',helpers+'    private void addShortControlTile(',1)

# Active Focus acquires managed restrictions; leaving or pausing releases them.
s=s.replace('''        page=target;
        shell=new LinearLayout(this);''','''        page=target;
        if(!"active_focus".equals(target))CadenceDevicePolicy.leaveFocusRestrictions(this);
        shell=new LinearLayout(this);''',1)
s=s.replace('''    private void renderActiveFocus() {
        content.setPadding''','''    private void renderActiveFocus() {
        CadenceDevicePolicy.enterFocusRestrictions(this);
        content.setPadding''',1)
s=s.replace('''show("active_focus");});''','''CadenceDevicePolicy.leaveFocusRestrictions(this);show("active_focus");});''',1)
# Purple halo on the progress ring and purple text.
s=s.replace('''paint.setColor(Color.rgb(167,139,250));canvas.drawArc(arc,-90,360f*progress,false,paint);''',
'''paint.setColor(Color.rgb(167,139,250));paint.setShadowLayer(16f*d,0,0,0x997b4be8);canvas.drawArc(arc,-90,360f*progress,false,paint);paint.clearShadowLayer();''',1)
s=s.replace('''else if(color==0xffff526f||color==0xffff7189||color==0xffff667f)t.setShadowLayer(dp(5),0,0,0x99ff526f);return t;''',
'''else if(color==0xffff526f||color==0xffff7189||color==0xffff667f)t.setShadowLayer(dp(6),0,0,0xaaff526f);else if(color==0xffa78bfa||color==0xffc99bff||color==0xffe2d1f0||color==0xffc7a6ef)t.setShadowLayer(dp(6),0,0,0x997b4be8);return t;''',1)
a.write_text(s)

# Category selection is the source of truth for distracting apps.
e=P/"CadenceEnforcement.java"; t=e.read_text()
start=t.index("    static Set<String> selectedPackages(Context c) {")
end=t.index("    static void saveSelectedPackages",start)
t=t[:start]+'''    static Set<String> selectedPackages(Context c) {
        Set<String> selected=new HashSet<>(prefs(c).getStringSet("blocked_packages",new HashSet<String>()));
        android.content.SharedPreferences cats=c.getSharedPreferences("cadence_app_categories",Context.MODE_PRIVATE);
        for(Map.Entry<String,?> item:cats.getAll().entrySet())if(item.getKey().startsWith("category_")){
            String pkg=item.getKey().substring(9);
            if("Distracting".equals(item.getValue()))selected.add(pkg);else selected.remove(pkg);
        }
        if(!"Distracting".equals(cats.getString("category_com.google.android.youtube","Neutral")))selected.remove("com.google.android.youtube");
        return selected;
    }
'''+t[end:]
# Insert per-app usage and limits before shouldBlock.
idx=t.index("    static boolean shouldBlock(Context c, String packageName)")
t=t[:idx]+'''    static int dailyLimitMinutes(Context c,String pkg){return Math.max(5,Math.min(720,prefs(c).getInt("daily_limit_"+pkg,60)));}
    static void setDailyLimitMinutes(Context c,String pkg,int mins){prefs(c).edit().putInt("daily_limit_"+pkg,Math.max(5,Math.min(720,mins))).apply();}
    static String formatLimit(int m){return m<60?m+"m":(m/60)+"h"+(m%60==0?"":" "+(m%60)+"m");}
    static boolean allowanceExceeded(Context c,String pkg){
        if(!hasUsageAccess(c)||!selectedPackages(c).contains(pkg))return false;
        try{Calendar day=Calendar.getInstance();day.set(Calendar.HOUR_OF_DAY,0);day.set(Calendar.MINUTE,0);day.set(Calendar.SECOND,0);day.set(Calendar.MILLISECOND,0);
            UsageStats u=((UsageStatsManager)c.getSystemService(Context.USAGE_STATS_SERVICE)).queryAndAggregateUsageStats(day.getTimeInMillis(),System.currentTimeMillis()).get(pkg);
            return u!=null&&u.getTotalTimeInForeground()>=dailyLimitMinutes(c,pkg)*60000L;
        }catch(Exception ex){return false;}
    }
'''+t[idx:]
t=t.replace('''        // Selected apps are categorised for usage reporting only. Never block an entire app here.
        return CadenceStore.blockHomeScreen(c) && isHomeScreenPackage(c,packageName);''',
'''        if(CadenceStore.blockHomeScreen(c)&&isHomeScreenPackage(c,packageName))return true;
        if(!allowanceExceeded(c,packageName)){CadenceDevicePolicy.unsuspendIfManaged(c,packageName);return false;}
        if(CadenceDevicePolicy.isDeviceOwner(c))return !CadenceDevicePolicy.suspendIfManaged(c,packageName);
        return true;''',1)
e.write_text(t)

# Device-owner backend: package suspension, kiosk lock task, window restriction and temporary uninstall block.
(P/"CadenceDevicePolicy.java").write_text("""package com.jeedaily.v3;
import android.app.Activity;
import android.app.admin.DevicePolicyManager;
import android.content.ComponentName;
import android.content.Context;
import android.os.UserManager;
final class CadenceDevicePolicy {
 private CadenceDevicePolicy(){}
 static ComponentName admin(Context c){return new ComponentName(c,CadenceDeviceAdminReceiver.class);}
 static DevicePolicyManager dpm(Context c){return (DevicePolicyManager)c.getSystemService(Context.DEVICE_POLICY_SERVICE);}
 static boolean isDeviceOwner(Context c){try{return dpm(c).isDeviceOwnerApp(c.getPackageName());}catch(Exception e){return false;}}
 static boolean on(Context c,String k){return c.getSharedPreferences("cadence_v4",0).getBoolean(k,false);}
 static boolean locked(Activity a){try{return ((android.app.ActivityManager)a.getSystemService(Context.ACTIVITY_SERVICE)).getLockTaskModeState()!=android.app.ActivityManager.LOCK_TASK_MODE_NONE;}catch(Exception e){return false;}}
 static void enterFocusRestrictions(Activity a){
  Context c=a.getApplicationContext();if(!isDeviceOwner(c)||!CadenceStore.focusActive(c)||"stopwatch".equals(CadenceStore.sessionMode(c)))return;
  DevicePolicyManager d=dpm(c);ComponentName n=admin(c);
  try{
   if(on(c,"advanced_block_windows")||on(c,"advanced_block_split")){
    d.setLockTaskPackages(n,new String[]{c.getPackageName()});
    if(android.os.Build.VERSION.SDK_INT>=28)d.setLockTaskFeatures(n,DevicePolicyManager.LOCK_TASK_FEATURE_NONE);
    if(d.isLockTaskPermitted(c.getPackageName())&&!locked(a))a.startLockTask();
   }
   if(on(c,"advanced_protect_uninstall"))d.setUninstallBlocked(n,c.getPackageName(),true);
  }catch(Exception ignored){}
 }
 static void leaveFocusRestrictions(Activity a){try{if(locked(a))a.stopLockTask();}catch(Exception ignored){}release(a);}
 static void release(Context c){if(!isDeviceOwner(c))return;try{DevicePolicyManager d=dpm(c);ComponentName n=admin(c);
  if(android.os.Build.VERSION.SDK_INT>=29)d.clearUserRestriction(n,UserManager.DISALLOW_CREATE_WINDOWS);
  d.setUninstallBlocked(n,c.getPackageName(),false);
 }catch(Exception ignored){}}
 static boolean suspendIfManaged(Context c,String pkg){if(android.os.Build.VERSION.SDK_INT<24||!isDeviceOwner(c))return false;try{return dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},true).length==0;}catch(Exception e){return false;}}
 static void unsuspendIfManaged(Context c,String pkg){if(android.os.Build.VERSION.SDK_INT<24||!isDeviceOwner(c))return;try{dpm(c).setPackagesSuspended(admin(c),new String[]{pkg},false);}catch(Exception ignored){}}
 static void recoverIfNoFocus(Context c){if(!CadenceStore.focusActive(c))release(c);}
}
""")
(P/"CadenceDeviceAdminReceiver.java").write_text("""package com.jeedaily.v3;
import android.app.admin.DeviceAdminReceiver;
import android.app.admin.DevicePolicyManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.os.UserManager;
public final class CadenceDeviceAdminReceiver extends DeviceAdminReceiver {
 @Override public void onLockTaskModeEntering(Context c,Intent i,String pkg){
  super.onLockTaskModeEntering(c,i,pkg);
  if(android.os.Build.VERSION.SDK_INT>=29&&CadenceDevicePolicy.isDeviceOwner(c)&&c.getSharedPreferences("cadence_v4",0).getBoolean("advanced_block_windows",false))
   try{DevicePolicyManager d=CadenceDevicePolicy.dpm(c);d.addUserRestriction(new ComponentName(c,CadenceDeviceAdminReceiver.class),UserManager.DISALLOW_CREATE_WINDOWS);}catch(Exception ignored){}
 }
 @Override public void onLockTaskModeExiting(Context c,Intent i){super.onLockTaskModeExiting(c,i);CadenceDevicePolicy.release(c);}
}
""")
# Store lifecycle cleanup.
st=P/"CadenceStore.java"; q=st.read_text()
q=q.replace('''static boolean focusActive(Context c) { return sessionRunning(c) && !"break".equals(sessionPhase(c)); }''','''static boolean focusActive(Context c) { return sessionRunning(c) && !sessionPaused(c) && !"break".equals(sessionPhase(c)); }''')
q=q.replace('''putString("session_phase","focus").apply(); }''','''putString("session_phase","focus").apply(); CadenceDevicePolicy.release(c); }''',1) if 'static void stopFocus' in q else q
st.write_text(q)
# Category changes release a previously suspended app.
s=s.replace('''            .edit().putString("category_"+pkg,category).apply();
    }''','''            .edit().putString("category_"+pkg,category).apply();
        if(!"Distracting".equals(category))CadenceDevicePolicy.unsuspendIfManaged(this,pkg);
    }''',1)
a.write_text(s)
# Register the admin receiver and metadata.
m=Path("app/src/main/AndroidManifest.xml"); ms=m.read_text()
if ".CadenceDeviceAdminReceiver" not in ms:
 ms=ms.replace('''        <receiver android:name=".MidnightResetReceiver"''','''        <receiver android:name=".CadenceDeviceAdminReceiver" android:permission="android.permission.BIND_DEVICE_ADMIN" android:exported="true">
            <meta-data android:name="android.app.device_admin" android:resource="@xml/cadence_device_admin" />
            <intent-filter><action android:name="android.app.action.DEVICE_ADMIN_ENABLED" /></intent-filter>
        </receiver>
        <receiver android:name=".MidnightResetReceiver"''',1)
m.write_text(ms)
Path("app/src/main/res/xml/cadence_device_admin.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<device-admin xmlns:android="http://schemas.android.com/apk/res/android"><uses-policies /></device-admin>
''')
# Reboot clears temporary system restrictions; opening Active Focus can reapply them.
b=P/"BootReceiver.java"; bs=b.read_text().replace("DailyData.ensureToday(context);","CadenceDevicePolicy.release(context);\\n            DailyData.ensureToday(context);",1);b.write_text(bs)
print("Cadence advanced enforcement patch applied")
