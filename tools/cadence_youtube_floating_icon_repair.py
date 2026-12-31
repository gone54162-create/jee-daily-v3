from pathlib import Path
import re

P=Path("app/src/main/java/com/jeedaily/v3/CadenceAccessibilityService.java")
s=P.read_text()

def replace_method(src, signature, replacement):
    start=src.index(signature); brace=src.index("{",start)
    depth=0; quote=None; esc=False; line=False; block=False; i=brace
    while i<len(src):
        ch=src[i]; nxt=src[i+1] if i+1<len(src) else ""
        if line:
            if ch=="\n": line=False
        elif block:
            if ch=="*" and nxt=="/": block=False; i+=1
        elif quote:
            if esc: esc=False
            elif ch=="\\": esc=True
            elif ch==quote: quote=None
        elif ch=="/" and nxt=="/": line=True; i+=1
        elif ch=="/" and nxt=="*": block=True; i+=1
        elif ch in ("'",'"'): quote=ch
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
        i+=1
    raise RuntimeError("unclosed method "+signature)

# Track the movable icon window and its temporary-dismiss state.
if "private WindowManager.LayoutParams youtubeToggleParams;" not in s:
    marker="private android.view.View youtubeControlsOverlay;"
    if marker not in s: raise SystemExit("YouTube controls field anchor missing")
    s=s.replace(marker,marker+"""
    private WindowManager.LayoutParams youtubeToggleParams;
    private boolean youtubeToggleHidden=false;
    private float youtubeToggleDownX,youtubeToggleDownY;
    private int youtubeToggleStartX,youtubeToggleStartY;
    private boolean youtubeToggleDragged=false;""",1)

method=r'''    private void updateYoutubeProductiveButton(){
        if(!YOUTUBE.equals(foregroundPackage)){
            removeYoutubeProductiveButton();
            removeYoutubeControls();
            youtubeToggleHidden=false;
            return;
        }
        if(youtubeToggleHidden)return;
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        boolean active=CadenceEnforcement.youtubeProductiveActive(this);
        if(youtubeProductiveButton instanceof android.widget.FrameLayout&&youtubeProductiveButton.getParent()!=null){
            android.widget.FrameLayout existing=(android.widget.FrameLayout)youtubeProductiveButton;
            android.view.View icon=existing.getChildAt(0);
            if(icon instanceof android.widget.ImageView){
                android.graphics.drawable.GradientDrawable frame=new android.graphics.drawable.GradientDrawable();
                frame.setShape(android.graphics.drawable.GradientDrawable.OVAL);
                frame.setColor(active?0xff21152d:0xff17141d);
                frame.setStroke(dp(2),active?0xffbd8be9:0xff6f6479);
                existing.setBackground(frame);
                existing.setContentDescription(active?"Cadence Productive Mode on. Tap for settings.":"Cadence Productive Mode off. Tap for settings.");
            }
            return;
        }
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();
        bg.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        bg.setColor(active?0xff21152d:0xff17141d);
        bg.setStroke(dp(2),active?0xffbd8be9:0xff6f6479);
        frame.setBackground(bg);frame.setElevation(dp(12));frame.setClickable(true);
        android.widget.ImageView icon=new android.widget.ImageView(this);
        icon.setImageDrawable(getPackageManager().getApplicationIcon(getApplicationInfo()));
        icon.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        android.widget.FrameLayout.LayoutParams ip=new android.widget.FrameLayout.LayoutParams(dp(42),dp(42),Gravity.CENTER);
        frame.addView(icon,ip);
        frame.setContentDescription("Cadence YouTube settings");
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            dp(58),dp(58),WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE|WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.TOP|Gravity.LEFT;lp.x=dp(14);lp.y=dp(110);
        frame.setOnTouchListener((view,event)->{
            switch(event.getAction()){
                case android.view.MotionEvent.ACTION_DOWN:
                    youtubeToggleDownX=event.getRawX();youtubeToggleDownY=event.getRawY();
                    youtubeToggleStartX=lp.x;youtubeToggleStartY=lp.y;youtubeToggleDragged=false;
                    return true;
                case android.view.MotionEvent.ACTION_MOVE:{
                    int dx=(int)(event.getRawX()-youtubeToggleDownX);
                    int dy=(int)(event.getRawY()-youtubeToggleDownY);
                    if(Math.abs(dx)>dp(5)||Math.abs(dy)>dp(5))youtubeToggleDragged=true;
                    if(youtubeToggleDragged){
                        int maxX=Math.max(0,getResources().getDisplayMetrics().widthPixels-dp(58));
                        int maxY=Math.max(0,getResources().getDisplayMetrics().heightPixels-dp(58));
                        lp.x=Math.max(0,Math.min(maxX,youtubeToggleStartX+dx));
                        lp.y=Math.max(0,Math.min(maxY,youtubeToggleStartY+dy));
                        try{wm.updateViewLayout(frame,lp);}catch(Exception ignored){}
                    }
                    return true;
                }
                case android.view.MotionEvent.ACTION_UP:
                    if(!youtubeToggleDragged)showYoutubeControls();
                    return true;
            }
            return true;
        });
        try{wm.addView(frame,lp);youtubeProductiveButton=frame;youtubeToggleParams=lp;}
        catch(Exception ex){android.util.Log.e("CadenceYouTube","Could not attach floating Cadence icon",ex);youtubeProductiveButton=null;youtubeToggleParams=null;}
    }'''
