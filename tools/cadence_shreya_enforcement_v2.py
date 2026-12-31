from pathlib import Path
import re

P=Path("app/src/main/java/com/jeedaily/v3/CadenceAccessibilityService.java")
G=Path("app/build.gradle")
s=P.read_text(encoding="utf-8")
if "import android.widget.FrameLayout;" not in s:
    import_anchor="import android.widget.LinearLayout;"
    if import_anchor not in s: raise RuntimeError("LinearLayout import anchor missing")
    s=s.replace(import_anchor,import_anchor+chr(10)+"import android.widget.FrameLayout;",1)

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

def insert_before(src, anchor, code):
    if code.splitlines()[0] in src:return src
    if anchor not in src:raise RuntimeError("missing insertion anchor "+anchor)
    return src.replace(anchor,code+"\n"+anchor,1)

# A canonical comparison token for stored URLs, handles, IDs and labels.
canon=r'''    private String youtubeChannelToken(String raw){
        if(raw==null)return "";
        String v=raw.trim().toLowerCase(java.util.Locale.ROOT);
        v=v.replace("&amp;","&").replaceAll("[?#].*$","");
        v=v.replaceFirst("^https?://(www\\.)?youtube\\.com/","");
        v=v.replaceFirst("^https?://youtu\\.be/","");
        v=v.replaceFirst("^youtube\\.com/","");
        v=v.replaceAll("/+$","");
        v=v.replaceFirst("^(channel/|c/|user/)","");
        return v.replaceAll("\\s+"," ").trim();
    }'''
s=insert_before(s,"    private boolean isYoutubeCreatorApprovedWithFallback(",canon)

identity=r'''    private String currentYoutubeCreatorIdentity(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return "";
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);
        java.util.regex.Pattern idPattern=java.util.regex.Pattern.compile("UC[A-Za-z0-9_-]{22}");
        java.util.regex.Pattern handlePattern=java.util.regex.Pattern.compile("@[A-Za-z0-9._-]{2,}");
        String bestLabel="",bestHandle="";int seen=0;
        while(!q.isEmpty()&&seen++<950){
            AccessibilityNodeInfo n=q.removeFirst();
            try{
                if(!n.isVisibleToUser())continue;
                String rid=n.getViewIdResourceName();rid=rid==null?"":rid.toLowerCase(java.util.Locale.ROOT);
                CharSequence tx=n.getText(),cd=n.getContentDescription();
                String text=tx==null?"":tx.toString().trim();
                String desc=cd==null?"":cd.toString().trim();
                String both=text+" "+desc;
                boolean creatorNode=rid.contains("owner")||rid.contains("author")||
                    rid.contains("creator")||rid.contains("channel_name")||
                    rid.contains("channel_title")||rid.contains("video_author")||
                    rid.contains("video_owner")||rid.contains("channel_header");
                if(creatorNode){
                    java.util.regex.Matcher im=idPattern.matcher(both);
                    if(im.find())return "id:"+im.group();
                    java.util.regex.Matcher hm=handlePattern.matcher(both);
                    if(hm.find()&&bestHandle.isEmpty())bestHandle=hm.group();
                    String value=!text.isEmpty()?text:desc;
                    String low=value.toLowerCase(java.util.Locale.ROOT);
                    int go=low.lastIndexOf("go to channel");
                    if(go>=0)value=value.substring(go+"go to channel".length()).trim();
                    value=value.replaceAll("(?i)\\b(channel|verified|subscribe|subscribed|button)\\b"," ").trim();
                    if(value.length()>1&&value.length()<90&&bestLabel.isEmpty())bestLabel=value;
                }
                for(int i=0;i<n.getChildCount();i++){
                    AccessibilityNodeInfo child=n.getChild(i);if(child!=null)q.addLast(child);
                }
            }catch(Exception ignored){}
        }
        if(!bestHandle.isEmpty())return "handle:"+bestHandle;
        if(!bestLabel.isEmpty())return "label:"+bestLabel;
        return "";
    }'''
s=replace_method(s,"private String currentYoutubeCreatorIdentity()",identity)

