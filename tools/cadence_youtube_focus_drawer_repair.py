from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
SERVICE=ROOT/"CadenceAccessibilityService.java"
ACTIVITY=ROOT/"CadenceActivity.java"

def replace_method(src, signature, replacement):
    start=src.index(signature)
    brace=src.index("{",start)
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

# --- YouTube floating icon: compact, draggable, idle-peek, and reappears after leaving YouTube. ---
s=SERVICE.read_text(encoding="utf-8")
field_anchor="private boolean youtubeToggleDragged=false;"
if field_anchor not in s: raise SystemExit("floating toggle state anchor missing")
if "youtubeTogglePeekRunnable" not in s:
    s=s.replace(field_anchor,field_anchor+"""
    private Runnable youtubeTogglePeekRunnable;
    private boolean youtubeTogglePeeked=false;
    private boolean youtubeToggleTouchRestored=false;
    private int youtubeToggleRestX,youtubeToggleRestY;""",1)

if "private void scheduleYoutubeTogglePeek(" not in s:
    anchor="    private void hideYoutubeToggleTemporarily(){"
    helper=r'''    private void scheduleYoutubeTogglePeek(android.view.View frame,WindowManager.LayoutParams lp){
        if(handler==null)return;
        if(youtubeTogglePeekRunnable!=null)handler.removeCallbacks(youtubeTogglePeekRunnable);
        youtubeTogglePeekRunnable=()->{
            if(!YOUTUBE.equals(foregroundPackage)||youtubeProductiveButton!=frame||frame.getParent()==null)return;
            int width=getResources().getDisplayMetrics().widthPixels;
            youtubeToggleRestX=lp.x;youtubeToggleRestY=lp.y;
            boolean dockRight=lp.x>width/2;
            lp.x=dockRight?Math.max(0,width-dp(24)):-dp(24);
            youtubeTogglePeeked=true;
            frame.animate().alpha(.32f).setDuration(260L).start();
            try{wm.updateViewLayout(frame,lp);}catch(Exception ignored){}
        };
        handler.postDelayed(youtubeTogglePeekRunnable,4500L);
    }
'''
    if anchor not in s: raise SystemExit("temporary hide anchor missing")
    s=s.replace(anchor,helper+anchor,1)

if "private android.view.View createYoutubePenroseGlyph()" not in s:
    s=s.replace("    private void updateYoutubeProductiveButton()",r'''    private android.view.View createYoutubePenroseGlyph(){
        return new android.view.View(this){
            private final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            @Override protected void onDraw(android.graphics.Canvas c){
                super.onDraw(c);float u=Math.min(getWidth(),getHeight()),cx=getWidth()/2f,cy=getHeight()/2f;
                c.save();c.translate(cx-u*.43f,cy-u*.43f);c.scale(u/48f,u/48f);
                p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeCap(android.graphics.Paint.Cap.ROUND);p.setStrokeJoin(android.graphics.Paint.Join.ROUND);
                p.setStrokeWidth(6.2f);p.setColor(0xffa66be8);
                android.graphics.Path outer=new android.graphics.Path();outer.moveTo(24,4);outer.lineTo(43,37);outer.lineTo(5,37);outer.close();c.drawPath(outer,p);
                p.setStrokeWidth(3.2f);p.setColor(0xffd6b5ff);
                android.graphics.Path inner=new android.graphics.Path();inner.moveTo(24,11);inner.lineTo(36,32);inner.lineTo(12,32);inner.close();c.drawPath(inner,p);
                p.setStrokeWidth(2f);p.setColor(0xfff0e3ff);c.drawLine(24,4,24,11,p);c.drawLine(43,37,36,32,p);c.drawLine(5,37,12,32,p);
                c.restore();
            }
        };
    }'''+"\n    private void updateYoutubeProductiveButton()",1)

