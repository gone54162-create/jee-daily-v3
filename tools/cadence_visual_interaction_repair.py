from pathlib import Path
import re

PKG = Path("app/src/main/java/com/jeedaily/v3")
activity = PKG / "CadenceActivity.java"
s = activity.read_text()

# Keep the animated purple glass layer fixed behind the scrolling viewport.
if 'scroll.setBackground(new CadenceGlassBackground())' not in s:
    lines = s.splitlines()
    found = False
    for i, line in enumerate(lines):
        if "ScrollView scroll=new ScrollView(this);" in line:
            line = line.replace('scroll.setBackgroundColor(Color.TRANSPARENT);', '')
            line = line.replace('scroll.setFillViewport(true);', 'scroll.setFillViewport(true); scroll.setClipToPadding(false); scroll.setBackground(new CadenceGlassBackground()); scroll.setOverScrollMode(View.OVER_SCROLL_NEVER);')
            lines[i] = line
            found = True
            break
    if not found:
        raise RuntimeError("ScrollView declaration not found")
    s = "\n".join(lines) + "\n"
s = s.replace('content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL);',
              'content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL); content.setBackgroundColor(Color.TRANSPARENT);', 1)

# Neon, slightly muted category palette.
s = s.replace('int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};',
              'int[] colors={0xff55b7ff,0xffff526f,0xfff1f3ff};')
s = s.replace('0xff75aaff', '0xff55b7ff').replace('0xffef7777', '0xffff526f').replace('0xffe8e5ec', '0xfff1f3ff')
s = s.replace('0xff76aaff', '0xff55b7ff')

# Category cards: neon stroke, elevation and a short spring-like selection transition.
s = s.replace('option.setBackground(bg(selected?0xff44384f:0xff211e29,17));',
'''android.graphics.drawable.GradientDrawable categorySurface=bg(selected?0xff29283b:0xff171923,17);
            categorySurface.setStroke(dp(selected?2:1),selected?colors[i]:0xff34394a);
            option.setBackground(categorySurface);option.setElevation(dp(selected?9:2));''')
s = s.replace('option.setOnClickListener(v->{setAppCategory(pkg,category);CadenceUiSounds.play(this,"save");show("app_categories");});',
'''option.setOnClickListener(v->{
                CadenceUiSounds.play(this,"select");
                option.animate().cancel();option.setScaleX(.965f);option.setScaleY(.965f);option.setAlpha(.82f);
                option.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(260).setInterpolator(new android.view.animation.OvershootInterpolator(1.35f)).withEndAction(()->{
                    setAppCategory(pkg,category);CadenceUiSounds.play(this,"save");show("app_categories");
                }).start();
            });''')

# Add one-way session controls to the active Focus page. Once enabled they remain locked on.
anchor = '        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");'
if anchor not in s:
    raise RuntimeError("Active Focus control insertion point not found")
if 'LOCKED ON UNTIL SESSION ENDS' not in s:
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

# Replace the ordinary end-session AlertDialog with a custom animated glass confirmation sheet.
old_end = '''        Button end=button("End session");content.addView(end,m(-1,dp(50),0,dp(5),0,0));
        end.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("End focus session?").setMessage("Your recorded focus time will be saved.").setNegativeButton("Keep focusing",null).setPositiveButton("End session",(d,w)->{if(focusTicker!=null)focusTicker.cancel();CadenceStore.stopFocus(this);show("focus");}).show());'''
new_end = '''        if(!CadenceStore.strictMode(this)){
            Button end=button("End session");content.addView(end,m(-1,dp(50),0,dp(5),0,0));
            end.setOnClickListener(v->showEndFocusDialog());
        } else {
            Button emergency=button("Emergency override");emergency.setBackground(bg(0xff38202d,15));emergency.setTextColor(0xffff8da4);
            content.addView(emergency,m(-1,dp(48),0,dp(5),0,0));
            emergency.setOnClickListener(v->showEndFocusDialog());
        }'''
if old_end in s:
    s = s.replace(old_end, new_end, 1)
elif 'showEndFocusDialog()' not in s:
    raise RuntimeError("End Focus dialog insertion point not found")

if 'private void showEndFocusDialog()' not in s:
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
    pos = s.find('    private void startActiveTicker(')
    if pos < 0: raise RuntimeError("Ticker method insertion point not found")
    s = s[:pos] + method + s[pos:]

activity.write_text(s)

# Make the background glow cover the full scroll viewport with a stronger persistent violet haze.
bg = PKG / "CadenceGlassBackground.java"
b = bg.read_text()
b = b.replace('new int[]{0x3c9b6acb,0x22835bb2,0x0b68478f,0x00000000}',
              'new int[]{0x789b6acb,0x52835bb2,0x2b68478f,0x00000000}')
b = b.replace('new int[]{0x1c7952a7,0x096c4895,0x00000000}',
              'new int[]{0x407952a7,0x286c4895,0x00000000}')
b = b.replace('float x=w*phase,y=h*.14f,r=Math.max(w*.72f,h*.48f);',
              'float x=w*(.12f+.76f*phase),y=h*.16f,r=Math.max(w*.92f,h*.68f);')
b = b.replace('float x2=w*(.92f-phase*.45f),y2=h*.48f;',
              'float x2=w*(.88f-phase*.52f),y2=h*.58f;')