approved=r'''    private boolean isYoutubeCreatorApprovedWithFallback(String identity){
        if(identity==null||identity.trim().isEmpty())return false;
        java.util.Set<String> allowed=CadenceEnforcement.youtubeProductiveChannels(this);
        if(allowed.isEmpty())return false;
        String liveId=identity.startsWith("id:")?identity.substring(3).trim():"";
        String liveHandle=identity.startsWith("handle:")?identity.substring(7).trim():"";
        String liveLabel=identity.startsWith("label:")?identity.substring(6).trim():"";
        String liveToken=youtubeChannelToken(liveHandle.isEmpty()?liveLabel:liveHandle);
        org.json.JSONObject metadata;
        try{metadata=new org.json.JSONObject(getSharedPreferences("youtube_productive_channel_meta_v1",MODE_PRIVATE).getString("items","{}"));}
        catch(Exception ex){metadata=new org.json.JSONObject();}
        for(String rawKey:allowed){
            if(rawKey==null||rawKey.trim().isEmpty())continue;
            String key=rawKey.trim();
            org.json.JSONObject item=metadata.optJSONObject(key);
            if(item==null)item=metadata.optJSONObject(CadenceEnforcement.normalizeYoutubeChannel(key));
            String savedId=item==null?"":item.optString("channelId","").trim();
            String title=item==null?"":item.optString("title","").trim();
            String url=item==null?"":item.optString("url","").trim();
            if(liveId.length()>0){
                if(liveId.equals(savedId))return true;
                String keyToken=youtubeChannelToken(key),urlToken=youtubeChannelToken(url);
                if(keyToken.equals("channel/"+liveId)||urlToken.equals("channel/"+liveId))return true;
                continue;
            }
            String savedHandle="";
            java.util.regex.Matcher hm=java.util.regex.Pattern.compile("@[A-Za-z0-9._-]{2,}").matcher(key+" "+url+" "+title);
            if(hm.find())savedHandle=hm.group();
            if(!liveHandle.isEmpty()&&!savedHandle.isEmpty()&&liveHandle.equalsIgnoreCase(savedHandle))return true;
            if(!liveLabel.isEmpty()){
                String titleToken=youtubeChannelToken(title);
                String keyToken=youtubeChannelToken(key);
                String urlToken=youtubeChannelToken(url);
                if(liveToken.length()>0&&(liveToken.equals(titleToken)||liveToken.equals(keyToken)||liveToken.equals(urlToken)))return true;
                if(liveLabel.trim().equalsIgnoreCase(title))return true;
            }
        }
        return false;
    }'''
s=replace_method(s,"private boolean isYoutubeCreatorApprovedWithFallback(String identity)",approved)

# Save approved channel using the same canonical URL normalisation as channel search.
save=r'''    private void approvePendingYoutubeCreator(){
        String identity=shreyaPendingYoutubeIdentity;
        if(identity==null||identity.trim().isEmpty())return;
        String channelId=identity.startsWith("id:")?identity.substring(3).trim():"";
        String handle=identity.startsWith("handle:")?identity.substring(7).trim():"";
        String title=identity.startsWith("label:")?identity.substring(6).trim():"";
        String canonical=!channelId.isEmpty()?"https://www.youtube.com/channel/"+channelId:
            (!handle.isEmpty()?"https://www.youtube.com/"+handle:"");
        if(canonical.isEmpty()&&title.isEmpty())return;
        String key=CadenceEnforcement.normalizeYoutubeChannel(!canonical.isEmpty()?canonical:"channel-name:"+title);
        if(key==null||key.trim().isEmpty())return;
        java.util.Set<String> allowed=CadenceEnforcement.youtubeProductiveChannels(this);
        allowed.add(key);CadenceEnforcement.saveYoutubeProductiveChannels(this,allowed);
        try{
            android.content.SharedPreferences prefs=getSharedPreferences("youtube_productive_channel_meta_v1",MODE_PRIVATE);
            org.json.JSONObject all=new org.json.JSONObject(prefs.getString("items","{}"));
            org.json.JSONObject item=new org.json.JSONObject();
            item.put("title",title);item.put("url",canonical.isEmpty()?key:canonical);
            item.put("channelId",channelId);item.put("handle",handle);
            all.put(key,item);prefs.edit().putString("items",all.toString()).apply();
        }catch(Exception ex){android.util.Log.e("CadenceGuard","Could not save approved creator",ex);}
        shreyaPendingYoutubeIdentity="";
        removeShreyaGuardOverlay();
    }'''
s=replace_method(s,"private void approvePendingYoutubeCreator()",save)

