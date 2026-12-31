from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
SERVICE=ROOT/"CadenceAccessibilityService.java"
ENFORCEMENT=ROOT/"CadenceEnforcement.java"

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

s=SERVICE.read_text(encoding="utf-8")
e=ENFORCEMENT.read_text(encoding="utf-8")

# The channel identity reader must be the source of truth, not arbitrary UC-like
# strings elsewhere in YouTube's accessibility tree.
if "private String currentYoutubeCreatorIdentity()" not in s:
    raise SystemExit("creator identity reader missing; refusing to install an unreliable prompt")

watch_method=r'''    private boolean isYoutubeWatchPage(){
        if(!YOUTUBE.equals(foregroundPackage))return false;
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return false;
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);
        boolean player=false,subscribe=false,share=false,owner=false,views=false,playControl=false;
        int seen=0;
        while(!q.isEmpty()&&seen++<1800){
            AccessibilityNodeInfo node=q.removeFirst();
            try{
                if(!node.isVisibleToUser())continue;
                String rawId=node.getViewIdResourceName();
                String rid=rawId==null?"":rawId.toLowerCase(java.util.Locale.ROOT);
                if(rid.contains("watch_player")||rid.contains("watch_page")||
                   rid.contains("video_player")||rid.contains("watch_metadata")||
                   rid.contains("player_container")||rid.contains("player_view")||
                   rid.contains("video_details")||rid.contains("watch_fragment"))player=true;
                if(rid.contains("video_owner")||rid.contains("owner_name")||
                   rid.contains("author_name")||rid.contains("creator_name")||
                   rid.contains("channel_name")||rid.contains("channel_title"))owner=true;
                CharSequence tx=node.getText(),cd=node.getContentDescription();
                String label=((tx==null?"":tx.toString())+" "+(cd==null?"":cd.toString())).trim().toLowerCase(java.util.Locale.ROOT);
                if(label.equals("subscribe")||label.equals("subscribed")||label.contains("subscribe to"))subscribe=true;
                if(label.equals("share")||label.startsWith("share "))share=true;
                if(label.contains(" views")||label.endsWith(" views")||label.contains("viewers"))views=true;
                if(label.equals("pause")||label.startsWith("pause ")||label.equals("play")||label.startsWith("play video"))playControl=true;
                for(int i=0;i<node.getChildCount();i++){AccessibilityNodeInfo child=node.getChild(i);if(child!=null)q.addLast(child);}
            }catch(Exception ignored){}
        }
        return player||(subscribe&&share&&(owner||views||playControl));
    }'''
if "private boolean isYoutubeWatchPage()" in s:
    s=replace_method(s,"private boolean isYoutubeWatchPage()",watch_method)
else:
    s=s.replace("    private void evaluate(String pkg)",watch_method+"\n    private void evaluate(String pkg)",1)

creator_method=r'''    private String currentYoutubeCreatorIdentity(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return "";
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);
        java.util.regex.Pattern channelId=java.util.regex.Pattern.compile("UC[A-Za-z0-9_-]{22}");
        int seen=0;
        while(!q.isEmpty()&&seen++<2000){
            AccessibilityNodeInfo node=q.removeFirst();
            try{
                if(!node.isVisibleToUser())continue;
                String rawId=node.getViewIdResourceName();
                String rid=rawId==null?"":rawId.toLowerCase(java.util.Locale.ROOT);
                CharSequence tx=node.getText(),cd=node.getContentDescription();
                String text=tx==null?"":tx.toString().trim();
                String desc=cd==null?"":cd.toString().trim();
                boolean creatorNode=rid.contains("video_owner")||rid.contains("owner_name")||
                    rid.contains("author_name")||rid.contains("creator_name")||
                    rid.contains("channel_name")||rid.contains("channel_title")||
                    rid.contains("channel_header")||rid.contains("video_author");
                String value=creatorNode?(!text.isEmpty()?text:desc):"";
                if(creatorNode){
                    java.util.regex.Matcher m=channelId.matcher(text+" "+desc);
                    if(m.find())return "id:"+m.group();
                    String lower=value.toLowerCase(java.util.Locale.ROOT);
                    if(lower.startsWith("go to channel"))value=value.substring("go to channel".length()).trim();
                    value=value.replaceAll("(?i)\\b(channel|verified|subscribe|subscribed|button)\\b"," ").trim();
                    if(!value.isEmpty()&&value.length()<100)return "label:"+value;
                }
                for(int i=0;i<node.getChildCount();i++){AccessibilityNodeInfo child=node.getChild(i);if(child!=null)q.addLast(child);}
            }catch(Exception ignored){}
        }
        return "";
    }'''
