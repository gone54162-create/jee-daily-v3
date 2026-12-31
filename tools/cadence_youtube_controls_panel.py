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
            if ch=="\n": line=False
        elif block:
            if ch=="*" and nxt=="/": block=False; i+=1
        elif quote:
            if esc: esc=False
            elif ch=="\\": esc=True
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
                android.view.View child=panel.getChildAt(i+3);
                if(child instanceof android.widget.Switch)child.setEnabled(enabled);
            }
            for(int i=0;i<3;i++){
                android.view.View child=panel.getChildAt(i+3);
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


# Runtime enforcement for the three independent YouTube surfaces.
# Recommendation cards are covered with touch-blocking accessibility overlays;
# the navigation drawer is dismissed only when its own switch is enabled.
if "youtubeRecommendationMasks" not in s:
    marker="private android.view.View youtubeControlsOverlay;"
    if marker not in s: raise SystemExit("recommendation overlay field anchor missing")
    s=s.replace(marker,marker+"""
    private final java.util.ArrayList<android.view.View> youtubeRecommendationMasks=new java.util.ArrayList<>();
    private long lastYoutubeRecommendationMaskAt=0L;""",1)


if "private void clearYoutubeRecommendationMasks()" not in s:
    runtime_helpers=r'''
    private void clearYoutubeRecommendationMasks(){
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        for(android.view.View mask:new java.util.ArrayList<>(youtubeRecommendationMasks)){
            try{if(wm!=null)wm.removeView(mask);}catch(Exception ignored){}
        }
        youtubeRecommendationMasks.clear();
    }
    private void refreshYoutubeRecommendationMasks(){
        if(!youtubeControl("block_recommendations")){
            clearYoutubeRecommendationMasks();return;
        }
        if(!YOUTUBE.equals(foregroundPackage)||wm==null)return;
        long now=System.currentTimeMillis();
        if(now-lastYoutubeRecommendationMaskAt<180L&&!youtubeRecommendationMasks.isEmpty())return;
        lastYoutubeRecommendationMaskAt=now;
        clearYoutubeRecommendationMasks();
        AccessibilityNodeInfo root=null;
        try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return;
        java.util.ArrayDeque<AccessibilityNodeInfo> queue=new java.util.ArrayDeque<>();
        queue.add(root);int visited=0,masked=0;
        while(!queue.isEmpty()&&visited++<1800&&masked<24){
            AccessibilityNodeInfo node=queue.removeFirst();
            try{
                if(!node.isVisibleToUser())continue;
                String rawId=node.getViewIdResourceName();
                String id=rawId==null?"":rawId.toLowerCase(java.util.Locale.ROOT);
                boolean recommendation=id.contains("compact_video_renderer")||
                    id.contains("rich_item_renderer")||id.contains("reel_item_renderer")||
                    id.contains("recommendation")||id.contains("related_video")||
                    id.endsWith(":id/video_renderer");
                if(recommendation){
                    android.graphics.Rect bounds=new android.graphics.Rect();
                    node.getBoundsInScreen(bounds);
                    int width=bounds.width(),height=bounds.height();
                    if(width>=dp(150)&&height>=dp(55)&&bounds.top>=dp(24)){
                        TextView cover=new TextView(this);
                        cover.setText("RECOMMENDATIONS BLOCKED");
                        cover.setTextColor(0xffe5d3f7);cover.setTextSize(9);
                        cover.setTypeface(null,android.graphics.Typeface.BOLD);
                        cover.setGravity(Gravity.CENTER);
                        cover.setBackground(productiveRecommendationMaskBackground());
                        cover.setClickable(true);cover.setFocusable(false);
                        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
                            width,height,WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE|
                            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                            PixelFormat.TRANSLUCENT);
                        lp.gravity=Gravity.TOP|Gravity.LEFT;lp.x=bounds.left;lp.y=bounds.top;
                        try{wm.addView(cover,lp);youtubeRecommendationMasks.add(cover);masked++;}
                        catch(Exception ex){android.util.Log.w("CadenceYouTube","Could not mask recommendation",ex);}
                        continue;
                    }
                }
                for(int i=0;i<node.getChildCount();i++){
                    AccessibilityNodeInfo child=node.getChild(i);
                    if(child!=null)queue.addLast(child);
                }
            }catch(Exception ignored){}
        }
    }
    private android.graphics.drawable.GradientDrawable productiveRecommendationMaskBackground(){
        android.graphics.drawable.GradientDrawable bg=new android.graphics.drawable.GradientDrawable();
        bg.setColor(0xf51b1722);bg.setCornerRadius(dp(13));
        bg.setStroke(dp(1),0xff76558f);return bg;
    }
    private String currentYoutubeChannelId(){
        AccessibilityNodeInfo root=null;
        try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return "";
        java.util.ArrayDeque<AccessibilityNodeInfo> queue=new java.util.ArrayDeque<>();
        queue.add(root);int visited=0;
        java.util.regex.Pattern pattern=java.util.regex.Pattern.compile("UC[A-Za-z0-9_-]{22}");
        while(!queue.isEmpty()&&visited++<1600){
            AccessibilityNodeInfo node=queue.removeFirst();
            try{
                CharSequence text=node.getText(),description=node.getContentDescription();
                String combined=(text==null?"":text.toString())+" "+(description==null?"":description.toString());
                java.util.regex.Matcher matcher=pattern.matcher(combined);
                if(matcher.find())return matcher.group();
                for(int i=0;i<node.getChildCount();i++){
                    AccessibilityNodeInfo child=node.getChild(i);
                    if(child!=null)queue.addLast(child);
                }
            }catch(Exception ignored){}
        }
        return "";
    }
'''
    anchor="    private void updateYoutubeProductiveButton()"
    s=s.replace(anchor,runtime_helpers+"\n"+anchor,1)

creator_helper=r'''    private String currentYoutubeCreatorIdentity(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return "";
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);
        java.util.regex.Pattern channelId=java.util.regex.Pattern.compile("UC[A-Za-z0-9_-]{22}");
        int seen=0;
        while(!q.isEmpty()&&seen++<1800){
            AccessibilityNodeInfo n=q.removeFirst();
            try{
                if(!n.isVisibleToUser())continue;
                String rid=n.getViewIdResourceName();rid=rid==null?"":rid.toLowerCase(java.util.Locale.ROOT);
                CharSequence tx=n.getText(),cd=n.getContentDescription();
                String text=tx==null?"":tx.toString().trim(),desc=cd==null?"":cd.toString().trim();
                boolean creatorNode=rid.contains("video_owner")||rid.contains("channel_name")||
                    rid.contains("owner_name")||rid.contains("author_name")||rid.contains("creator_name")||
                    rid.contains("channel_avatar")||desc.toLowerCase(java.util.Locale.ROOT).contains("go to channel");
                if(creatorNode){
                    String value=!text.isEmpty()?text:desc;
                    java.util.regex.Matcher m=channelId.matcher(value);
                    if(m.find())return "id:"+m.group();
                    String lower=value.toLowerCase(java.util.Locale.ROOT);
                    int go=lower.lastIndexOf("go to channel");
                    if(go>=0)value=value.substring(go+"go to channel".length()).trim();
                    value=value.replaceAll("(?i)\\b(channel|verified|subscribe|subscribed)\\b"," ").trim();
                    if(!value.isEmpty()&&value.length()<100)return "label:"+value;
                }
                for(int i=0;i<n.getChildCount();i++){AccessibilityNodeInfo child=n.getChild(i);if(child!=null)q.addLast(child);}
            }catch(Exception ignored){}
        }
        return "";
    }
'''
if "private String currentYoutubeCreatorIdentity()" not in s:
    anchor="    private void updateYoutubeProductiveButton()"
    s=s.replace(anchor,creator_helper+"\n"+anchor,1)


# Use canonical channel IDs whenever YouTube exposes one; only fall back to the
# existing exact handle/title comparison when the accessibility tree has no ID.
if "String identity=currentYoutubeCreatorIdentity();" not in s:
    approved=r'''    private boolean isApprovedYoutubeChannelVisible(){
        if(!YOUTUBE.equals(foregroundPackage))return false;
        java.util.Set<String> allowed=CadenceEnforcement.youtubeProductiveChannels(this);
        if(allowed.isEmpty())return false;
        String identity=currentYoutubeCreatorIdentity();
        if(identity.isEmpty())return false;
        org.json.JSONObject metadata;
        try{metadata=new org.json.JSONObject(getSharedPreferences("youtube_productive_channel_meta_v1",MODE_PRIVATE).getString("items","{}"));}
        catch(Exception ex){metadata=new org.json.JSONObject();}
        if(identity.startsWith("id:")){
            String live=identity.substring(3);
            for(String key:allowed){org.json.JSONObject item=metadata.optJSONObject(key);if(item!=null&&live.equals(item.optString("channelId","")))return true;}
            return false;
        }
        String label=identity.substring(6).trim();
        String normalizedLabel=CadenceEnforcement.normalizeYoutubeChannel(label);
        for(String key:allowed){
            if(key==null||key.trim().isEmpty())continue;
            org.json.JSONObject item=metadata.optJSONObject(key);
            String title=item==null?"":item.optString("title","").trim();
            String url=item==null?"":item.optString("url","").trim();
            String normalizedKey=CadenceEnforcement.normalizeYoutubeChannel(key);
            String normalizedTitle=CadenceEnforcement.normalizeYoutubeChannel(title);
            String normalizedUrl=CadenceEnforcement.normalizeYoutubeChannel(url);
            if(label.equalsIgnoreCase(title)||(!normalizedLabel.isEmpty()&&normalizedLabel.equalsIgnoreCase(normalizedTitle)))return true;
            if(!normalizedLabel.isEmpty()&&normalizedLabel.equalsIgnoreCase(normalizedKey))return true;
            if(!normalizedLabel.isEmpty()&&normalizedLabel.equalsIgnoreCase(normalizedUrl))return true;
            String handle=key;int at=handle.lastIndexOf('@');if(at>=0)handle=handle.substring(at);
            if(label.startsWith("@")&&label.equalsIgnoreCase(handle))return true;
            if(!url.isEmpty()){int ua=url.lastIndexOf('@');String urlHandle=ua>=0?url.substring(ua):"";if(label.startsWith("@")&&!urlHandle.isEmpty()&&label.equalsIgnoreCase(urlHandle))return true;}
        }
        return false;
    }'''
    s=replace_method(s,"private boolean isApprovedYoutubeChannelVisible()",approved)

# Make turning Productive Mode OFF clear every sub-mode. Turning it ON does not
# erase preferences; OFF already cleared them, and each switch remains independent.
master=r'''    private void setYoutubeMaster(boolean enabled){
        android.content.SharedPreferences.Editor edit=youtubeModePrefs().edit()
            .putBoolean("master_enabled",enabled);
        if(!enabled){
            edit.putBoolean("block_recommendations",false)
                .putBoolean("block_sidebars",false)
                .putBoolean("block_homepage",false);
            clearYoutubeRecommendationMasks();
        }
        edit.apply();
        CadenceEnforcement.setYoutubeProductiveActive(this,enabled);
        updateYoutubeProductiveButton();
    }'''
s=replace_method(s,"private void setYoutubeMaster(boolean enabled)",master)

old=r'''            for(int i=0;i<3;i++){
                android.view.View child=panel.getChildAt(i+3);
                if(child instanceof android.widget.Switch)child.setEnabled(enabled);
            }
            for(int i=0;i<3;i++){
                android.view.View child=panel.getChildAt(i+3);
                if(child instanceof android.widget.Switch)((android.widget.Switch)child).setChecked(false);
            }'''
new=r'''            String[] keys={"block_recommendations","block_sidebars","block_homepage"};
            for(int i=0;i<3;i++){
                android.view.View child=panel.getChildAt(i+3);
                if(child instanceof android.widget.Switch){
                    android.widget.Switch sub=(android.widget.Switch)child;
                    sub.setEnabled(enabled);
                    sub.setChecked(enabled&&youtubeModePrefs().getBoolean(keys[i],false));
                }
            }'''
if old in s:s=s.replace(old,new,1)
else: raise SystemExit("master switch child handler not found")

# Replace evaluator with independent surface enforcement while preserving Shorts,
# approved-channel playback and unapproved-watch handling.
evaluate=r'''    private void evaluate(String pkg){
        if(pkg==null||pkg.isEmpty())return;
        if(YOUTUBE.equals(pkg)){
            boolean productive=CadenceEnforcement.youtubeProductiveActive(this);
            if(!productive){
                clearYoutubeRecommendationMasks();
                clearYoutubeWatchPending();
                removeYoutubePrompt();
                String normal=CadenceEnforcement.productiveBlockingReason(this,pkg,false,false);
                if(normal!=null)launchBlock(pkg,normal);
                else{lastBlockedPackage="";lastBlockedReason="";}
                return;
            }
            removeYoutubePrompt();
            if(youtubeControl("block_sidebars")&&isYoutubeNavigationDrawerOpen()){
                clearYoutubeRecommendationMasks();
                clearYoutubeWatchPending();
                performGlobalAction(GLOBAL_ACTION_BACK);
                lastBlockedPackage="";lastBlockedReason="";
                return;
            }
            if(isYoutubeHomeSelected()&&youtubeControl("block_homepage")){
                clearYoutubeRecommendationMasks();
                clearYoutubeWatchPending();
                openYoutubeSearch();return;
            }
            refreshYoutubeRecommendationMasks();
            boolean shorts=isShortsPlayerVisible();
            if(shorts){
                clearYoutubeWatchPending();
                String shortsReason=CadenceEnforcement.productiveBlockingReason(this,pkg,true,false);
                if(shortsReason!=null)launchBlock(pkg,shortsReason);
                return;
            }
            if(isYoutubeWatchPage()){
                boolean approved=isApprovedYoutubeChannelVisible();
                if(!shouldBlockUnapprovedYoutubeWatch(approved)){
                    lastBlockedPackage="";lastBlockedReason="";
                    return;
                }
                String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,false,approved);
                if(reason!=null)launchBlock(pkg,reason);
                else{lastBlockedPackage="";lastBlockedReason="";}
                return;
            }
            clearYoutubeWatchPending();
            lastBlockedPackage="";lastBlockedReason="";
            return;
        }
        if(!pkg.equals(foregroundPackage))return;
        clearYoutubeRecommendationMasks();
        String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,false,false);
        if(reason==null){lastBlockedPackage="";lastBlockedReason="";return;}
        launchBlock(pkg,reason);
    }'''
s=replace_method(s,"private void evaluate(String pkg)",evaluate)

# Clear recommendation overlays when the service is destroyed or YouTube is left.
s=s.replace("removeYoutubeProductiveButton();removeYoutubePrompt();removeYoutubeControls();super.onDestroy();",
            "removeYoutubeProductiveButton();removeYoutubePrompt();removeYoutubeControls();clearYoutubeRecommendationMasks();super.onDestroy();",1)
s=s.replace("removeYoutubeProductiveButton();removeYoutubePrompt();removeYoutubeControls();",
            "removeYoutubeProductiveButton();removeYoutubePrompt();removeYoutubeControls();clearYoutubeRecommendationMasks();",1)

# Centralize the main app-page master switch through the same preference contract.
A=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
a=A.read_text()
if "private void setYoutubeProductiveMasterFromActivity(boolean enabled)" not in a:
    activity_helper=r'''    private void setYoutubeProductiveMasterFromActivity(boolean enabled){
        android.content.SharedPreferences.Editor edit=getSharedPreferences("youtube_productive_controls_v1",0)
            .edit().putBoolean("master_enabled",enabled);
        if(!enabled){
            edit.putBoolean("block_recommendations",false)
                .putBoolean("block_sidebars",false)
                .putBoolean("block_homepage",false);
        }
        edit.apply();
        CadenceEnforcement.setYoutubeProductiveActive(this,enabled);
    }
'''
    anchor="    private void renderYoutubeProductive()"
    if anchor not in a: raise SystemExit("Activity Productive Mode insertion anchor missing")
    a=a.replace(anchor,activity_helper+"\n"+anchor,1)
a=a.replace("CadenceEnforcement.setYoutubeProductiveActive(this,enabled);",
            "setYoutubeProductiveMasterFromActivity(enabled);",1 if "private void setYoutubeProductiveMasterFromActivity" not in a else 0)
# The first occurrence above is in helper if inserted, so target the listener specifically.
if "modeSwitch.setOnCheckedChangeListener((button,enabled)->{" in a:
    start=a.index("modeSwitch.setOnCheckedChangeListener((button,enabled)->{")
    end=a.index("});",start)
    block=a[start:end]
    block=block.replace("CadenceEnforcement.setYoutubeProductiveActive(this,enabled);",
                        "setYoutubeProductiveMasterFromActivity(enabled);")
    a=a[:start]+block+a[end:]
A.write_text(a)

S.write_text(s)

S.write_text(s)

# Bump version safely from the current source value.
g=Path("app/build.gradle")
gs=g.read_text()
m=re.search(r"versionCode\s+(\d+)",gs)
if not m: raise SystemExit("Gradle versionCode missing")
version_number=int(m.group(1))+1
gs=gs[:m.start()]+f"versionCode {version_number}"+gs[m.end():]
gs=re.sub(r"versionName.*","versionName '1.%02d'"%(version_number%100),gs,count=1)
g.write_text(gs)

assert "showYoutubeControls()" in S.read_text()
assert 'block_recommendations' in S.read_text()
assert 'block_sidebars' in S.read_text()
assert 'block_homepage' in S.read_text()
assert 'setYoutubeMaster(enabled)' in S.read_text()
print("PASS: YouTube master/sub-mode control panel, dependency locking, persisted settings, and conditional homepage control applied.")