# Stop the YouTube player before leaving; also close its in-app mini-player if present.
stop=r'''    private void stopYoutubePlaybackAndDismissMiniPlayer(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return;
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);
        AccessibilityNodeInfo pause=null,close=null;int seen=0;
        while(!q.isEmpty()&&seen++<1100){
            AccessibilityNodeInfo n=q.removeFirst();
            try{
                CharSequence tx=n.getText(),cd=n.getContentDescription();
                String label=((tx==null?"":tx.toString())+" "+(cd==null?"":cd.toString())).trim().toLowerCase(java.util.Locale.ROOT);
                if(pause==null&&(label.equals("pause")||label.startsWith("pause video")||label.contains("pause playback")))pause=n;
                if(close==null&&(label.contains("close miniplayer")||label.contains("close mini player")||
                    label.contains("dismiss miniplayer")||label.contains("close player")||
                    label.equals("close"))&&n.isClickable())close=n;
                for(int i=0;i<n.getChildCount();i++){AccessibilityNodeInfo child=n.getChild(i);if(child!=null)q.addLast(child);}
            }catch(Exception ignored){}
        }
        if(pause!=null)try{if(pause.isClickable())pause.performAction(AccessibilityNodeInfo.ACTION_CLICK);
            else{AccessibilityNodeInfo parent=pause.getParent();if(parent!=null&&parent.isClickable())parent.performAction(AccessibilityNodeInfo.ACTION_CLICK);}}catch(Exception ignored){}
        if(close!=null)try{close.performAction(AccessibilityNodeInfo.ACTION_CLICK);}catch(Exception ignored){}
    }'''
s=insert_before(s,"    private void routeFromYoutubeRestriction()",stop)
route=r'''    private void routeFromYoutubeRestriction(){
        removeShreyaGuardOverlay();
        handler.postDelayed(()->{
            stopYoutubePlaybackAndDismissMiniPlayer();
            if(youtubeControl("block_homepage")){
                openYoutubeSearch();
                handler.postDelayed(()->stopYoutubePlaybackAndDismissMiniPlayer(),350L);
            }else performGlobalAction(GLOBAL_ACTION_HOME);
        },160L);
    }'''
s=replace_method(s,"private void routeFromYoutubeRestriction()",route)

# Full-screen opaque Shreya notice, not a small toast-like card.
notice=r'''    private void showShreyaNotice(String kind,String headingText,String detailText,boolean youtubeFallback){
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        if(shreyaGuardOverlay!=null&&kind.equals(shreyaGuardKind)){
            if(System.currentTimeMillis()-shreyaLastRouteAt>650L){
                shreyaLastRouteAt=System.currentTimeMillis();
                handler.postDelayed(()->{
                    if(!kind.equals(shreyaGuardKind))return;
                    if(youtubeFallback)routeFromYoutubeRestriction();
                    else{stopYoutubePlaybackAndDismissMiniPlayer();performGlobalAction(GLOBAL_ACTION_HOME);}
                },280L);
            }
            return;
        }
        removeShreyaGuardOverlay();
        FrameLayout root=new FrameLayout(this);
        root.setBackgroundColor(0xf90b0810);root.setClickable(true);root.setFocusable(true);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setGravity(Gravity.CENTER_HORIZONTAL);panel.setPadding(dp(25),dp(30),dp(25),dp(28));
        GradientDrawable bg=new GradientDrawable();bg.setColor(0xff17111f);
        bg.setCornerRadius(dp(25));bg.setStroke(dp(1),0xffa27ac9);panel.setBackground(bg);
        android.widget.ImageView mascot=new android.widget.ImageView(this);
        mascot.setImageResource(R.drawable.shreya_pose_0);mascot.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        panel.addView(mascot,new LinearLayout.LayoutParams(dp(190),dp(205)));
        TextView brand=new TextView(this);brand.setText("SHREYA  ·  CADENCE");
        brand.setTextColor(0xffcaa8f0);brand.setTextSize(11);brand.setTypeface(null,android.graphics.Typeface.BOLD);
        brand.setGravity(Gravity.CENTER);panel.addView(brand);
        TextView heading=new TextView(this);heading.setText(headingText);heading.setTextColor(0xfff8f2ff);
        heading.setTextSize(23);heading.setGravity(Gravity.CENTER);heading.setTypeface(null,android.graphics.Typeface.BOLD);
        LinearLayout.LayoutParams hp=new LinearLayout.LayoutParams(-1,-2);hp.topMargin=dp(18);panel.addView(heading,hp);
        TextView detail=new TextView(this);detail.setText(detailText);detail.setTextColor(0xffc9bfd4);
        detail.setTextSize(14);detail.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams tp=new LinearLayout.LayoutParams(-1,-2);tp.topMargin=dp(12);panel.addView(detail,tp);
        FrameLayout.LayoutParams card=new FrameLayout.LayoutParams(-1,-2,Gravity.CENTER);
        card.leftMargin=dp(22);card.rightMargin=dp(22);root.addView(panel,card);
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            WindowManager.LayoutParams.MATCH_PARENT,WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN|WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.OPAQUE);
        lp.gravity=Gravity.TOP|Gravity.LEFT;
        try{wm.addView(root,lp);shreyaGuardOverlay=root;shreyaGuardKind=kind;}
        catch(Exception ex){android.util.Log.e("CadenceGuard","Could not show full-screen Shreya notice",ex);shreyaGuardOverlay=null;shreyaGuardKind="";}
        if(System.currentTimeMillis()-shreyaLastRouteAt>650L){
            shreyaLastRouteAt=System.currentTimeMillis();
            handler.postDelayed(()->{
                if(!kind.equals(shreyaGuardKind))return;
                if(youtubeFallback)routeFromYoutubeRestriction();
                else{stopYoutubePlaybackAndDismissMiniPlayer();performGlobalAction(GLOBAL_ACTION_HOME);}
                handler.postDelayed(()->{if(kind.equals(shreyaGuardKind))removeShreyaGuardOverlay();},850L);
            },650L);
        }
    }'''
