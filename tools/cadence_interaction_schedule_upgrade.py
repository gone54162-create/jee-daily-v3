from pathlib import Path
import math, struct, wave

ROOT=Path(".")
PKG=ROOT/"app/src/main/java/com/jeedaily/v3"
RAW=ROOT/"app/src/main/res/raw"
RAW.mkdir(parents=True,exist_ok=True)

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

def append_to_method(src, signature, addition):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0: return src[:i]+addition+"\n    "+src[i:]
    raise RuntimeError("Unclosed method "+signature)

# Soft, short UI tones: deliberately quiet and differentiated by interaction.
def tone(filename, f0, f1, seconds, amplitude, second=None):
    rate=22050
    frames=int(rate*seconds)
    data=bytearray()
    for i in range(frames):
        t=i/rate
        x=t/seconds
        env=(math.sin(math.pi*min(1.0,x))**1.5)*math.exp(-2.2*x)
        freq=f0+(f1-f0)*min(1.0,x)
        sample=math.sin(2*math.pi*freq*t)
        if second:
            sample=0.76*sample+0.24*math.sin(2*math.pi*second*t)
        data.extend(struct.pack("<h",int(max(-1,min(1,sample*env*amplitude))*32767)))
    with wave.open(str(RAW/filename),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(rate);out.writeframes(data)

tone("cadence_ui_tap.wav",720,790,0.105,0.105,1180)
tone("cadence_ui_page.wav",510,650,0.18,0.12,780)
tone("cadence_ui_back.wav",620,500,0.15,0.10,920)
tone("cadence_ui_save.wav",650,980,0.24,0.12,1300)
tone("cadence_ui_select.wav",760,900,0.15,0.10,1180)
tone("cadence_ui_start.wav",520,900,0.28,0.13,1320)
tone("cadence_ui_complete.wav",700,1080,0.34,0.12,1450)

(PKG/"CadenceUiSounds.java").write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.media.AudioAttributes;
import android.media.SoundPool;
import java.util.HashSet;
import java.util.Set;

final class CadenceUiSounds {
    private static SoundPool pool;
    private static final Set<Integer> loaded=new HashSet<>();
    private static int tapId,pageId,backId,saveId,selectId,startId,completeId;
    private CadenceUiSounds() {}
    private static synchronized void init(Context context) {
        if(pool!=null)return;
        AudioAttributes attributes=new AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        pool=new SoundPool.Builder().setMaxStreams(4).setAudioAttributes(attributes).build();
        pool.setOnLoadCompleteListener((soundPool,sampleId,status)->{if(status==0)loaded.add(sampleId);});
        Context app=context.getApplicationContext();
        tapId=pool.load(app,R.raw.cadence_ui_tap,1);
        pageId=pool.load(app,R.raw.cadence_ui_page,1);
        backId=pool.load(app,R.raw.cadence_ui_back,1);
        saveId=pool.load(app,R.raw.cadence_ui_save,1);
        selectId=pool.load(app,R.raw.cadence_ui_select,1);
        startId=pool.load(app,R.raw.cadence_ui_start,1);
        completeId=pool.load(app,R.raw.cadence_ui_complete,1);
    }
    static void play(Context context,String event) {
        init(context);
        int id="page".equals(event)?pageId:"back".equals(event)?backId:
            "save".equals(event)?saveId:"select".equals(event)?selectId:
            "start".equals(event)?startId:"complete".equals(event)?completeId:tapId;
        if(pool!=null && loaded.contains(id) && id!=0)pool.play(id,0.19f,0.19f,1,0,1.0f);
    }
}
''',encoding="utf-8")

activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

# Rebuild Schedule as a single visual system: floating recommendation tiles,
# a distinct create window, and saved routines on the same surface language.
schedule=r'''    private void renderSchedule() {
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        content.addView(txt("CADENCE  /  YOUR ROUTINE",10,GREEN,true),m(-1,-2,0,0,0,8));
        content.addView(txt("Schedules",29,WHITE,true));
        content.addView(txt("A routine that fits your day. Adjust any template or build your own.",12,MUTED,false),m(-1,-2,0,5,0,18));

        content.addView(section("QUICK START  ·  RECOMMENDED"),m(-1,-2,0,0,0,5));
        content.addView(txt("Choose a starting point. You can customise every detail.",11,MUTED,false),m(-1,-2,0,0,0,11));
        String[][] templates={
            {"Morning","08:00 AM","10:00 AM","Mon,Tue,Wed,Thu,Fri","01"},
            {"Afternoon","12:00 PM","02:00 PM","Mon,Tue,Wed,Thu,Fri","02"},
            {"Evening","04:00 PM","06:00 PM","Mon,Tue,Wed,Thu,Fri","03"},
            {"Night","07:00 PM","09:00 PM","Mon,Tue,Wed,Thu,Fri","04"}
        };
        for(int row=0;row<2;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                String[] t=templates[row*2+col];
                LinearLayout tile=card();tile.setPadding(dp(14),dp(15),dp(14),dp(14));
                android.graphics.drawable.GradientDrawable surface=bg(0xff292630,20);
                surface.setStroke(dp(1),0xff403947);tile.setBackground(surface);
                tile.setElevation(dp(5));tile.setTranslationZ(dp(2));
                LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
                TextView index=txt(t[4],9,0xffc9b5df,true);
                index.setGravity(Gravity.CENTER);index.setBackground(bg(0xff3b3345,18));
                top.addView(index,m(dp(27),dp(25),0,0,8,0));
                top.addView(txt(t[0].toUpperCase(java.util.Locale.ROOT),10,0xffd8c9e5,true));
                tile.addView(top);
                tile.addView(txt(t[1]+"  –  "+t[2],17,WHITE,true),m(-1,-2,0,12,0,5));
                tile.addView(txt("MON  –  FRI",9,MUTED,true),m(-1,-2,0,0,0,12));
                TextView customise=txt("CUSTOMISE  ↗",9,0xffd2bce8,true);
                tile.addView(customise);
                final String name=t[0],start=t[1],end=t[2],days=t[3];
                tile.setOnClickListener(v->openScheduleTemplate(name,start,end,days));
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(10),1));
            }
            content.addView(line,m(-1,-2,0,0,0,10));
        }

        LinearLayout create=new LinearLayout(this);create.setOrientation(LinearLayout.HORIZONTAL);
        create.setGravity(Gravity.CENTER_VERTICAL);create.setPadding(dp(17),dp(17),dp(16),dp(17));
        android.graphics.drawable.GradientDrawable createSurface=bg(0xff30283a,22);
        createSurface.setStroke(dp(1),0xff756184);create.setBackground(createSurface);
        create.setElevation(dp(9));create.setTranslationZ(dp(4));
        LinearLayout createText=new LinearLayout(this);createText.setOrientation(LinearLayout.VERTICAL);
        createText.addView(txt("MAKE IT YOURS",9,0xffd6c3e9,true));
        createText.addView(txt("Create your own schedule",17,WHITE,true),m(-1,-2,0,6,0,4));
        createText.addView(txt("Set your days, time window and study blocks.",10,0xffc0b5ca,false));
        create.addView(createText,new LinearLayout.LayoutParams(0,-2,1));
        TextView arrow=txt("＋",26,0xffe0d0f0,true);arrow.setGravity(Gravity.CENTER);
        arrow.setBackground(bg(0xff494052,18));create.addView(arrow,m(dp(42),dp(42),10,0,0,0));
        create.setOnClickListener(v->{resetScheduleDraft();show("create_schedule");});
        content.addView(create,m(-1,-2,0,12,0,20));

        org.json.JSONArray routines=savedSchedules();
        content.addView(section("YOUR SCHEDULES  ·  "+routines.length()),m(-1,-2,0,0,0,10));
        if(routines.length()==0){
            LinearLayout empty=card();empty.setPadding(dp(15),dp(16),dp(15),dp(16));
            empty.setBackground(bg(0xff211f27,18));
            empty.addView(txt("Nothing saved yet",14,WHITE,true));
            empty.addView(txt("Your custom routines will appear here.",11,MUTED,false),m(-1,-2,0,5,0,0));
            content.addView(empty,m(-1,-2,0,0,0,9));
        }
        for(int i=0;i<routines.length();i++){
            org.json.JSONObject item=routines.optJSONObject(i);if(item==null)continue;
            final String id=item.optString("id");
            LinearLayout tile=card();tile.setPadding(dp(15),dp(14),dp(15),dp(14));
            android.graphics.drawable.GradientDrawable surface=bg(0xff25232b,18);
            surface.setStroke(dp(1),0xff3d3744);tile.setBackground(surface);
            tile.setElevation(dp(4));tile.setTranslationZ(dp(1));
            LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
            top.addView(txt(item.optString("name","My schedule"),15,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
            TextView state=txt(item.optBoolean("active",true)?"ACTIVE":"PAUSED",8,item.optBoolean("active",true)?0xffd9c8e8:MUTED,true);
            state.setPadding(dp(8),dp(5),dp(8),dp(5));state.setBackground(bg(0xff393241,14));top.addView(state);
            tile.addView(top);
            tile.addView(txt(item.optString("start_label","")+"  –  "+item.optString("end_label",""),13,0xffd6c5e7,true),m(-1,-2,0,8,0,4));
            tile.addView(txt(item.optString("days_label","")+"  ·  "+item.optString("setup_mode","automatic").toUpperCase(java.util.Locale.ROOT),9,MUTED,true));
            tile.setOnClickListener(v->{selectedScheduleId=id;show("schedule_detail");});
            content.addView(tile,m(-1,-2,0,0,0,9));
        }
        content.addView(section("MORE"),m(-1,-2,0,14,0,8));
        content.addView(navCard("Study session presets","Save and reuse focus sessions",()->show("session_presets")),m(-1,-2,0,0,0,8));
    }'''
s=replace_method(s,"    private void renderSchedule() {",schedule)

# Blocks are opt-in. YouTube is suggested, never silently selected or blocked.
blocks=r'''    private void renderBlocks() {
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        header("Blocks","Choose which apps Cadence should keep out of your way.");
        java.util.Set<String> selected=CadenceEnforcement.selectedPackages(this);

        LinearLayout overview=card();overview.setPadding(dp(16),dp(15),dp(16),dp(15));
        overview.setBackground(bg(0xff292630,20));
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
        top.addView(txt("YOUR BLOCK LIST",10,0xffd2c0e4,true),new LinearLayout.LayoutParams(0,-2,1));
        top.addView(txt(selected.size()+" selected",13,WHITE,true));overview.addView(top);
        overview.addView(txt(selected.isEmpty()?"No apps selected. Nothing will be blocked until you choose apps.":"Only the apps listed below can be blocked.",11,MUTED,false),m(-1,-2,0,7,0,12));
        Button choose=button("Choose apps  ↗");choose.setOnClickListener(v->show("apps"));
        overview.addView(choose,m(-1,dp(48),0,0,0,0));
        content.addView(overview,m(-1,-2,0,0,0,15));

        content.addView(section("CURRENTLY SELECTED"),m(-1,-2,0,0,0,8));
        if(selected.isEmpty())content.addView(note("Your block list is empty. Select any installed app when you're ready."),m(-1,-2,0,0,0,9));
        else {
            android.content.pm.PackageManager pm=getPackageManager();
            for(String pkg:new java.util.ArrayList<String>(selected)){
                LinearLayout row=card();row.setOrientation(LinearLayout.HORIZONTAL);
                row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(12),dp(10),dp(12),dp(10));
                row.setBackground(bg(0xff24222a,16));
                ImageView icon=new ImageView(this);
                try{icon.setImageDrawable(pm.getApplicationIcon(pkg));}catch(Exception ignored){}
                row.addView(icon,m(dp(34),dp(34),0,0,10,0));
                row.addView(txt(appLabel(pkg),13,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
                TextView remove=txt("UNBLOCK",9,0xffd2bce8,true);
                remove.setPadding(dp(9),dp(8),dp(9),dp(8));remove.setBackground(bg(0xff393241,12));
                row.addView(remove);
                remove.setOnClickListener(v->{java.util.Set<String> next=new java.util.HashSet<>(CadenceEnforcement.selectedPackages(this));next.remove(pkg);CadenceEnforcement.saveSelectedPackages(this,next);show("blocks");});
                content.addView(row,m(-1,-2,0,0,0,7));
            }
        }

        String youtube="com.google.android.youtube";
        if(getPackageManager().getLaunchIntentForPackage(youtube)!=null){
            boolean youtubeSelected=selected.contains(youtube);
            LinearLayout recommendation=card();recommendation.setPadding(dp(15),dp(15),dp(15),dp(15));
            recommendation.setBackground(bg(0xff292630,20));
            LinearLayout recTop=new LinearLayout(this);recTop.setGravity(Gravity.CENTER_VERTICAL);
            recTop.addView(txt("OPTIONAL RECOMMENDATION",9,0xffd3bfe8,true),new LinearLayout.LayoutParams(0,-2,1));
            TextView tag=txt("YOUTUBE",8,MUTED,true);tag.setPadding(dp(8),dp(5),dp(8),dp(5));tag.setBackground(bg(0xff3a343f,12));recTop.addView(tag);
            recommendation.addView(recTop);
            recommendation.addView(txt("Consider adding YouTube",15,WHITE,true),m(-1,-2,0,8,0,4));
            recommendation.addView(txt("Useful for lectures, but easy to drift into unrelated videos. It stays available unless you choose to block it.",10,MUTED,false),m(-1,-2,0,0,0,11));
            Button youtubeAction=button(youtubeSelected?"Remove YouTube from block list":"Add YouTube to block list");
            youtubeAction.setOnClickListener(v->{java.util.Set<String> next=new java.util.HashSet<>(CadenceEnforcement.selectedPackages(this));if(next.contains(youtube))next.remove(youtube);else next.add(youtube);CadenceEnforcement.saveSelectedPackages(this,next);show("blocks");});
            recommendation.addView(youtubeAction,m(-1,dp(46),0,0,0,0));
            content.addView(recommendation,m(-1,-2,0,13,0,15));
        }

        boolean active=CadenceEnforcement.isBlockingEnabled(this);
        Button toggle=button(active?"Stop blocking":"Start blocking");
        toggle.setOnClickListener(v->{
            if(active){CadenceEnforcement.setBlockingEnabled(this,false);CadenceUiSounds.play(this,"back");show("blocks");return;}
            if(!hasAccessibilityAccess()){show("permissions");return;}
            if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}
            CadenceEnforcement.setBlockingEnabled(this,true);CadenceUiSounds.play(this,"start");show("blocks");
        });
        content.addView(toggle,m(-1,dp(54),0,0,0,12));
        content.addView(navCard("Permissions & special access","Usage Access and Accessibility",()->show("permissions")),m(-1,-2,0,0,0,9));
        content.addView(note("Blocking is opt-in. Uncheck an app in Choose apps or use UNBLOCK here at any time. Android Accessibility access is required for enforcement."));
    }'''
s=replace_method(s,"    private void renderBlocks() {",blocks)

# Ensure app selection offers YouTube as an optional recommendation, with a
# one-tap add/remove action. The normal installed-app checkboxes remain editable.
needle='''        java.util.Set<String> selected=CadenceEnforcement.selectedPackages(this);
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();'''
insert='''        java.util.Set<String> selected=CadenceEnforcement.selectedPackages(this);
        String youtubePackage="com.google.android.youtube";
        if(getPackageManager().getLaunchIntentForPackage(youtubePackage)!=null) {
            boolean youtubeSelected=selected.contains(youtubePackage);
            LinearLayout suggestion=card();suggestion.setPadding(dp(13),dp(12),dp(13),dp(12));
            suggestion.setBackground(bg(0xff292630,18));
            suggestion.addView(txt("OPTIONAL SUGGESTION  ·  YOUTUBE",9,0xffd3bfe8,true));
            suggestion.addView(txt("YouTube is not selected by default. Add it only if you want Cadence to block it.",10,MUTED,false),m(-1,-2,0,5,0,9));
            Button youtubeChoice=button(youtubeSelected?"Remove YouTube":"Add YouTube");
            youtubeChoice.setOnClickListener(v->{java.util.Set<String> next=new java.util.HashSet<>(CadenceEnforcement.selectedPackages(this));if(next.contains(youtubePackage))next.remove(youtubePackage);else next.add(youtubePackage);CadenceEnforcement.saveSelectedPackages(this,next);show("apps");});
            suggestion.addView(youtubeChoice,m(-1,dp(42),0,0,0,0));
            content.addView(suggestion,m(-1,-2,0,0,0,12));
        }
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();'''
if needle not in s: raise RuntimeError("App selection insertion point missing")
s=s.replace(needle,insert,1)

# One-time migration: clear any legacy default YouTube selection so it is
# opt-in after updating. A user can immediately select it again.
old='''    static Set<String> selectedPackages(Context c) {
        return new HashSet<>(prefs(c).getStringSet("blocked_packages", new HashSet<String>()));
    }'''
new='''    static Set<String> selectedPackages(Context c) {
        android.content.SharedPreferences p=prefs(c);
        Set<String> saved=new HashSet<>(p.getStringSet("blocked_packages", new HashSet<String>()));
        if(!p.getBoolean("youtube_selection_opt_in_v1",false)) {
            saved.remove("com.google.android.youtube");
            p.edit().putStringSet("blocked_packages",new HashSet<>(saved))
                .putBoolean("youtube_selection_opt_in_v1",true).apply();
        }
        return saved;
    }'''
if old not in s: raise RuntimeError("selectedPackages method shape missing")
s=s.replace(old,new,1)

# Remove the implicit YouTube time-limit enforcement. Only explicitly selected
# packages can be blocked by the app-blocking engine.
enforcement=r'''    static boolean shouldBlock(Context c, String packageName) {
        if(packageName==null || packageName.equals(c.getPackageName())) return false;
        return (CadenceStore.focusActive(c) || isBlockingEnabled(c))
            && selectedPackages(c).contains(packageName);
    }'''
s=replace_method(s,"    static boolean shouldBlock(Context c, String packageName) {",enforcement)

# Keep any legacy YouTube usage display human-readable as well.
s=s.replace('String.format(java.util.Locale.ROOT,"%.2f h",usageMinutes()/60.0)','formatDuration(usageMinutes()*60000L)')
s=s.replace('String.format(java.util.Locale.ROOT,"%.1f h",usageMinutes()/60.0)','formatDuration(usageMinutes()*60000L)')
s=s.replace('CadenceUiSounds.play(this,"select");','')

# Page changes get a quiet transition sound and a restrained entrance animation.
if 'if(!target.equals(page)) CadenceUiSounds.play(this,"page");' not in s:
    if '        page=target;' not in s: raise RuntimeError("show() page assignment missing")
    s=s.replace('        page=target;','        if(!target.equals(page)) CadenceUiSounds.play(this,"page");\n        page=target;',1)
if 'wireUiFeedback(content);' not in s:
    s=append_to_method(s,"    private void show(String target) {",r'''
        wireUiFeedback(content);
        content.setAlpha(0f);content.setTranslationY(dp(8));
        content.animate().alpha(1f).translationY(0f).setDuration(190)
            .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
''')

# Attach one soft tap sound to clickable controls throughout each rendered page.
# Button labels select a slightly different tone for primary actions.
if 'private void wireUiFeedback(View view)' not in s:
    helper=r'''    private void wireUiFeedback(View view) {
        if(view==null)return;
        if(view.isClickable()) {
            view.setOnTouchListener((v,event)->{
                if(event.getAction()==android.view.MotionEvent.ACTION_UP) {
                    String sound="tap";
                    if(v instanceof Button) {
                        String label=((Button)v).getText().toString().toLowerCase(java.util.Locale.ROOT);
                        if(label.contains("start"))sound="start";
                        else if(label.contains("save")||label.contains("create"))sound="save";
                        else if(label.contains("back")||label.contains("cancel")||label.contains("unblock"))sound="back";
                    }
                    CadenceUiSounds.play(this,sound);
                }
                return false;
            });
        }
        if(view instanceof android.view.ViewGroup) {
            android.view.ViewGroup group=(android.view.ViewGroup)view;
            for(int i=0;i<group.getChildCount();i++)wireUiFeedback(group.getChildAt(i));
        }
    }
'''
    anchor='    private void renderSchedule() {'
    if anchor not in s: raise RuntimeError("helper insertion point missing")
    s=s.replace(anchor,helper+anchor,1)

activity.write_text(s,encoding="utf-8")
print("Cadence interaction + Schedule upgrade applied: quiet page/click sounds, entrance motion, floating schedule cards, opt-in app blocking and YouTube recommendation.")