s=replace_method(s,"private String currentYoutubeCreatorIdentity()",creator_method)

fields="""    private android.view.View shreyaGuardOverlay;
    private String shreyaGuardKind="";
    private String shreyaPendingYoutubeIdentity="";
    private long shreyaLastRouteAt=0L;
    private long shreyaIdentityWaitSince=0L;
"""
if "private android.view.View shreyaGuardOverlay;" not in s:
    anchor="private android.view.View youtubePromptOverlay;"
    if anchor not in s: raise SystemExit("YouTube prompt state anchor missing")
    s=s.replace(anchor,anchor+"\n"+fields,1)

helpers=r'''    private void removeShreyaGuardOverlay(){
        if(shreyaGuardOverlay!=null&&wm!=null){
            try{wm.removeView(shreyaGuardOverlay);}catch(Exception ignored){}
        }
        shreyaGuardOverlay=null;shreyaGuardKind="";
    }

    private void routeFromYoutubeRestriction(){
        if(youtubeControl("block_homepage"))openYoutubeSearch();
        else performGlobalAction(GLOBAL_ACTION_HOME);
    }

    private void showShreyaNotice(String kind,String headingText,String detailText,boolean youtubeFallback){
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        if(shreyaGuardOverlay!=null&&kind.equals(shreyaGuardKind)){
            long now=System.currentTimeMillis();
            if(now-shreyaLastRouteAt>900L){
                shreyaLastRouteAt=now;
                handler.postDelayed(()->{
                    if(!kind.equals(shreyaGuardKind))return;
                    if(youtubeFallback)routeFromYoutubeRestriction();
                    else performGlobalAction(GLOBAL_ACTION_HOME);
                    handler.postDelayed(()->{if(kind.equals(shreyaGuardKind))removeShreyaGuardOverlay();},1500L);
                },420L);
            }
            return;
        }
        removeShreyaGuardOverlay();
        LinearLayout panel=new LinearLayout(this);
        panel.setOrientation(LinearLayout.HORIZONTAL);
        panel.setGravity(Gravity.CENTER_VERTICAL);
        panel.setPadding(dp(14),dp(13),dp(16),dp(13));
        GradientDrawable background=new GradientDrawable();
        background.setColor(0xf51a1522);background.setCornerRadius(dp(20));
        background.setStroke(dp(1),0xffa27ac9);
        panel.setBackground(background);panel.setElevation(dp(20));panel.setClickable(true);
        android.widget.ImageView mascot=new android.widget.ImageView(this);
        mascot.setImageResource(R.drawable.shreya_pose_0);
        mascot.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        panel.addView(mascot,new LinearLayout.LayoutParams(dp(76),dp(82)));
        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);
        TextView brand=new TextView(this);brand.setText("SHREYA  ·  CADENCE");
        brand.setTextColor(0xffcaa8f0);brand.setTextSize(9);
        brand.setTypeface(null,android.graphics.Typeface.BOLD);
        copy.addView(brand);
        TextView heading=new TextView(this);heading.setText(headingText);
        heading.setTextColor(0xfff8f2ff);heading.setTextSize(15);
        heading.setTypeface(null,android.graphics.Typeface.BOLD);
        LinearLayout.LayoutParams hp=new LinearLayout.LayoutParams(-1,-2);hp.topMargin=dp(4);copy.addView(heading,hp);
        TextView detail=new TextView(this);detail.setText(detailText);
        detail.setTextColor(0xffc9bfd4);detail.setTextSize(11);
        LinearLayout.LayoutParams tp=new LinearLayout.LayoutParams(-1,-2);tp.topMargin=dp(4);copy.addView(detail,tp);
        panel.addView(copy,new LinearLayout.LayoutParams(0,-2,1f));
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            Math.min(getResources().getDisplayMetrics().widthPixels-dp(24),dp(390)),
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE|
            WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
            PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL;lp.y=dp(28);
        try{wm.addView(panel,lp);shreyaGuardOverlay=panel;shreyaGuardKind=kind;}
        catch(Exception ex){android.util.Log.e("CadenceGuard","Could not show Shreya notice",ex);shreyaGuardOverlay=null;shreyaGuardKind="";}
        long now=System.currentTimeMillis();
        if(now-shreyaLastRouteAt>900L){
            shreyaLastRouteAt=now;
            handler.postDelayed(()->{
                if(!kind.equals(shreyaGuardKind))return;
                if(youtubeFallback)routeFromYoutubeRestriction();
                else performGlobalAction(GLOBAL_ACTION_HOME);
                handler.postDelayed(()->{if(kind.equals(shreyaGuardKind))removeShreyaGuardOverlay();},1500L);
            },900L);
            handler.postDelayed(()->{if(kind.equals(shreyaGuardKind))removeShreyaGuardOverlay();},2600L);
        }
    }

    private void pauseYoutubePlaybackForApproval(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return;
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);int seen=0;
        while(!q.isEmpty()&&seen++<900){
            AccessibilityNodeInfo node=q.removeFirst();
            try{
                CharSequence text=node.getText(),desc=node.getContentDescription();
                String label=((text==null?"":text.toString())+" "+(desc==null?"":desc.toString())).toLowerCase(java.util.Locale.ROOT);
                if(label.contains("pause")&&node.isClickable()&&node.performAction(AccessibilityNodeInfo.ACTION_CLICK))return;
                for(int i=0;i<node.getChildCount();i++){AccessibilityNodeInfo child=node.getChild(i);if(child!=null)q.addLast(child);}
            }catch(Exception ignored){}
        }
    }

    private void approvePendingYoutubeCreator(){
        String identity=shreyaPendingYoutubeIdentity;
        if(identity==null||identity.trim().isEmpty())return;
        String channelId=identity.startsWith("id:")?identity.substring(3).trim():"";
        String title=identity.startsWith("label:")?identity.substring(6).trim():"";
        if(title.isEmpty()){
            try{title=currentYoutubeChannelLabel();}catch(Exception ignored){}
        }
        if(title==null)title="";
        String key;
        if(!channelId.isEmpty())key="https://www.youtube.com/channel/"+channelId;
        else key="channel-name:"+CadenceEnforcement.normalizeYoutubeChannel(title);
        if(key.endsWith(":")||key.trim().isEmpty())return;
        java.util.Set<String> allowed=CadenceEnforcement.youtubeProductiveChannels(this);
        allowed.add(key);CadenceEnforcement.saveYoutubeProductiveChannels(this,allowed);
        try{
            android.content.SharedPreferences prefs=getSharedPreferences("youtube_productive_channel_meta_v1",MODE_PRIVATE);
            org.json.JSONObject all=new org.json.JSONObject(prefs.getString("items","{}"));
            org.json.JSONObject item=all.optJSONObject(key);
            if(item==null)item=new org.json.JSONObject();
            item.put("title",title.isEmpty()?key:title);
            item.put("url",key);
            item.put("channelId",channelId);
            all.put(key,item);
            prefs.edit().putString("items",all.toString()).apply();
        }catch(Exception ex){android.util.Log.e("CadenceGuard","Could not save approved channel",ex);}
        shreyaPendingYoutubeIdentity="";
        removeShreyaGuardOverlay();
    }

    private void showShreyaYoutubeApproval(String identity){
        if(identity==null||identity.trim().isEmpty())return;
        if(shreyaGuardOverlay!=null&&"youtube_approval".equals(shreyaGuardKind))return;
        shreyaPendingYoutubeIdentity=identity;
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        pauseYoutubePlaybackForApproval();
        removeShreyaGuardOverlay();
        String creator=identity.startsWith("label:")?identity.substring(6).trim():
            (identity.startsWith("id:")?identity.substring(3).trim():"This creator");
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(17),dp(15),dp(17),dp(14));
        GradientDrawable bg=new GradientDrawable();bg.setColor(0xf51a1522);
        bg.setCornerRadius(dp(21));bg.setStroke(dp(1),0xffa27ac9);
        panel.setBackground(bg);panel.setElevation(dp(22));panel.setClickable(true);
        LinearLayout hero=new LinearLayout(this);hero.setGravity(Gravity.CENTER_VERTICAL);
        android.widget.ImageView mascot=new android.widget.ImageView(this);
        mascot.setImageResource(R.drawable.shreya_pose_2);
        mascot.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        hero.addView(mascot,new LinearLayout.LayoutParams(dp(78),dp(84)));
        LinearLayout words=new LinearLayout(this);words.setOrientation(LinearLayout.VERTICAL);
        TextView brand=new TextView(this);brand.setText("SHREYA  ·  CHANNEL CHECK");
        brand.setTextColor(0xffcaa8f0);brand.setTextSize(9);brand.setTypeface(null,android.graphics.Typeface.BOLD);
        words.addView(brand);
        TextView question=new TextView(this);question.setText("Add this channel to approved channels?");
        question.setTextColor(0xfff8f2ff);question.setTextSize(16);question.setTypeface(null,android.graphics.Typeface.BOLD);
        LinearLayout.LayoutParams qp=new LinearLayout.LayoutParams(-1,-2);qp.topMargin=dp(5);words.addView(question,qp);
        TextView name=new TextView(this);name.setText(creator);name.setTextColor(0xffd2c5df);name.setTextSize(12);
        LinearLayout.LayoutParams np=new LinearLayout.LayoutParams(-1,-2);np.topMargin=dp(4);words.addView(name,np);
        hero.addView(words,new LinearLayout.LayoutParams(0,-2,1f));panel.addView(hero);
        TextView explanation=new TextView(this);
        explanation.setText("Add it to your approved channels to allow its videos in Productive Mode.");
        explanation.setTextColor(0xffbfb4cc);explanation.setTextSize(11);
        LinearLayout.LayoutParams ep=new LinearLayout.LayoutParams(-1,-2);ep.topMargin=dp(8);panel.addView(explanation,ep);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.RIGHT|Gravity.CENTER_VERTICAL);
        Button no=new Button(this);no.setText("NO");no.setAllCaps(false);no.setTextColor(0xffe5d8f3);
        no.setOnClickListener(v->{shreyaPendingYoutubeIdentity="";removeShreyaGuardOverlay();routeFromYoutubeRestriction();});
        Button yes=new Button(this);yes.setText("YES, APPROVE");yes.setAllCaps(false);yes.setTextColor(0xfff6ecff);
        yes.setOnClickListener(v->approvePendingYoutubeCreator());
        actions.addView(no);actions.addView(yes);
        LinearLayout.LayoutParams ap=new LinearLayout.LayoutParams(-1,-2);ap.topMargin=dp(10);panel.addView(actions,ap);
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            Math.min(getResources().getDisplayMetrics().widthPixels-dp(24),dp(390)),
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
            PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.CENTER;lp.y=-dp(20);
        try{wm.addView(panel,lp);shreyaGuardOverlay=panel;shreyaGuardKind="youtube_approval";}
        catch(Exception ex){android.util.Log.e("CadenceGuard","Could not show approval prompt",ex);shreyaGuardOverlay=null;shreyaGuardKind="";}
    }

    private boolean isYoutubeCreatorApprovedWithFallback(String identity){
        if(identity==null||identity.trim().isEmpty())return false;
        java.util.Set<String> allowed=CadenceEnforcement.youtubeProductiveChannels(this);
        if(allowed.isEmpty())return false;
        String liveId=identity.startsWith("id:")?identity.substring(3).trim():"";
        String liveLabel=identity.startsWith("label:")?identity.substring(6).trim():"";
        if(liveLabel.isEmpty()&&!liveId.isEmpty()){
            try{liveLabel=currentYoutubeChannelLabel();}catch(Exception ignored){}
        }
        org.json.JSONObject metadata;
        try{metadata=new org.json.JSONObject(getSharedPreferences("youtube_productive_channel_meta_v1",MODE_PRIVATE).getString("items","{}"));}
        catch(Exception ex){metadata=new org.json.JSONObject();}
        String normalizedLive=CadenceEnforcement.normalizeYoutubeChannel(liveLabel);
        for(String key:allowed){
            org.json.JSONObject item=metadata.optJSONObject(key);
            String savedId=item==null?"":item.optString("channelId","").trim();
            if(!liveId.isEmpty()&&!savedId.isEmpty()&&liveId.equals(savedId))return true;
            if(!liveId.isEmpty()&&!savedId.isEmpty()&&!liveId.equals(savedId))continue;
            String title=item==null?"":item.optString("title","").trim();
            String url=item==null?"":item.optString("url","").trim();
            String normalizedKey=CadenceEnforcement.normalizeYoutubeChannel(key);
            String normalizedTitle=CadenceEnforcement.normalizeYoutubeChannel(title);
            String normalizedUrl=CadenceEnforcement.normalizeYoutubeChannel(url);
            if(!normalizedLive.isEmpty()&&normalizedLive.equalsIgnoreCase(normalizedTitle))return true;
            if(!normalizedLive.isEmpty()&&normalizedLive.equalsIgnoreCase(normalizedKey))return true;
            if(!normalizedLive.isEmpty()&&normalizedLive.equalsIgnoreCase(normalizedUrl))return true;
            if(!liveLabel.isEmpty()&&liveLabel.equalsIgnoreCase(title))return true;
        }
        return false;
    }
'''
anchor="    private void updateYoutubeProductiveButton()"
if "private void showShreyaYoutubeApproval(" not in s:
    if anchor not in s: raise SystemExit("overlay helper insertion anchor missing")
    s=s.replace(anchor,helpers+"\n"+anchor,1)