s=replace_method(s,"private void showShreyaNotice(String kind,String headingText,String detailText,boolean youtubeFallback)",notice)

# Full-screen approval screen with touchable YES/NO buttons.
approval=r'''    private void showShreyaYoutubeApproval(String identity){
        if(identity==null||identity.trim().isEmpty())return;
        if(shreyaGuardOverlay!=null&&"youtube_approval".equals(shreyaGuardKind))return;
        shreyaPendingYoutubeIdentity=identity;
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        pauseYoutubePlaybackForApproval();
        removeShreyaGuardOverlay();
        String creator=identity.startsWith("label:")?identity.substring(6).trim():
            identity.startsWith("handle:")?identity.substring(7).trim():
            identity.startsWith("id:")?identity.substring(3).trim():"This creator";
        FrameLayout root=new FrameLayout(this);root.setBackgroundColor(0xf90b0810);
        root.setClickable(true);root.setFocusable(true);
        LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setGravity(Gravity.CENTER_HORIZONTAL);panel.setPadding(dp(24),dp(28),dp(24),dp(25));
        GradientDrawable bg=new GradientDrawable();bg.setColor(0xff17111f);
        bg.setCornerRadius(dp(25));bg.setStroke(dp(1),0xffa27ac9);panel.setBackground(bg);
        android.widget.ImageView mascot=new android.widget.ImageView(this);
        mascot.setImageResource(R.drawable.shreya_pose_2);mascot.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        panel.addView(mascot,new LinearLayout.LayoutParams(dp(185),dp(195)));
        TextView brand=new TextView(this);brand.setText("SHREYA  ·  CHANNEL CHECK");
        brand.setTextColor(0xffcaa8f0);brand.setTextSize(11);brand.setTypeface(null,android.graphics.Typeface.BOLD);
        brand.setGravity(Gravity.CENTER);panel.addView(brand);
        TextView question=new TextView(this);question.setText("Add this channel to approved channels?");
        question.setTextColor(0xfff8f2ff);question.setTextSize(21);
        question.setGravity(Gravity.CENTER);question.setTypeface(null,android.graphics.Typeface.BOLD);
        LinearLayout.LayoutParams qp=new LinearLayout.LayoutParams(-1,-2);qp.topMargin=dp(17);panel.addView(question,qp);
        TextView name=new TextView(this);name.setText(creator);name.setTextColor(0xffd2c5df);
        name.setTextSize(15);name.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams np=new LinearLayout.LayoutParams(-1,-2);np.topMargin=dp(10);panel.addView(name,np);
        TextView explanation=new TextView(this);
        explanation.setText("Approve this creator to allow their videos in YouTube Productive Mode.");
        explanation.setTextColor(0xffbfb4cc);explanation.setTextSize(13);explanation.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams ep=new LinearLayout.LayoutParams(-1,-2);ep.topMargin=dp(12);panel.addView(explanation,ep);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);actions.setOrientation(LinearLayout.HORIZONTAL);
        Button no=new Button(this);no.setText("NO");no.setAllCaps(false);no.setTextColor(0xffe5d8f3);
        no.setOnClickListener(v->{shreyaPendingYoutubeIdentity="";stopYoutubePlaybackAndDismissMiniPlayer();removeShreyaGuardOverlay();routeFromYoutubeRestriction();});
        Button yes=new Button(this);yes.setText("YES, APPROVE");yes.setAllCaps(false);yes.setTextColor(0xfff6ecff);
        yes.setOnClickListener(v->approvePendingYoutubeCreator());
        actions.addView(no,new LinearLayout.LayoutParams(0,dp(52),1f));
        LinearLayout.LayoutParams yp=new LinearLayout.LayoutParams(0,dp(52),1f);yp.leftMargin=dp(10);
        actions.addView(yes,yp);
        LinearLayout.LayoutParams ap=new LinearLayout.LayoutParams(-1,-2);ap.topMargin=dp(22);panel.addView(actions,ap);
        FrameLayout.LayoutParams card=new FrameLayout.LayoutParams(-1,-2,Gravity.CENTER);
        card.leftMargin=dp(20);card.rightMargin=dp(20);root.addView(panel,card);
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            WindowManager.LayoutParams.MATCH_PARENT,WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN|WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.OPAQUE);
        lp.gravity=Gravity.TOP|Gravity.LEFT;
        try{wm.addView(root,lp);shreyaGuardOverlay=root;shreyaGuardKind="youtube_approval";}
        catch(Exception ex){android.util.Log.e("CadenceGuard","Could not show full-screen approval",ex);shreyaGuardOverlay=null;shreyaGuardKind="";}
    }'''
