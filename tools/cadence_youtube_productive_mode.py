from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
service=ROOT/"CadenceAccessibilityService.java"
if not activity.exists() or not service.exists():
    raise SystemExit("Cadence Android source not found")

policy=ROOT/"CadenceYoutubeProductive.java"
policy.write_text(r'''package com.jeedaily.v3;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

final class CadenceYoutubeProductive {
    private static final String PREFS="cadence_v4";
    private static final String PREFIX="youtube_productive_";
    private CadenceYoutubeProductive(){}
    private static SharedPreferences p(Context c){return c.getSharedPreferences(PREFS,Context.MODE_PRIVATE);}
    static boolean enabled(Context c){return p(c).getBoolean(PREFIX+"enabled",false);}
    static void setEnabled(Context c,boolean v){p(c).edit().putBoolean(PREFIX+"enabled",v).apply();}
    static boolean shorts(Context c){return p(c).getBoolean(PREFIX+"shorts",false);}
    static boolean recommendations(Context c){return p(c).getBoolean(PREFIX+"recommendations",false);}
    static boolean homepage(Context c){return p(c).getBoolean(PREFIX+"homepage",false);}
    static boolean comments(Context c){return p(c).getBoolean(PREFIX+"comments",false);}
    static void set(Context c,String key,boolean value){
        if(!"shorts".equals(key)&&!"recommendations".equals(key)&&!"homepage".equals(key)&&!"comments".equals(key))return;
        p(c).edit().putBoolean(PREFIX+key,value).apply();
    }
    static String channels(Context c){return p(c).getString(PREFIX+"channels","");}
    static void setChannels(Context c,String value){p(c).edit().putString(PREFIX+"channels",value==null?"":value.trim()).apply();}
    static Set<String> channelTokens(Context c){
        HashSet<String> out=new HashSet<>();
        String raw=channels(c);
        for(String line:raw.split("[\\n,;]")){
            String s=line.trim().toLowerCase(Locale.ROOT);
            if(s.isEmpty())continue;
            Matcher id=Pattern.compile("(uc[a-z0-9_-]{20,})").matcher(s);
            Matcher handle=Pattern.compile("@[a-z0-9._-]{3,}").matcher(s);
            if(id.find())out.add(id.group());
            else if(handle.find())out.add(handle.group());
        }
        return out;
    }
    static boolean isChannelAllowed(Context c,String visibleText){
        if(visibleText==null)return false;
        String t=visibleText.toLowerCase(Locale.ROOT);
        for(String token:channelTokens(c))if(t.contains(token))return true;
        return false;
    }
}
''',encoding="utf-8")