b = b.replace('motion.setDuration(14500L);','motion.setDuration(19000L);')
bg.write_text(b)
print("Cadence visual and Focus interaction repair applied")
, s)
    if not m:
        raise RuntimeError("ScrollView declaration not found")
    line = m.group(0)
    line = line.replace('scroll.setBackgroundColor(Color.TRANSPARENT);', '')
    line = line.replace('scroll.setFillViewport(true);', 'scroll.setFillViewport(true); scroll.setClipToPadding(false); scroll.setBackground(new CadenceGlassBackground()); scroll.setOverScrollMode(View.OVER_SCROLL_NEVER);')
    s = s[:m.start()] + line + s[m.end():]
s = s.replace('content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL);',
              'content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL); content.setBackgroundColor(Color.TRANSPARENT);', 1)

# Neon, slightly muted category palette.
s = s.replace('int[] colors={0xff75aaff,0xffef7777,0xffe8e5ec};',
              'int[] colors={0xff55b7ff,0xffff526f,0xfff1f3ff};')
s = s.replace('0xff75aaff', '0xff55b7ff').replace('0xffef7777', '0xffff526f').replace('0xffe8e5ec', '0xfff1f3ff')
s = s.replace('0xff76aaff', '0xff55b7ff')

# Category cards: neon stroke, elevation and a short spring-like selection transition.
s = s.replace('option.setBackground(bg(selected?0xff44384f:0xff211e29,17));',
'''android.graphics.drawable.GradientDrawable categorySurface=bg(selected?0xff29283b:0xff171923,17);
            categorySurface.setStroke(dp(selected?2:1),selected?colors[i]:0xff34394a);
            option.setBackground(categorySurface);option.setElevation(dp(selected?9:2));''')
s = s.replace('option.setOnClickListener(v->{setAppCategory(pkg,category);CadenceUiSounds.play(this,"save");show("app_categories");});',
'''option.setOnClickListener(v->{
                CadenceUiSounds.play(this,"select");
                option.animate().cancel();option.setScaleX(.965f);option.setScaleY(.965f);option.setAlpha(.82f);
                option.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(260).setInterpolator(new android.view.animation.OvershootInterpolator(1.35f)).withEndAction(()->{
                    setAppCategory(pkg,category);CadenceUiSounds.play(this,"save");show("app_categories");
                }).start();
            });''')

# Add one-way session controls to the active Focus page. Once enabled they remain locked on.
anchor = '        Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");'
if anchor not in s:
    raise RuntimeError("Active Focus control insertion point not found")
if 'LOCKED ON UNTIL SESSION ENDS' not in s:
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

# Replace the ordinary end-session AlertDialog with a custom animated glass confirmation sheet.
old_end = '''        Button end=button("End session");content.addView(end,m(-1,dp(50),0,dp(5),0,0));
        end.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("End focus session?").setMessage("Your recorded focus time will be saved.").setNegativeButton("Keep focusing",null).setPositiveButton("End session",(d,w)->{if(focusTicker!=null)focusTicker.cancel();CadenceStore.stopFocus(this);show("focus");}).show());'''
new_end = '''        if(!CadenceStore.strictMode(this)){
            Button end=button("End session");content.addView(end,m(-1,dp(50),0,dp(5),0,0));
            end.setOnClickListener(v->showEndFocusDialog());
        } else {
            Button emergency=button("Emergency override");emergency.setBackground(bg(0xff38202d,15));emergency.setTextColor(0xffff8da4);
            content.addView(emergency,m(-1,dp(48),0,dp(5),0,0));
            emergency.setOnClickListener(v->showEndFocusDialog());
        }'''
if old_end in s:
    s = s.replace(old_end, new_end, 1)
elif 'showEndFocusDialog()' not in s:
    raise RuntimeError("End Focus dialog insertion point not found")

if 'private void showEndFocusDialog()' not in s:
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
    pos = s.find('    private void startActiveTicker(')
    if pos < 0: raise RuntimeError("Ticker method insertion point not found")
    s = s[:pos] + method + s[pos:]

activity.write_text(s)

# Make the background glow cover the full scroll viewport with a stronger persistent violet haze.
bg = PKG / "CadenceGlassBackground.java"
b = bg.read_text()
b = b.replace('new int[]{0x3c9b6acb,0x22835bb2,0x0b68478f,0x00000000}',
              'new int[]{0x789b6acb,0x52835bb2,0x2b68478f,0x00000000}')
b = b.replace('new int[]{0x1c7952a7,0x096c4895,0x00000000}',
              'new int[]{0x407952a7,0x286c4895,0x00000000}')
b = b.replace('float x=w*phase,y=h*.14f,r=Math.max(w*.72f,h*.48f);',
              'float x=w*(.12f+.76f*phase),y=h*.16f,r=Math.max(w*.92f,h*.68f);')
b = b.replace('float x2=w*(.92f-phase*.45f),y2=h*.48f;',
              'float x2=w*(.88f-phase*.52f),y2=h*.58f;')
b = b.replace('motion.setDuration(14500L);','motion.setDuration(19000L);')
bg.write_text(b)
print("Cadence visual and Focus interaction repair applied")