method=r'''    private void updateYoutubeProductiveButton(){
        if(!YOUTUBE.equals(foregroundPackage)){
            if(handler!=null&&youtubeTogglePeekRunnable!=null)handler.removeCallbacks(youtubeTogglePeekRunnable);
            removeYoutubeProductiveButton();removeYoutubeControls();youtubeToggleHidden=false;youtubeTogglePeeked=false;
            return;
        }
        if(youtubeToggleHidden)return;
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        boolean active=CadenceEnforcement.youtubeProductiveActive(this);
        if(youtubeProductiveButton instanceof android.widget.FrameLayout&&youtubeProductiveButton.getParent()!=null){
            android.widget.FrameLayout existing=(android.widget.FrameLayout)youtubeProductiveButton;
            android.graphics.drawable.GradientDrawable frameBg=new android.graphics.drawable.GradientDrawable();
            frameBg.setColor(active?0xf51d1528:0xf518161d);frameBg.setCornerRadius(dp(13));
            frameBg.setStroke(dp(1),active?0xffbd8be9:0xff786b88);
            existing.setBackground(frameBg);
            existing.setContentDescription(active?"Cadence YouTube Productive Mode on. Tap for settings.":"Cadence YouTube Productive Mode off. Tap for settings.");
            return;
        }
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();
        bg.setCornerRadius(dp(13));
        bg.setColor(active?0xff21152d:0xff17141d);
        bg.setStroke(dp(1),active?0xffbd8be9:0xff6f6479);
        frame.setBackground(bg);frame.setElevation(dp(9));frame.setClickable(true);
        android.view.View glyph=createYoutubePenroseGlyph();
        android.widget.FrameLayout.LayoutParams ip=new android.widget.FrameLayout.LayoutParams(dp(34),dp(34),Gravity.CENTER);
        frame.addView(glyph,ip);
        frame.setContentDescription("Cadence YouTube settings");
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            dp(48),dp(48),WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE|WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.TOP|Gravity.LEFT;lp.x=dp(14);lp.y=dp(110);
        youtubeToggleRestX=lp.x;youtubeToggleRestY=lp.y;
        final boolean[] dragged={false};
        final float[] down={0f,0f};
        final int[] start={0,0};
        final boolean[] restoredFromPeek={false};
        frame.setOnTouchListener((view,event)->{
            switch(event.getAction()){
                case android.view.MotionEvent.ACTION_DOWN:
                    if(handler!=null&&youtubeTogglePeekRunnable!=null)handler.removeCallbacks(youtubeTogglePeekRunnable);
                    restoredFromPeek[0]=youtubeTogglePeeked;
                    if(youtubeTogglePeeked){
                        lp.x=youtubeToggleRestX;lp.y=youtubeToggleRestY;
                        youtubeTogglePeeked=false;frame.setAlpha(1f);
                        try{wm.updateViewLayout(frame,lp);}catch(Exception ignored){}
                    }
                    down[0]=event.getRawX();down[1]=event.getRawY();
                    start[0]=lp.x;start[1]=lp.y;dragged[0]=false;
                    return true;
                case android.view.MotionEvent.ACTION_MOVE:{
                    int dx=(int)(event.getRawX()-down[0]);
                    int dy=(int)(event.getRawY()-down[1]);
                    if(Math.abs(dx)>dp(5)||Math.abs(dy)>dp(5))dragged[0]=true;
                    if(dragged[0]){
                        int maxX=Math.max(0,getResources().getDisplayMetrics().widthPixels-dp(48));
                        int maxY=Math.max(0,getResources().getDisplayMetrics().heightPixels-dp(48));
                        lp.x=Math.max(0,Math.min(maxX,start[0]+dx));
                        lp.y=Math.max(0,Math.min(maxY,start[1]+dy));
                        youtubeToggleRestX=lp.x;youtubeToggleRestY=lp.y;
                        try{wm.updateViewLayout(frame,lp);}catch(Exception ignored){}
                    }
                    return true;
                }
                case android.view.MotionEvent.ACTION_UP:
                    if(!restoredFromPeek[0]&&!dragged[0])showYoutubeControls();
                    scheduleYoutubeTogglePeek(frame,lp);
                    return true;
            }
            return true;
        });
        try{
            wm.addView(frame,lp);youtubeProductiveButton=frame;youtubeToggleParams=lp;
            scheduleYoutubeTogglePeek(frame,lp);
        }catch(Exception ex){
            android.util.Log.e("CadenceYouTube","Could not attach floating Cadence icon",ex);
            youtubeProductiveButton=null;youtubeToggleParams=null;
        }
    }'''
s=replace_method(s,"private void updateYoutubeProductiveButton()",method)