s=activity.read_text(encoding="utf-8")
route='else if(target.equals("shorts")) renderShorts();'
if route not in s: raise SystemExit("Activity route anchor missing")
s=s.replace(route,route+'\n        else if(target.equals("youtube_productive")) renderYoutubeProductive();',1)
anchor='content.addView(navCard("YouTube Shorts","Manage Shorts separately",()->show("shorts")),m(-1,-2,0,0,0,8));'
if anchor not in s: raise SystemExit("Blocks page anchor missing")
s=s.replace(anchor,anchor+'\n        content.addView(navCard("YouTube Productive Mode",CadenceYoutubeProductive.enabled(this)?"Channel allowlist and independent controls · ON":"Allow selected channels and tune YouTube surfaces",()->show("youtube_productive")),m(-1,-2,0,0,0,8));',1)
method=r'''
    private void renderYoutubeProductive() {
        content.setPadding(dp(20),dp(20),dp(20),dp(24));
        header("YouTube Productive Mode","Keep useful channels available while reducing distracting surfaces.");
        content.addView(note("Channel matching currently uses visible YouTube channel IDs or @handles. Add exact IDs/handles; display names alone are deliberately not trusted."),m(-1,-2,0,0,0,12));
        final boolean[] enabled={CadenceYoutubeProductive.enabled(this)};
        android.widget.FrameLayout toggleFrame=new android.widget.FrameLayout(this);
        toggleFrame.setBackground(bg(PANEL,20));
        LinearLayout toggleRow=new LinearLayout(this);toggleRow.setGravity(Gravity.CENTER_VERTICAL);toggleRow.setPadding(dp(14),dp(12),dp(14),dp(12));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt("PRODUCTIVE MODE",11,WHITE,true));
        labels.addView(txt(enabled[0]?"Only approved channels are permitted":"Mode is off",10,MUTED,false),m(-1,-2,0,4,0,0));
        toggleRow.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        PenroseModeToggle penrose=new PenroseModeToggle(this,enabled[0]);
        toggleRow.addView(penrose,m(dp(78),dp(48),0,0,0,0));
        toggleFrame.addView(toggleRow);
        content.addView(toggleFrame,m(-1,-2,0,0,0,12));
        penrose.setOnClickListener(v->{enabled[0]=!enabled[0];CadenceYoutubeProductive.setEnabled(this,enabled[0]);penrose.setEnabledState(enabled[0]);labels.getChildAt(1).setVisibility(View.VISIBLE);((TextView)labels.getChildAt(1)).setText(enabled[0]?"Only approved channels are permitted":"Mode is off");});
        content.addView(section("INDEPENDENT CONTROLS"),m(-1,-2,0,8,0,8));
        addYoutubeProductiveSwitch("Block Shorts","Restrict Shorts separately","shorts");
        addYoutubeProductiveSwitch("Hide recommendations","Reduce suggested-video surfaces","recommendations");
        addYoutubeProductiveSwitch("Block homepage","Prevent opening the YouTube Home feed","homepage");
        addYoutubeProductiveSwitch("Hide comments","Reduce comment-section distractions","comments");
        content.addView(section("APPROVED CHANNELS"),m(-1,-2,0,14,0,8));
        content.addView(note("Paste one channel URL, @handle or canonical UC… channel ID per line. A handle must be visible to YouTube's accessibility tree for a match."),m(-1,-2,0,0,0,8));
        EditText channels=edit("https://youtube.com/@channelname\nUC…");
        channels.setMinLines(3);channels.setGravity(Gravity.TOP|Gravity.START);
        channels.setText(CadenceYoutubeProductive.channels(this));
        content.addView(channels,m(-1,dp(112),0,0,0,8));
        Button save=button("Save approved channels");
        save.setOnClickListener(v->{CadenceYoutubeProductive.setChannels(this,channels.getText().toString());android.widget.Toast.makeText(this,"Channel list saved",android.widget.Toast.LENGTH_SHORT).show();});
        content.addView(save,m(-1,dp(50),0,4,0,12));
        content.addView(note("Important: YouTube changes its accessibility layout frequently. This first pass only enforces a channel when an exact saved ID/handle is exposed; it does not claim reliable channel search or complete surface hiding yet."),m(-1,-2,0,0,0,10));
        content.addView(backButton("Back to Blocks","blocks"));
    }
    private void addYoutubeProductiveSwitch(String title,String subtitle,String key){
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(12),dp(8),dp(10),dp(8));row.setBackground(bg(PANEL,16));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt(title,13,WHITE,true));labels.addView(txt(subtitle,10,MUTED,false),m(-1,-2,0,3,0,0));
        row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch sw=new android.widget.Switch(this);
        boolean value="shorts".equals(key)?CadenceYoutubeProductive.shorts(this):"recommendations".equals(key)?CadenceYoutubeProductive.recommendations(this):"homepage".equals(key)?CadenceYoutubeProductive.homepage(this):CadenceYoutubeProductive.comments(this);
        sw.setChecked(value);sw.setShowText(false);sw.setOnCheckedChangeListener((b,checked)->CadenceYoutubeProductive.set(this,key,checked));
        row.addView(sw);content.addView(row,m(-1,-2,0,0,0,6));
    }
    private static class PenroseModeToggle extends View {
        private final Paint p=new Paint(3);private boolean on;
        PenroseModeToggle(Context c,boolean value){super(c);on=value;setClickable(true);}
        void setEnabledState(boolean value){on=value;invalidate();}
        @Override protected void onDraw(Canvas c){
            super.onDraw(c);float w=getWidth(),h=getHeight(),cx=w/2f,cy=h/2f;
            p.setStyle(Paint.Style.FILL);p.setColor(0xff211d29);c.drawRoundRect(0,0,w,h,h/2,h/2,p);
            float beam=Math.min(h*.22f,w*.20f);float x=on?w*.64f:w*.36f;
            p.setColor(on?0xffb894e8:0xff706b78);
            c.save();c.rotate(0,cx,cy);
            c.drawRoundRect(x-beam*1.35f,cy-beam*.42f,x+beam*1.35f,cy+beam*.42f,beam*.25f,beam*.25f,p);
            c.drawRoundRect(x-beam*.42f,cy-beam*1.35f,x+beam*.42f,cy+beam*1.35f,beam*.25f,beam*.25f,p);
            p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.5f);p.setColor(0xffe6d7f6);
            c.drawRoundRect(x-beam*1.35f,cy-beam*.42f,x+beam*1.35f,cy+beam*.42f,beam*.25f,beam*.25f,p);
            c.drawRoundRect(x-beam*.42f,cy-beam*1.35f,x+beam*.42f,cy+beam*1.35f,beam*.25f,beam*.25f,p);
            p.setStyle(Paint.Style.FILL);c.restore();
        }
    }

'''
marker='    private void renderApps() {'
if marker not in s: raise SystemExit("Activity method insertion point missing")
if 'private void renderYoutubeProductive()' not in s:s=s.replace(marker,method+marker,1)
activity.write_text(s,encoding="utf-8")