# Replace whitelist matcher with a safe exact-ID-first, exact-title fallback.
if "private boolean isApprovedYoutubeChannelVisible()" in s:
    approved=r'''    private boolean isApprovedYoutubeChannelVisible(){
        if(!YOUTUBE.equals(foregroundPackage))return false;
        return isYoutubeCreatorApprovedWithFallback(currentYoutubeCreatorIdentity());
    }'''
    s=replace_method(s,"private boolean isApprovedYoutubeChannelVisible()",approved)

# One controller owns all restriction decisions. Daily allowance wins over
# YouTube channel exceptions; Shorts and unknown/unapproved creators cannot pass.
evaluate=r'''    private void evaluate(String pkg){
        if(pkg==null||pkg.isEmpty()||!pkg.equals(foregroundPackage))return;
        if(CadenceEnforcement.allowanceExceeded(this,pkg)){
            clearYoutubeWatchPending();
            showShreyaNotice("daily_allowance","Daily limit reached",
                "Your allowance is used up for today. Cadence is taking you back to Home.",false);
            return;
        }
        if(YOUTUBE.equals(pkg)){
            boolean productive=CadenceEnforcement.youtubeProductiveActive(this);
            if(productive){
                if(youtubeControl("block_sidebars")&&isYoutubeNavigationDrawerOpen()){
                    clearYoutubeWatchPending();removeShreyaGuardOverlay();
                    performGlobalAction(GLOBAL_ACTION_BACK);return;
                }
                if(isYoutubeHomeSelected()&&youtubeControl("block_homepage")){
                    clearYoutubeWatchPending();removeShreyaGuardOverlay();openYoutubeSearch();return;
                }
                refreshYoutubeRecommendationMasks();
                boolean shorts=isShortsPlayerVisible();
                boolean shortsEnabled="youtube_shorts".equals(CadenceEnforcement.blockingReason(this,pkg,true));
                if(shorts&&shortsEnabled){
                    clearYoutubeWatchPending();
                    showShreyaNotice("youtube_shorts","Shorts are blocked",
                        "Short-form videos are turned off in your Productive Mode settings.",true);
                    return;
                }
                if(isYoutubeWatchPage()&&!isYoutubeNavigationDrawerOpen()){
                    String identity=currentYoutubeCreatorIdentity();
                    if(identity==null||identity.trim().isEmpty()){
                        long now=System.currentTimeMillis();
                        if(shreyaIdentityWaitSince==0L)shreyaIdentityWaitSince=now;
                        if(now-shreyaIdentityWaitSince<2400L){
                            handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);},420L);
                            return;
                        }
                        showShreyaNotice("youtube_unknown","Channel not verified",
                            "Cadence couldn't verify this creator, so this video stays restricted.",true);
                        return;
                    }
                    shreyaIdentityWaitSince=0L;
                    if(isYoutubeCreatorApprovedWithFallback(identity)){
                        if("youtube_approval".equals(shreyaGuardKind))removeShreyaGuardOverlay();
                        shreyaPendingYoutubeIdentity="";
                        clearYoutubeWatchPending();
                        lastBlockedPackage="";lastBlockedReason="";
                        return;
                    }
                    showShreyaYoutubeApproval(identity);
                    return;
                }
                shreyaIdentityWaitSince=0L;
                clearYoutubeWatchPending();
                if(!"youtube_approval".equals(shreyaGuardKind))removeShreyaGuardOverlay();
                lastBlockedPackage="";lastBlockedReason="";
                return;
            }
            clearYoutubeWatchPending();
            removeShreyaGuardOverlay();
            String normal=CadenceEnforcement.blockingReason(this,pkg,isShortsPlayerVisible());
            if(normal==null){lastBlockedPackage="";lastBlockedReason="";return;}
            if("youtube_shorts".equals(normal)){
                showShreyaNotice("youtube_shorts","Shorts are blocked",
                    "Short-form videos are turned off in your Blocks settings.",true);
                return;
            }
            launchBlock(pkg,normal);return;
        }
        removeShreyaGuardOverlay();
        String reason=CadenceEnforcement.blockingReason(this,pkg,false);
        if(reason==null){lastBlockedPackage="";lastBlockedReason="";return;}
        launchBlock(pkg,reason);
    }'''
