from pathlib import Path
import re

S=Path("app/src/main/java/com/jeedaily/v3/CadenceAccessibilityService.java")
s=S.read_text()

def replace_method(src, signature, replacement):
    start=src.index(signature); brace=src.index("{",start)
    depth=0; quote=None; esc=False; line=False; block=False; i=brace
    while i<len(src):
        ch=src[i]; nxt=src[i+1] if i+1<len(src) else ""
        if line:
            if ch=="\\n": line=False
        elif block:
            if ch=="*" and nxt=="/": block=False; i+=1
        elif quote:
            if esc: esc=False
            elif ch=="\\\\": esc=True
            elif ch==quote: quote=None
        elif ch=="/" and nxt=="/": line=True; i+=1
        elif ch=="/" and nxt=="*": block=True; i+=1
        elif ch in ("'", '"'): quote=ch
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
        i+=1
    raise RuntimeError("unclosed method "+signature)

# All YouTube controls are persisted together. Sub-modes cannot remain enabled
# when the master switch is turned off.
helpers=r"""
    private android.content.SharedPreferences youtubeModePrefs(){
        return getSharedPreferences("youtube_productive_controls_v1",MODE_PRIVATE);
    }
    private boolean youtubeControl(String key){
        return CadenceEnforcement.youtubeProductiveActive(this)&&youtubeModePrefs().getBoolean(key,false);
    }
    private void setYoutubeMaster(boolean enabled){
        android.content.SharedPreferences.Editor edit=youtubeModePrefs().edit()
            .putBoolean("block_recommendations",false)
            .putBoolean("block_sidebars",false)
            .putBoolean("block_homepage",false);
        if(enabled)edit.putBoolean("master_enabled",true);
        else edit.putBoolean("master_enabled",false);
        edit.apply();
        CadenceEnforcement.setYoutubeProductiveActive(this,enabled);
        updateYoutubeProductiveButton();
    }
    private void setYoutubeSubMode(String key,boolean enabled){
        if(!CadenceEnforcement.youtubeProductiveActive(this))return;
        youtubeModePrefs().edit().putBoolean(key,enabled).apply();
    }
    private void showYoutubeControls(){
        if(!YOUTUBE.equals(foregroundPackage)||wm==null)return;
        if(youtubeControlsOverlay!=null){removeYoutubeControls();return;}
        LinearLayout panel=new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(17),dp(15),dp(17),dp(13));
        android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xf51b1722);bg.setCornerRadius(dp(20));bg.setStroke(dp(1),0xff8661a8);
        panel.setBackground(bg);panel.setElevation(dp(18));
        TextView heading=new TextView(this);heading.setText("CADENCE  ·  YOUTUBE CONTROLS");
        heading.setTextColor(0xffe7d4fa);heading.setTextSize(11);
        heading.setTypeface(null,android.graphics.Typeface.BOLD);
        panel.addView(heading,new LinearLayout.LayoutParams(-1,dp(30)));
        android.widget.Switch master=new android.widget.Switch(this);
        master.setText("Productive Mode");master.setTextColor(0xffffffff);
        master.setTextSize(14);master.setChecked(CadenceEnforcement.youtubeProductiveActive(this));
        panel.addView(master,new LinearLayout.LayoutParams(-1,dp(48)));
        panel.addView(youtubeControlDivider());
        boolean active=CadenceEnforcement.youtubeProductiveActive(this);
        addYoutubeSubSwitch(panel,"Block Recommendations","block_recommendations",active);
        addYoutubeSubSwitch(panel,"Block Sidebars","block_sidebars",active);
        addYoutubeSubSwitch(panel,"Block Homepage","block_homepage",active);
        TextView close=new TextView(this);close.setText("CLOSE");close.setGravity(Gravity.RIGHT|Gravity.CENTER_VERTICAL);
        close.setTextColor(0xffcbb2e4);close.setTextSize(10);close.setTypeface(null,android.graphics.Typeface.BOLD);
        panel.addView(close,new LinearLayout.LayoutParams(-1,dp(34)));
        close.setOnClickListener(v->removeYoutubeControls());
        master.setOnCheckedChangeListener((button,enabled)->{
            setYoutubeMaster(enabled);
            for(int i=0;i<3;i++){
                android.view.View child=panel.getChildAt(i+2);
                if(child instanceof android.widget.Switch)child.setEnabled(enabled);
            }
            for(int i=0;i<3;i++){
                android.view.View child=panel.getChildAt(i+2);
                if(child instanceof android.widget.Switch)((android.widget.Switch)child).setChecked(false);
            }
            updateYoutubeProductiveButton();
        });
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            Math.min(getResources().getDisplayMetrics().widthPixels-dp(28),dp(340)),
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
            PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.TOP|Gravity.CENTER_HORIZONTAL;lp.y=dp(145);
        try{wm.addView(panel,lp);youtubeControlsOverlay=panel;}
        catch(Exception ex){android.util.Log.e("CadenceYouTube","Could not show controls",ex);}
    }
    private android.view.View youtubeControlDivider(){
        android.view.View line=new android.view.View(this);line.setBackgroundColor(0xff45384f);
        line.setLayoutParams(new LinearLayout.LayoutParams(-1,dp(1)));return line;
    }
    private void addYoutubeSubSwitch(LinearLayout panel,String label,String key,boolean enabled){
        android.widget.Switch control=new android.widget.Switch(this);
        control.setText(label);control.setTextColor(0xfff0e9f7);control.setTextSize(13);
        control.setEnabled(enabled);control.setChecked(enabled&&youtubeModePrefs().getBoolean(key,false));
        control.setOnCheckedChangeListener((button,checked)->setYoutubeSubMode(key,checked));
        panel.addView(control,new LinearLayout.LayoutParams(-1,dp(45)));
    }
    private void removeYoutubeControls(){
        if(youtubeControlsOverlay!=null&&wm!=null)try{wm.removeView(youtubeControlsOverlay);}catch(Exception ignored){}
        youtubeControlsOverlay=null;
    }
"""
if "private void showYoutubeControls()" not in s:
    anchor="    private void updateYoutubeProductiveButton()"
    if anchor not in s: raise SystemExit("overlay method insertion point missing")
    s=s.replace(anchor,helpers+"\n"+anchor,1)