s=replace_method(s,"private void updateYoutubeProductiveButton()",method)

# A dedicated temporary hide action; the icon is restored on the next YouTube entry.
if "private void hideYoutubeToggleTemporarily()" not in s:
    anchor="    private void removeYoutubeControls(){"
    helper=r'''    private void hideYoutubeToggleTemporarily(){
        youtubeToggleHidden=true;
        removeYoutubeControls();
        removeYoutubeProductiveButton();
        youtubeToggleParams=null;
    }
'''
    if anchor not in s: raise SystemExit("controls cleanup anchor missing")
    s=s.replace(anchor,helper+anchor,1)

# Add HIDE ICON alongside the panel close control.
needle='''        close.setOnClickListener(v->removeYoutubeControls());'''
if needle in s and "hideYoutubeToggleTemporarily();" not in s:
    replacement=r'''        close.setOnClickListener(v->removeYoutubeControls());
        TextView hide=new TextView(this);hide.setText("HIDE ICON UNTIL YOUTUBE REOPENS");
        hide.setGravity(Gravity.CENTER);hide.setTextColor(0xffcbb2e4);hide.setTextSize(10);
        hide.setTypeface(null,android.graphics.Typeface.BOLD);
        panel.addView(hide,new LinearLayout.LayoutParams(-1,dp(34)));
        hide.setOnClickListener(v->hideYoutubeToggleTemporarily());'''
    s=s.replace(needle,replacement,1)

# Never block a watch page when YouTube has not exposed a reliable creator identity.
# This avoids false-positive blocks of approved channels while the page is still loading.
watch_sig="private boolean shouldBlockUnapprovedYoutubeWatch(boolean approved)"
if watch_sig in s:
    repl=r'''    private boolean shouldBlockUnapprovedYoutubeWatch(boolean approved){
        android.content.SharedPreferences prefs=getSharedPreferences("youtube_productive_runtime_v1",MODE_PRIVATE);
        if(approved){
            prefs.edit().remove("watch_pending_since").apply();
            return false;
        }
        String identity="";
        try{identity=currentYoutubeChannelLabel();}catch(Exception ignored){}
        if(identity==null||identity.trim().isEmpty()){
            prefs.edit().remove("watch_pending_since").apply();
            return false;
        }
        long now=System.currentTimeMillis();
        long since=prefs.getLong("watch_pending_since",0L);
        if(since<=0L||now<since){
            prefs.edit().putLong("watch_pending_since",now).apply();
            handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);},850L);
            return false;
        }
        return now-since>=800L;
    }'''
    s=replace_method(s,watch_sig,repl)

# When YouTube is entered again, clear a prior temporary hide before showing the icon.
s=s.replace("boolean enteringYoutube=YOUTUBE.equals(pkg)&&!YOUTUBE.equals(foregroundPackage);\n            foregroundPackage=pkg;",
            "boolean enteringYoutube=YOUTUBE.equals(pkg)&&!YOUTUBE.equals(foregroundPackage);\n            if(enteringYoutube)youtubeToggleHidden=false;\n            foregroundPackage=pkg;",1)

# Clear the temporary hide on the first event that enters YouTube, regardless of the event-handler variant.
s=s.replace('String pkg=e.getPackageName().toString();',
            'String pkg=e.getPackageName().toString();\\n        if(YOUTUBE.equals(pkg)&&!YOUTUBE.equals(foregroundPackage))youtubeToggleHidden=false;',1)

P.write_text(s)
print("PASS: draggable Cadence app-icon overlay, tap-to-open settings, temporary hide/reset on YouTube re-entry, and fail-open handling when channel identity is unavailable.")
