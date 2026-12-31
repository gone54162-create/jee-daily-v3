from pathlib import Path
import re

ACT=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
SVC=Path("app/src/main/java/com/jeedaily/v3/CadenceAccessibilityService.java")

def method_span(src, signature):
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
            if depth==0:return start,i+1
        i+=1
    raise RuntimeError("unclosed method "+signature)

def replace_method(src, signature, replacement):
    a,b=method_span(src,signature)
    return src[:a]+replacement+src[b:]

a=ACT.read_text(encoding="utf-8")
# Make the dedicated allowed-apps route accessible while a Focus session is active.
old='''                && !target.equals("active_focus")
                && !target.equals("focus_environment")'''
new='''                && !target.equals("active_focus")
                && !target.equals("focus_allowed_apps")
                && !target.equals("focus_environment")'''
if old in a:a=a.replace(old,new,1)
else:
    if '&& !target.equals("focus_allowed_apps")' not in a: raise SystemExit("active-session navigation guard anchor missing")

a=a.replace('''if(!"active_focus".equals(target)&&!(CadenceStore.sessionRunning(this)&&(target.equals("focus_environment")||target.equals("focus_theme")||target.equals("focus_sound"))))CadenceDevicePolicy.leaveFocusRestrictions(this);''',
'''if(!"active_focus".equals(target)&&!"focus_allowed_apps".equals(target)&&!(CadenceStore.sessionRunning(this)&&(target.equals("focus_environment")||target.equals("focus_theme")||target.equals("focus_sound"))))CadenceDevicePolicy.leaveFocusRestrictions(this);''',1)

a=a.replace('''if(target.equals("active_focus")) nav.setVisibility(View.GONE);''','''if(target.equals("active_focus")||target.equals("focus_allowed_apps")) nav.setVisibility(View.GONE);''',1)
a=a.replace('''if(target.equals("active_focus")) applyFocusBackground();''','''if(target.equals("active_focus")||target.equals("focus_allowed_apps")) applyFocusBackground();''',1)
a=a.replace('''else if(target.equals("active_focus")) renderActiveFocus();''','''else if(target.equals("active_focus")) renderActiveFocus();
        else if(target.equals("focus_allowed_apps")) renderFocusAllowedAppsPage();''',1)
# Keep the side handle in the root layer, not in the scrolling session content.
if 'addFocusAllowedAppsEdgeHandle(root)' not in a:
    anchor='''        if(!target.equals("active_focus")&&!target.equals("shreya_onboarding")'''
    if anchor not in a: raise SystemExit("post-render overlay insertion anchor missing")
    a=a.replace(anchor,'''        if(target.equals("active_focus")) addFocusAllowedAppsEdgeHandle(root);
        if(!target.equals("active_focus")&&!target.equals("focus_allowed_apps")&&!target.equals("shreya_onboarding")''',1)

# Remove the previous expanding drawer. The handle now navigates to a true page.
a=a.replace('''        addFocusAllowedAppsSlider();''','''        // Allowed apps are opened on a dedicated page from the vertical edge handle.''',1)