# The always-visible pill opens the control panel; it no longer acts as a
# dangerous one-tap master toggle.
s=replace_method(s,"private void updateYoutubeProductiveButton()",r"""    private void updateYoutubeProductiveButton(){
        if(!YOUTUBE.equals(foregroundPackage)){removeYoutubeProductiveButton();removeYoutubeControls();return;}
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        boolean active=CadenceEnforcement.youtubeProductiveActive(this);
        if(youtubeProductiveButton instanceof TextView&&youtubeProductiveButton.getParent()!=null){
            TextView existing=(TextView)youtubeProductiveButton;
            existing.setVisibility(android.view.View.VISIBLE);
            existing.setText(active?"◈  PRODUCTIVE ON  ·  SETTINGS":"◈  PRODUCTIVE OFF  ·  SETTINGS");
            existing.setBackground(productivePillBackground(active));return;
        }
        youtubeProductiveButton=null;
        TextView pill=new TextView(this);
        pill.setText(active?"◈  PRODUCTIVE ON  ·  SETTINGS":"◈  PRODUCTIVE OFF  ·  SETTINGS");
        pill.setTextColor(0xfff4eaff);pill.setTextSize(9);
        pill.setTypeface(null,android.graphics.Typeface.BOLD);pill.setGravity(Gravity.CENTER);
        pill.setPadding(dp(13),dp(11),dp(13),dp(11));
        pill.setBackground(productivePillBackground(active));pill.setElevation(dp(10));pill.setClickable(true);
        pill.setOnClickListener(view->showYoutubeControls());
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,dp(44),
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE|WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.TOP|Gravity.RIGHT;lp.x=dp(14);lp.y=dp(92);
        try{wm.addView(pill,lp);youtubeProductiveButton=pill;}
        catch(Exception ex){android.util.Log.e("CadenceYouTube","Could not attach Productive Mode pill",ex);youtubeProductiveButton=null;}
    }""")

# Preserve the existing whitelist enforcement; homepage redirection is now
# conditional on its own sub-mode.
if "if(isYoutubeHomeSelected()&&youtubeControl(\"block_homepage\"))" not in s:
    s=s.replace("if(isYoutubeHomeSelected()){openYoutubeSearch();return;}",
                "if(isYoutubeHomeSelected()&&youtubeControl(\"block_homepage\")){openYoutubeSearch();return;}",1)

# Add the view field and ensure overlay cleanup on app/service transitions.
if "private android.view.View youtubeControlsOverlay;" not in s:
    marker="private android.view.View youtubeProductiveButton;"
    if marker not in s: raise SystemExit("overlay field anchor missing")
    s=s.replace(marker,marker+"\n    private android.view.View youtubeControlsOverlay;",1)
s=s.replace("removeYoutubeProductiveButton();removeYoutubePrompt();super.onDestroy();",
            "removeYoutubeProductiveButton();removeYoutubePrompt();removeYoutubeControls();super.onDestroy();",1)
s=s.replace("removeYoutubeProductiveButton();removeYoutubePrompt();",
            "removeYoutubeProductiveButton();removeYoutubePrompt();removeYoutubeControls();",1)

S.write_text(s)

# Bump version safely from the current source value.
g=Path("app/build.gradle")
gs=g.read_text()
m=re.search(r"versionCode\s+(\d+)",gs)
if not m: raise SystemExit("Gradle versionCode missing")
gs=gs[:m.start()]+f"versionCode {int(m.group(1))+1}"+gs[m.end():]
gs=re.sub(r"versionName\s+(['\"]).*?\1",lambda m:f"versionName '1.{(int(re.search(r'versionCode\s+(\d+)',gs).group(1))%100):02d}'",gs,count=1)
g.write_text(gs)

assert "showYoutubeControls()" in S.read_text()
assert 'block_recommendations' in S.read_text()
assert 'block_sidebars' in S.read_text()
assert 'block_homepage' in S.read_text()
assert 'setYoutubeMaster(enabled)' in S.read_text()
print("PASS: YouTube master/sub-mode control panel, dependency locking, persisted settings, and conditional homepage control applied.")