s=replace_method(s,"private void evaluate(String pkg)",evaluate)

# Accessibility events from the overlay itself must not be treated as Cadence
# foreground navigation or tear down the Shreya prompt.
event_sig="@Override public void onAccessibilityEvent(AccessibilityEvent e)"
event_start=s.index(event_sig)
event_brace=s.index("{",event_start)
event_end=event_brace
depth=0; quote=None; esc=False; line=False; block=False
while event_end<len(s):
    ch=s[event_end]; nxt=s[event_end+1] if event_end+1<len(s) else ""
    if line:
        if ch=="\n": line=False
    elif block:
        if ch=="*" and nxt=="/": block=False; event_end+=1
    elif quote:
        if esc: esc=False
        elif ch=="\\": esc=True
        elif ch==quote: quote=None
    elif ch=="/" and nxt=="/": line=True; event_end+=1
    elif ch=="/" and nxt=="*": block=True; event_end+=1
    elif ch in ("'",'"'): quote=ch
    elif ch=="{": depth+=1
    elif ch=="}":
        depth-=1
        if depth==0: break
    event_end+=1
event=s[event_start:event_end+1]
pattern=r'if\(pkg\.equals\(getPackageName\(\)\)\)\s*\{.*?inspectAdvancedWindows\(\);\s*return;\s*\}'
replacement=r'''if(pkg.equals(getPackageName())){
            String cls=e.getClassName()==null?"":e.getClassName().toString();
            if(cls.contains("CadenceActivity")||cls.contains("CadenceBlockedActivity")){
                foregroundPackage=pkg;handler.removeCallbacks(youtubeTicker);youtubeTickerScheduled=false;
                removeYoutubeProductiveButton();removeYoutubePrompt();removeYoutubeControls();
                removeShreyaGuardOverlay();
            }
            inspectAdvancedWindows();return;
        }'''