svc=service.read_text(encoding="utf-8")
old='''        if (!CadenceEnforcement.shouldBlock(this, foreground)) return;'''
new='''        if ("com.google.android.youtube".equals(foreground) && CadenceYoutubeProductive.enabled(this)) {
            android.view.accessibility.AccessibilityNodeInfo root=getRootInActiveWindow();
            StringBuilder visible=new StringBuilder();
            collectYoutubeText(root,visible,0);
            String text=visible.toString();
            boolean shorts=text.toLowerCase(java.util.Locale.ROOT).contains("shorts") ||
                (root!=null && containsYoutubeViewId(root,"reel"));
            if (shorts && CadenceYoutubeProductive.shorts(this)) { launchBlock(foreground); return; }
            boolean watch=text.contains("youtube.com/watch") || text.toLowerCase(java.util.Locale.ROOT).contains("video player");
            if (watch && !CadenceYoutubeProductive.isChannelAllowed(this,text)) { launchBlock(foreground); return; }
        }
        if (!CadenceEnforcement.shouldBlock(this, foreground)) return;'''
if old not in svc: raise SystemExit("Service enforcement anchor missing")
svc=svc.replace(old,new,1)
# Replace duplicated block-launch code with helper and append tree helpers
oldblock='''        try {
            Intent block = new Intent(this, CadenceBlockedActivity.class);
            block.putExtra("blocked_app", foreground);
            block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
            startActivity(block);
        } catch (Exception ignored) { }'''
svc=svc.replace(oldblock,'        launchBlock(foreground);',1)
svc=svc.replace('''        long now = System.currentTimeMillis();
        if (foreground.equals(lastBlockedPackage) && now-lastLaunchAt < 1200L) return;
        lastBlockedPackage = foreground;
        lastLaunchAt = now;
''','',1)
insert='''
    private void launchBlock(String foreground) {
        long now=System.currentTimeMillis();
        if(foreground.equals(lastBlockedPackage)&&now-lastLaunchAt<1200L)return;
        lastBlockedPackage=foreground;lastLaunchAt=now;
        try {
            Intent block=new Intent(this,CadenceBlockedActivity.class);
            block.putExtra("blocked_app",foreground);
            block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
            startActivity(block);
        }catch(Exception ignored){}
    }
    private void collectYoutubeText(android.view.accessibility.AccessibilityNodeInfo node,StringBuilder out,int depth){
        if(node==null||depth>18)return;
        CharSequence t=node.getText(),d=node.getContentDescription();
        if(t!=null)out.append(' ').append(t);
        if(d!=null)out.append(' ').append(d);
        for(int i=0;i<node.getChildCount();i++)collectYoutubeText(node.getChild(i),out,depth+1);
    }
    private boolean containsYoutubeViewId(android.view.accessibility.AccessibilityNodeInfo node,String token){
        if(node==null)return false;
        String id=node.getViewIdResourceName();
        if(id!=null&&id.toLowerCase(java.util.Locale.ROOT).contains(token))return true;
        for(int i=0;i<node.getChildCount();i++)if(containsYoutubeViewId(node.getChild(i),token))return true;
        return false;
    }
'''
svc=svc.replace('    @Override public void onInterrupt() { }',insert+'\n    @Override public void onInterrupt() { }')
service.write_text(svc,encoding="utf-8")
print("YouTube Productive Mode first-pass source patch applied")