# Cancel pending peek whenever the overlay is removed.
remove_sig="private void removeYoutubeProductiveButton()"
if remove_sig in s:
    a=s.index(remove_sig); brace=s.index("{",a)
    # Insert only once at method start.
    if "handler.removeCallbacks(youtubeTogglePeekRunnable)" not in s[brace:brace+350]:
        s=s[:brace+1]+"""
        if(handler!=null&&youtubeTogglePeekRunnable!=null)handler.removeCallbacks(youtubeTogglePeekRunnable);
        youtubeTogglePeeked=false;
"""+s[brace+1:]

# Reset the one-time hide state on every actual exit from YouTube, including Cadence itself.
event_sig="@Override public void onAccessibilityEvent(AccessibilityEvent e)"
if event_sig not in s: raise SystemExit("accessibility event method missing")
a=s.index(event_sig); b=s.index("    private ",a+len(event_sig))
event=s[a:b]
event=event.replace('''            if(cls.contains("CadenceActivity")||cls.contains("CadenceBlockedActivity")){
                foregroundPackage=pkg;''','''            if(cls.contains("CadenceActivity")||cls.contains("CadenceBlockedActivity")){
                if(YOUTUBE.equals(foregroundPackage)){youtubeToggleHidden=false;youtubeTogglePeeked=false;}
                foregroundPackage=pkg;''',1)
event=event.replace('''            }else{
                handler.removeCallbacks(youtubeTicker);youtubeTickerScheduled=false;''','''            }else{
                if(YOUTUBE.equals(foregroundPackage)){youtubeToggleHidden=false;youtubeTogglePeeked=false;}
                handler.removeCallbacks(youtubeTicker);youtubeTickerScheduled=false;''',1)
s=s[:a]+event+s[b:]
SERVICE.write_text(s,encoding="utf-8")

# --- Active Focus: swipe-up drawer listing launchable apps not blocked by this Focus session. ---
a=ACTIVITY.read_text(encoding="utf-8")
if "private void addFocusAllowedAppsSlider()" not in a:
    method=r'''    private void addFocusAllowedAppsSlider(){
        LinearLayout drawer=new LinearLayout(this);drawer.setOrientation(LinearLayout.VERTICAL);
        drawer.setPadding(dp(12),dp(10),dp(12),dp(8));drawer.setBackground(bg(0xe91d1925,16));
        drawer.setVisibility(View.GONE);
        TextView title=txt("ALLOWED APPS  ·  FOCUS SESSION",9,0xffd9c2f0,true);
        drawer.addView(title,new LinearLayout.LayoutParams(-1,dp(22)));
        TextView hint=txt("Open an app without ending your Focus session.",9,0xffaaa0b5,false);
        drawer.addView(hint,new LinearLayout.LayoutParams(-1,dp(20)));
        android.widget.ScrollView scroll=new android.widget.ScrollView(this);
        scroll.setFillViewport(false);scroll.setVerticalScrollBarEnabled(true);
        LinearLayout rows=new LinearLayout(this);rows.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(rows,new android.widget.ScrollView.LayoutParams(-1,-2));
        drawer.addView(scroll,new LinearLayout.LayoutParams(-1,dp(178)));

        android.content.pm.PackageManager pm=getPackageManager();
        java.util.Set<String> blocked=CadenceEnforcement.focusSelectedPackages(this);
        java.util.ArrayList<android.content.pm.ApplicationInfo> allowed=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)){
            if(info.packageName.equals(getPackageName())||blocked.contains(info.packageName))continue;
            if(pm.getLaunchIntentForPackage(info.packageName)==null)continue;
            allowed.add(info);
        }
        java.util.Collections.sort(allowed,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        if(allowed.isEmpty()){
            TextView empty=txt("No launchable apps are currently available.",10,0xffb7adbf,false);
            rows.addView(empty,new LinearLayout.LayoutParams(-1,dp(42)));
        }else{
            for(android.content.pm.ApplicationInfo info:allowed){
                String packageName=info.packageName;
                LinearLayout item=new LinearLayout(this);item.setGravity(Gravity.CENTER_VERTICAL);
                item.setPadding(dp(7),dp(4),dp(7),dp(4));
                item.setBackground(bg(0x552d2637,10));
                android.widget.ImageView appIcon=new android.widget.ImageView(this);
                appIcon.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
                try{appIcon.setImageDrawable(pm.getApplicationIcon(info));}
                catch(Exception ignored){appIcon.setImageResource(android.R.drawable.sym_def_app_icon);}
                item.addView(appIcon,new LinearLayout.LayoutParams(dp(28),dp(28)));
                TextView label=txt(pm.getApplicationLabel(info).toString(),11,0xffeee8f5,false);
                label.setSingleLine(true);label.setEllipsize(android.text.TextUtils.TruncateAt.END);
                LinearLayout.LayoutParams textParams=new LinearLayout.LayoutParams(0,dp(36),1f);
                textParams.leftMargin=dp(10);item.addView(label,textParams);
                TextView open=txt("OPEN",8,0xffc7a5ed,true);
                item.addView(open,new LinearLayout.LayoutParams(dp(42),dp(36)));
                item.setOnClickListener(v->{
                    android.content.Intent launch=pm.getLaunchIntentForPackage(packageName);
                    if(launch!=null){
                        try{startActivity(launch);}
                        catch(Exception ex){android.util.Log.w("CadenceFocus","Could not open allowed app "+packageName,ex);}
                    }
                });
                rows.addView(item,new LinearLayout.LayoutParams(-1,dp(40)));
                View gap=new View(this);rows.addView(gap,new LinearLayout.LayoutParams(1,dp(5)));
            }
        }

        TextView handle=txt("⌃   SWIPE UP TO OPEN ALLOWED APPS   ⌃",9,0xffd4b9ef,true);
        handle.setGravity(Gravity.CENTER);handle.setPadding(dp(8),dp(7),dp(8),dp(7));
        handle.setBackground(bg(0x997d6498,14));
        final float[] downY={0f};
        handle.setOnTouchListener((view,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){downY[0]=event.getRawY();return true;}
            if(event.getAction()==android.view.MotionEvent.ACTION_UP){
                float delta=event.getRawY()-downY[0];
                if(delta < -dp(24)){
                    drawer.setVisibility(View.VISIBLE);
                    handle.setText("⌄   SWIPE DOWN TO CLOSE ALLOWED APPS   ⌄");
                    drawer.setAlpha(0f);drawer.animate().alpha(1f).setDuration(180L).start();
                }else if(delta > dp(24)){
                    drawer.animate().alpha(0f).setDuration(130L).withEndAction(()->drawer.setVisibility(View.GONE)).start();
                    handle.setText("⌃   SWIPE UP TO OPEN ALLOWED APPS   ⌃");
                }
                return true;
            }
            return true;
        });
        content.addView(drawer,new LinearLayout.LayoutParams(-1,-2));
        LinearLayout.LayoutParams handleParams=new LinearLayout.LayoutParams(-1,dp(36));
        handleParams.topMargin=dp(7);
        content.addView(handle,handleParams);
    }'''
    anchor="    private void renderActiveFocus()"
    if anchor not in a: raise SystemExit("renderActiveFocus anchor missing")
    a=a.replace(anchor,method+"\n\n"+anchor,1)