event2,n=re.subn(pattern,replacement,event,count=1,flags=re.S)
if n!=1: raise SystemExit("Could not isolate Cadence self-overlay event handling")
s=s[:event_start]+event2+s[event_end+1:]

# Keep the existing service teardown path and remove the new overlay there too.
if "removeShreyaGuardOverlay();super.onDestroy();" not in s:
    if "super.onDestroy();" in s:
        s=s.replace("super.onDestroy();","removeShreyaGuardOverlay();super.onDestroy();",1)

g=Path("app/build.gradle")
gradle=g.read_text(encoding="utf-8")
m=re.search(r"versionCode\s+(\d+)",gradle)
if not m: raise SystemExit("Gradle versionCode missing")
next_code=int(m.group(1))+1
gradle=gradle[:m.start()]+f"versionCode {next_code}"+gradle[m.end():]
gradle=re.sub(r"versionName\s+['\"][^'\"]+['\"]",f"versionName '1.{next_code%100:02d}'",gradle,count=1)
g.write_text(gradle,encoding="utf-8")

SERVICE.write_text(s,encoding="utf-8")

# Compile-time guards: this patch must be applied after the existing YouTube
# Productive Mode patches, not against an older source snapshot.
for marker in ["showShreyaYoutubeApproval","isYoutubeCreatorApprovedWithFallback",
               "youtube_shorts","daily_allowance","currentYoutubeCreatorIdentity"]:
    if marker not in s: raise SystemExit("Missing expected guard implementation: "+marker)
if "static boolean allowanceExceeded(Context c,String pkg)" not in e:
    raise SystemExit("Daily allowance API missing")
print("PASS: Shreya enforcement overlay, daily-limit Home exit, Shorts routing, creator approval prompt and exact whitelist fallback installed.")