s=replace_method(s,"private void showShreyaYoutubeApproval(String identity)",approval)

# Reduce the initial creator lookup delay and event debounce; retain a brief loading grace.
s=s.replace("if(now-shreyaIdentityWaitSince<2400L)","if(now-shreyaIdentityWaitSince<850L)")
s=s.replace("},420L);","},140L);")
s=s.replace("handler.postDelayed(()->evaluate(YOUTUBE),220L);","handler.postDelayed(()->evaluate(YOUTUBE),110L);")
s=s.replace("handler.postDelayed(youtubeTicker,350L);","handler.postDelayed(youtubeTicker,220L);")

# For Shorts, stop the player before displaying the notice as well.
s=s.replace('''                if(shorts&&shortsEnabled){
                    clearYoutubeWatchPending();''','''                if(shorts&&shortsEnabled){
                    stopYoutubePlaybackAndDismissMiniPlayer();
                    clearYoutubeWatchPending();''')

# Ensure full-screen overlays are removed when the service is destroyed.
if "removeShreyaGuardOverlay();super.onDestroy();" not in s and "super.onDestroy();" in s:
    s=s.replace("super.onDestroy();","removeShreyaGuardOverlay();super.onDestroy();",1)

P.write_text(s,encoding="utf-8")
gradle=G.read_text(encoding="utf-8")
m=re.search(r"versionCode\s+(\d+)",gradle)
if not m:raise RuntimeError("versionCode missing")
next_code=int(m.group(1))+1
gradle=gradle[:m.start()]+f"versionCode {next_code}"+gradle[m.end():]
gradle=re.sub(r"versionName\s+'[^']+'",f"versionName '1.{next_code%100:02d}'",gradle,count=1)
G.write_text(gradle,encoding="utf-8")

for marker in ["youtubeChannelToken","stopYoutubePlaybackAndDismissMiniPlayer",
               "WindowManager.LayoutParams.MATCH_PARENT","850L","handle:"]:
    if marker not in s:raise RuntimeError("Missing generated marker "+marker)
print("PASS: faster creator matching, handle/ID/title whitelist matching, full-screen Shreya overlays, and YouTube player/miniplayer stop path.")

# Workflow-trigger commit: v1.14 includes the full-screen route lifecycle correction.