# Add a right-edge vertical swipe handle and a dedicated full-screen app page.
if "private void addFocusAllowedAppsEdgeHandle(" not in a:
    methods=r'''
    private void addFocusAllowedAppsEdgeHandle(android.widget.FrameLayout root){
        android.widget.FrameLayout tab=new android.widget.FrameLayout(this);
        android.graphics.drawable.GradientDrawable shape=new android.graphics.drawable.GradientDrawable();
        shape.setColor(0xe91b1724);shape.setCornerRadii(new float[]{dp(13),dp(13),0,0,0,0,dp(13),dp(13)});
        shape.setStroke(dp(1),0x887f5da5);tab.setBackground(shape);tab.setElevation(dp(12));
        TextView label=txt("APPS  ›",9,0xffe4d1f5,true);label.setGravity(Gravity.CENTER);
        label.setRotation(270f);
        tab.addView(label,new android.widget.FrameLayout.LayoutParams(dp(112),dp(30),Gravity.CENTER));
        android.widget.FrameLayout.LayoutParams lp=new android.widget.FrameLayout.LayoutParams(dp(34),dp(132),Gravity.RIGHT|Gravity.CENTER_VERTICAL);
        lp.rightMargin=0;root.addView(tab,lp);
        final float[] start={0f,0f};final boolean[] moved={false};
        tab.setOnTouchListener((v,event)->{
            if(event.getAction()==android.view.MotionEvent.ACTION_DOWN){start[0]=event.getRawX();start[1]=event.getRawY();moved[0]=false;return true;}
            if(event.getAction()==android.view.MotionEvent.ACTION_MOVE){
                if(Math.abs(event.getRawX()-start[0])>dp(7)||Math.abs(event.getRawY()-start[1])>dp(7))moved[0]=true;
                return true;
            }
            if(event.getAction()==android.view.MotionEvent.ACTION_UP){
                float dx=event.getRawX()-start[0];
                if(!moved[0]||dx < -dp(18)){CadenceUiSounds.play(this,"select");show("focus_allowed_apps");}
                else if(dx>dp(24)){CadenceUiSounds.play(this,"select");show("focus_allowed_apps");}
                return true;
            }
            return true;
        });
        tab.setOnClickListener(v->show("focus_allowed_apps"));
        tab.setContentDescription("Swipe left or tap to open allowed apps");
    }

    private void renderFocusAllowedAppsPage(){
        CadenceDevicePolicy.enterFocusRestrictions(this);
        content.setPadding(dp(20),dp(18),dp(20),dp(24));
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
        TextView back=txt("‹",32,0xffe7d7f5,true);back.setGravity(Gravity.CENTER);
        top.addView(back,new LinearLayout.LayoutParams(dp(42),dp(46)));
        back.setOnClickListener(v->{CadenceUiSounds.play(this,"page");show("active_focus");});
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);
        TextView title=txt("Allowed apps",22,WHITE,true);
        TextView subtitle=txt("OPEN AN APP · FOCUS STAYS ACTIVE",8,0xffb9a9ca,true);
        heading.addView(title,new LinearLayout.LayoutParams(-1,dp(29)));
        heading.addView(subtitle,new LinearLayout.LayoutParams(-1,dp(18)));
        LinearLayout.LayoutParams hp=new LinearLayout.LayoutParams(0,-2,1f);hp.leftMargin=dp(8);top.addView(heading,hp);
        content.addView(top,new LinearLayout.LayoutParams(-1,dp(54)));
        View line=new View(this);line.setBackgroundColor(0x554e405f);
        LinearLayout.LayoutParams lineLp=new LinearLayout.LayoutParams(-1,dp(1));lineLp.topMargin=dp(12);lineLp.bottomMargin=dp(12);content.addView(line,lineLp);
        TextView note=txt("These apps are not blocked by this Focus session. Opening one will not end your session.",10,0xffb9b0c4,false);
        note.setPadding(dp(2),0,dp(2),dp(12));content.addView(note,new LinearLayout.LayoutParams(-1,-2));

        android.widget.ScrollView scroll=new android.widget.ScrollView(this);
        scroll.setFillViewport(false);scroll.setVerticalScrollBarEnabled(false);
        android.widget.GridLayout grid=new android.widget.GridLayout(this);grid.setColumnCount(3);
        android.content.pm.PackageManager pm=getPackageManager();
        java.util.Set<String> blocked=CadenceEnforcement.focusSelectedPackages(this);
        java.util.ArrayList<android.content.pm.ApplicationInfo> apps=new java.util.ArrayList<>();
        for(android.content.pm.ApplicationInfo info:pm.getInstalledApplications(0)){
            if(info.packageName.equals(getPackageName())||blocked.contains(info.packageName))continue;
            if(pm.getLaunchIntentForPackage(info.packageName)==null)continue;
            apps.add(info);
        }
        java.util.Collections.sort(apps,(x,y)->pm.getApplicationLabel(x).toString().compareToIgnoreCase(pm.getApplicationLabel(y).toString()));
        if(apps.isEmpty()){
            TextView empty=txt("No launchable apps are available in this session.",11,0xffb9b0c4,false);
            empty.setGravity(Gravity.CENTER);grid.addView(empty,new android.widget.GridLayout.LayoutParams());
        }else{
            for(android.content.pm.ApplicationInfo info:apps){
                String packageName=info.packageName;
                LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);tile.setGravity(Gravity.CENTER);
                tile.setPadding(dp(5),dp(10),dp(5),dp(9));
                android.graphics.drawable.GradientDrawable tileBg=new android.graphics.drawable.GradientDrawable();
                tileBg.setColor(0x991a1721);tileBg.setCornerRadius(dp(15));tileBg.setStroke(dp(1),0x334d3c60);
                tile.setBackground(tileBg);
                android.widget.ImageView appIcon=new android.widget.ImageView(this);
                appIcon.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
                appIcon.setPadding(dp(3),dp(3),dp(3),dp(3));
                try{appIcon.setImageDrawable(pm.getApplicationIcon(info));}
                catch(Exception ignored){appIcon.setImageResource(android.R.drawable.sym_def_app_icon);}
                tile.addView(appIcon,new LinearLayout.LayoutParams(dp(42),dp(42)));
                TextView name=txt(pm.getApplicationLabel(info).toString(),9,0xffeee8f5,true);
                name.setGravity(Gravity.CENTER);name.setSingleLine(true);name.setEllipsize(android.text.TextUtils.TruncateAt.END);
                LinearLayout.LayoutParams np=new LinearLayout.LayoutParams(-1,dp(27));np.topMargin=dp(5);tile.addView(name,np);
                tile.setOnClickListener(v->{
                    android.content.Intent launch=pm.getLaunchIntentForPackage(packageName);
                    if(launch!=null)try{startActivity(launch);}catch(Exception ex){android.util.Log.w("CadenceFocus","Allowed app launch failed: "+packageName,ex);}
                });
                android.widget.GridLayout.LayoutParams cell=new android.widget.GridLayout.LayoutParams();
                cell.width=0;cell.height=dp(96);cell.columnSpec=android.widget.GridLayout.spec(android.widget.GridLayout.UNDEFINED,1f);
                cell.setMargins(dp(4),dp(4),dp(4),dp(4));grid.addView(tile,cell);
            }
        }
        scroll.addView(grid,new android.widget.ScrollView.LayoutParams(-1,-2));
        content.addView(scroll,new LinearLayout.LayoutParams(-1,0,1f));
        TextView footer=txt("‹  BACK TO FOCUS SESSION",9,0xffc7a9e9,true);footer.setGravity(Gravity.CENTER);
        footer.setPadding(0,dp(13),0,dp(7));footer.setOnClickListener(v->show("active_focus"));
        content.addView(footer,new LinearLayout.LayoutParams(-1,dp(38)));
    }
'''
    anchor="    private void renderActiveFocus()"
    if anchor not in a: raise SystemExit("renderActiveFocus method anchor missing")
    a=a.replace(anchor,methods+"\n"+anchor,1)