focus_sig="    private void renderActiveFocus()"
a0=a.index(focus_sig); a1=a.index("    private ",a0+len(focus_sig))
focus=a[a0:a1]
anchor='''        content.addView(actions,m(-1,dp(40),0,0,0,0));'''
if "addFocusAllowedAppsSlider();" not in focus:
    if anchor not in focus: raise SystemExit("Active Focus action-row insertion anchor missing")
    focus=focus.replace(anchor,anchor+"\n        addFocusAllowedAppsSlider();",1)
    a=a[:a0]+focus+a[a1:]
ACTIVITY.write_text(a,encoding="utf-8")

# Increment Android version metadata once for this combined repair.
gradle=Path("app/build.gradle")
g=gradle.read_text(encoding="utf-8")
m=re.search(r"versionCode\s+(\d+)",g)
if not m: raise SystemExit("versionCode missing")
v=int(m.group(1))+1
g=g[:m.start()]+f"versionCode {v}"+g[m.end():]
g=re.sub(r"versionName\s+['\"][^'\"]+['\"]",f"versionName '1.{v%100:02d}'",g,count=1)
gradle.write_text(g,encoding="utf-8")

assert "postDelayed(youtubeTogglePeekRunnable,4500L)" in s
assert "frame.animate().alpha(.32f)" in s
assert "youtubeToggleHidden=false" in event
assert "addFocusAllowedAppsSlider();" in a
assert "CadenceEnforcement.focusSelectedPackages(this)" in a
assert "SWIPE UP TO OPEN ALLOWED APPS" in a
print(f"PASS: violet Penrose toggle edge-peek, YouTube re-entry reset, Active Focus allowed-app swipe drawer, version 1.{v%100:02d}")