# Keep the active Focus screen clean: remove the old drawer method if present.
if "private void addFocusAllowedAppsSlider()" in a:
    sig="private void addFocusAllowedAppsSlider()"
    x,y=method_span(a,sig)
    # Remove preceding indentation/newline only.
    x=max(0,a.rfind("\n",0,x))
    a=a[:x]+a[y:]

ACT.write_text(a,encoding="utf-8")

# Make the overlay use the exact launcher resource, inset safely, with a Cadence-native surface.
s=SVC.read_text(encoding="utf-8")
if "private void updateYoutubeProductiveButton()" not in s: raise SystemExit("floating toggle method missing")
method=r'''    private void updateYoutubeProductiveButton(){
        if(!YOUTUBE.equals(foregroundPackage)){
            if(handler!=null&&youtubeTogglePeekRunnable!=null)handler.removeCallbacks(youtubeTogglePeekRunnable);
            removeYoutubeProductiveButton();removeYoutubeControls();youtubeToggleHidden=false;youtubeTogglePeeked=false;return;
        }
        if(youtubeToggleHidden)return;
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        boolean active=CadenceEnforcement.youtubeProductiveActive(this);
        if(youtubeProductiveButton instanceof android.widget.FrameLayout&&youtubeProductiveButton.getParent()!=null){
            android.widget.FrameLayout existing=(android.widget.FrameLayout)youtubeProductiveButton;
            android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable();
            surface.setColor(0xf51b1724);surface.setCornerRadius(dp(14));
            surface.setStroke(dp(1),active?0xffb58ae4:0xff655873);existing.setBackground(surface);
            existing.setContentDescription(active?"Cadence Productive Mode on. Tap for settings.":"Cadence Productive Mode off. Tap for settings.");
            return;
        }
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable();
        surface.setColor(0xf51b1724);surface.setCornerRadius(dp(14));
        surface.setStroke(dp(1),active?0xffb58ae4:0xff655873);
        frame.setBackground(surface);frame.setElevation(dp(8));frame.setClickable(true);
        android.widget.ImageView icon=new android.widget.ImageView(this);
        icon.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        icon.setAdjustViewBounds(true);icon.setPadding(dp(3),dp(3),dp(3),dp(3));
        try{icon.setImageResource(R.mipmap.cadence_launcher);}
        catch(Exception ex){icon.setImageDrawable(getPackageManager().getApplicationIcon(getApplicationInfo()));}
        android.widget.FrameLayout.LayoutParams ip=new android.widget.FrameLayout.LayoutParams(dp(32),dp(32),Gravity.CENTER);
        frame.addView(icon,ip);
        android.view.View indicator=new android.view.View(this);
        android.graphics.drawable.GradientDrawable dot=new android.graphics.drawable.GradientDrawable();
        dot.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        dot.setColor(active?0xffc49af0:0xff81758d);dot.setStroke(dp(1),0xff1b1724);
        indicator.setBackground(dot);
        android.widget.FrameLayout.LayoutParams dpLp=new android.widget.FrameLayout.LayoutParams(dp(7),dp(7),Gravity.RIGHT|Gravity.BOTTOM);
        dpLp.rightMargin=dp(5);dpLp.bottomMargin=dp(5);frame.addView(indicator,dpLp);
        frame.setContentDescription("Cadence YouTube controls");
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            dp(44),dp(44),WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE|WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.TOP|Gravity.LEFT;lp.x=dp(14);lp.y=dp(110);
        youtubeToggleRestX=lp.x;youtubeToggleRestY=lp.y;
        final boolean[] dragged={false};final float[] down={0f,0f};final int[] start={0,0};final boolean[] restored={false};
        frame.setOnTouchListener((view,event)->{
            switch(event.getAction()){
                case android.view.MotionEvent.ACTION_DOWN:
                    if(handler!=null&&youtubeTogglePeekRunnable!=null)handler.removeCallbacks(youtubeTogglePeekRunnable);
                    restored[0]=youtubeTogglePeeked;
                    if(youtubeTogglePeeked){lp.x=youtubeToggleRestX;lp.y=youtubeToggleRestY;youtubeTogglePeeked=false;frame.setAlpha(1f);try{wm.updateViewLayout(frame,lp);}catch(Exception ignored){}}
                    down[0]=event.getRawX();down[1]=event.getRawY();start[0]=lp.x;start[1]=lp.y;dragged[0]=false;return true;
                case android.view.MotionEvent.ACTION_MOVE:{
                    int dx=(int)(event.getRawX()-down[0]),dy=(int)(event.getRawY()-down[1]);
                    if(Math.abs(dx)>dp(5)||Math.abs(dy)>dp(5))dragged[0]=true;
                    if(dragged[0]){
                        int maxX=Math.max(0,getResources().getDisplayMetrics().widthPixels-dp(44));
                        int maxY=Math.max(0,getResources().getDisplayMetrics().heightPixels-dp(44));
                        lp.x=Math.max(0,Math.min(maxX,start[0]+dx));lp.y=Math.max(0,Math.min(maxY,start[1]+dy));
                        youtubeToggleRestX=lp.x;youtubeToggleRestY=lp.y;try{wm.updateViewLayout(frame,lp);}catch(Exception ignored){}
                    }return true;
                }
                case android.view.MotionEvent.ACTION_UP:
                    if(!restored[0]&&!dragged[0])showYoutubeControls();
                    scheduleYoutubeTogglePeek(frame,lp);return true;
            }return true;
        });
        try{wm.addView(frame,lp);youtubeProductiveButton=frame;youtubeToggleParams=lp;scheduleYoutubeTogglePeek(frame,lp);}
        catch(Exception ex){android.util.Log.e("CadenceYouTube","Could not attach Cadence icon",ex);youtubeProductiveButton=null;youtubeToggleParams=null;}
    }'''
s=replace_method(s,"private void updateYoutubeProductiveButton()",method)
SVC.write_text(s,encoding="utf-8")

# Version is assigned centrally by the workflow.
assert 'focus_allowed_apps' in a and 'renderFocusAllowedAppsPage()' in a
assert 'addFocusAllowedAppsEdgeHandle(root)' in a
assert 'addFocusAllowedAppsSlider();' not in a
assert 'R.mipmap.cadence_launcher' in s and 'dp(44),dp(44)' in s
assert 'postDelayed(youtubeTogglePeekRunnable,4000L)' in s
print("PASS: dedicated Focus allowed-apps page + edge swipe handle; uncropped app resource in compact Cadence-styled YouTube toggle.")
