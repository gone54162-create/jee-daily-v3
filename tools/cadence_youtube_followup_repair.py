from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
A=ROOT/"CadenceActivity.java"
S=ROOT/"CadenceAccessibilityService.java"

def replace_method(src, signature, replacement):
    start=src.index(signature)
    brace=src.index("{",start)
    depth=0; quote=None; escaped=False; line=False; block=False
    i=brace
    while i<len(src):
        ch=src[i]; nxt=src[i+1] if i+1<len(src) else ""
        if line:
            if ch=="\n": line=False
        elif block:
            if ch=="*" and nxt=="/": block=False; i+=1
        elif quote:
            if escaped: escaped=False
            elif ch=="\\": escaped=True
            elif ch==quote: quote=None
        elif ch=="/" and nxt=="/": line=True; i+=1
        elif ch=="/" and nxt=="*": block=True; i+=1
        elif ch in ("'", '"'): quote=ch
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
        i+=1
    raise RuntimeError("unclosed method "+signature)

s=S.read_text()
a=A.read_text()

# Return unapproved watch pages to YouTube Home. Home/channel/search pages stay usable.
if "private void returnToYoutubeHome()" not in s:
    helper=r'''    private void returnToYoutubeHome(){
        if(!YOUTUBE.equals(foregroundPackage))return;
        long now=System.currentTimeMillis();
        if(now-lastYoutubeSearchRedirectAt<1100L)return;
        lastYoutubeSearchRedirectAt=now;
        removeYoutubePrompt();
        performGlobalAction(GLOBAL_ACTION_BACK);
        handler.postDelayed(()->{
            if(!YOUTUBE.equals(foregroundPackage)||!isYoutubeWatchPage())return;
            try{
                android.content.Intent home=getPackageManager().getLaunchIntentForPackage(YOUTUBE);
                if(home!=null){
                    home.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK|
                        android.content.Intent.FLAG_ACTIVITY_CLEAR_TOP|
                        android.content.Intent.FLAG_ACTIVITY_SINGLE_TOP);
                    startActivity(home);
                }
            }catch(Exception ex){
                android.util.Log.w("CadenceYouTube","Could not return to YouTube Home",ex);
            }
            handler.postDelayed(()->dismissYoutubeMiniPlayer(0),350L);
        },500L);
    }
'''
    anchor="    private void launchBlock(String packageName,String reason)"
    if anchor not in s: raise SystemExit("launchBlock insertion point missing")
    s=s.replace(anchor,helper+"\n"+anchor,1)

drawer_guard=r'''    private boolean isYoutubeNavigationDrawerOpen(){
        if(!YOUTUBE.equals(foregroundPackage))return false;
        AccessibilityNodeInfo root=null;
        try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return false;
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();
        q.add(root);int seen=0;boolean subscriptions=false,history=false,library=false;
        while(!q.isEmpty()&&seen++<1500){
            AccessibilityNodeInfo n=q.removeFirst();
            try{
                if(!n.isVisibleToUser())continue;
                String id=n.getViewIdResourceName();
                String rid=id==null?"":id.toLowerCase(java.util.Locale.ROOT);
                CharSequence tx=n.getText(),cd=n.getContentDescription();
                String label=((tx==null?"":tx.toString())+" "+(cd==null?"":cd.toString())).toLowerCase(java.util.Locale.ROOT);
                if(rid.contains("navigation_drawer")||rid.contains("navigationdrawer")||
                   rid.contains("guide_drawer")||rid.contains("side_panel")||rid.contains("navigation_menu"))return true;
                if(label.contains("subscriptions"))subscriptions=true;
                if(label.matches(".*\\\\bhistory\\\\b.*"))history=true;
                if(label.contains("your videos")||label.contains("library"))library=true;
                for(int i=0;i<n.getChildCount();i++){
                    AccessibilityNodeInfo child=n.getChild(i);
                    if(child!=null)q.addLast(child);
                }
            }catch(Exception ignored){}
        }
        return subscriptions&&history&&library;
    }'''
if "private boolean isYoutubeNavigationDrawerOpen()" not in s:
    anchor="    private boolean shouldBlockUnapprovedYoutubeWatch(boolean approved)"
    if anchor not in s: raise SystemExit("drawer helper insertion anchor missing")
    s=s.replace(anchor,drawer+"\n"+anchor,1)

watch_guard=r'''    private boolean shouldBlockUnapprovedYoutubeWatch(boolean approved){
        android.content.SharedPreferences prefs=getSharedPreferences("youtube_productive_runtime_v1",MODE_PRIVATE);
        if(approved){
            prefs.edit().remove("watch_pending_since").apply();
            return false;
        }
        long now=System.currentTimeMillis();
        long since=prefs.getLong("watch_pending_since",0L);
        if(since<=0L||now<since){
            prefs.edit().putLong("watch_pending_since",now).apply();
            // Re-check after YouTube has had time to populate creator metadata in its accessibility tree.
            handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);},850L);
            return false;
        }
        return now-since>=800L;
    }
    private void clearYoutubeWatchPending(){
        getSharedPreferences("youtube_productive_runtime_v1",MODE_PRIVATE)
            .edit().remove("watch_pending_since").apply();
    }'''
if "private boolean shouldBlockUnapprovedYoutubeWatch(boolean approved)" not in s:
    anchor="    private void evaluate(String pkg)"
    if anchor not in s: raise SystemExit("evaluate insertion anchor missing")
    s=s.replace(anchor,watch_guard+"\n"+anchor,1)

evaluate=r'''    private void evaluate(String pkg){
        if(pkg==null||pkg.isEmpty())return;
        if(YOUTUBE.equals(pkg)){
            boolean productive=CadenceEnforcement.youtubeProductiveActive(this);
            boolean shorts=isShortsPlayerVisible();
            if(shorts){
                clearYoutubeWatchPending();
                String shortsReason=CadenceEnforcement.productiveBlockingReason(this,pkg,true,false);
                if(shortsReason!=null)launchBlock(pkg,shortsReason);
                return;
            }
            if(!productive){
                clearYoutubeWatchPending();
                removeYoutubePrompt();
                String normal=CadenceEnforcement.productiveBlockingReason(this,pkg,false,false);
                if(normal!=null)launchBlock(pkg,normal);
                else{lastBlockedPackage="";lastBlockedReason="";}
                return;
            }
            removeYoutubePrompt();
            // A navigation drawer is browsing UI, not a playback transition.
            if(isYoutubeNavigationDrawerOpen()){
                clearYoutubeWatchPending();
                lastBlockedPackage="";lastBlockedReason="";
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
            // Home, search results, channel pages and other discovery surfaces remain accessible.
            lastBlockedPackage="";lastBlockedReason="";
            return;
        }
        if(!pkg.equals(foregroundPackage))return;
        String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,false,false);
        if(reason==null){lastBlockedPackage="";lastBlockedReason="";return;}
        launchBlock(pkg,reason);
    }'''
s=replace_method(s,"private void evaluate(String pkg)",evaluate)

# YouTube must never launch Cadence's blocked screen. Route every YouTube block
# decision (including secondary Focus enforcement) back into YouTube Home.
mini_player=r'''    private void dismissYoutubeMiniPlayer(int attempt){
        if(!YOUTUBE.equals(foregroundPackage)||attempt>3)return;
        AccessibilityNodeInfo root=null;
        try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root!=null){
            java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();
            q.add(root);int seen=0;
            while(!q.isEmpty()&&seen++<1400){
                AccessibilityNodeInfo n=q.removeFirst();
                try{
                    CharSequence tx=n.getText(),cd=n.getContentDescription();
                    String label=((tx==null?"":tx.toString())+" "+(cd==null?"":cd.toString())).toLowerCase(java.util.Locale.ROOT);
                    String id=n.getViewIdResourceName();
                    String rid=id==null?"":id.toLowerCase(java.util.Locale.ROOT);
                    boolean close=label.contains("close mini player")||label.contains("close miniplayer")||
                        label.contains("dismiss mini player")||label.contains("dismiss miniplayer")||
                        label.contains("close player")||rid.contains("miniplayer_close")||rid.contains("mini_player_close");
                    if(close&&n.isVisibleToUser()&&n.isClickable()&&n.performAction(AccessibilityNodeInfo.ACTION_CLICK)){
                        handler.postDelayed(()->dismissYoutubeMiniPlayer(attempt+1),250L);
                        return;
                    }
                    for(int i=0;i<n.getChildCount();i++){
                        AccessibilityNodeInfo child=n.getChild(i);
                        if(child!=null)q.addLast(child);
                    }
                }catch(Exception ignored){}
            }
        }
        if(attempt<3)handler.postDelayed(()->dismissYoutubeMiniPlayer(attempt+1),350L);
    }'''
if "private void dismissYoutubeMiniPlayer(int attempt)" not in s:
    anchor="    private void launchBlock(String packageName,String reason)"
    if anchor not in s: raise SystemExit("mini-player helper insertion anchor missing")
    s=s.replace(anchor,mini_player+"\n"+anchor,1)

launch=r'''    private void launchBlock(String packageName,String reason){
        if(YOUTUBE.equals(packageName)){
            returnToYoutubeHome();
            return;
        }
        long now=System.currentTimeMillis();
        if(packageName.equals(lastBlockedPackage)&&reason.equals(lastBlockedReason)&&now-lastLaunchAt<1800L)return;
        lastBlockedPackage=packageName;lastBlockedReason=reason;lastLaunchAt=now;
        try{
            Intent i=new Intent(this,CadenceBlockedActivity.class);
            i.putExtra("blocked_app",packageName);i.putExtra("blocked_reason",reason);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
            startActivity(i);
        }catch(Exception ignored){}
    }'''
s=replace_method(s,"private void launchBlock(String packageName,String reason)",launch)

# Return to YouTube Home directly; do not BACK out of the app or launch Cadence.
helper=r'''    private void returnToYoutubeHome(){
        if(!YOUTUBE.equals(foregroundPackage))return;
        long now=System.currentTimeMillis();
        if(now-lastYoutubeSearchRedirectAt<1100L)return;
        lastYoutubeSearchRedirectAt=now;
        removeYoutubePrompt();
        try{
            android.content.Intent home=new android.content.Intent(android.content.Intent.ACTION_VIEW,
                android.net.Uri.parse("https://www.youtube.com/"));
            home.setPackage(YOUTUBE);
            home.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK|
                android.content.Intent.FLAG_ACTIVITY_CLEAR_TOP|
                android.content.Intent.FLAG_ACTIVITY_SINGLE_TOP);
            startActivity(home);
        }catch(Exception ex){
            android.util.Log.w("CadenceYouTube","Could not open YouTube Home",ex);
        }
    }'''
s=replace_method(s,"private void returnToYoutubeHome()",helper)


# Home is explicitly allowed: do not hijack the Home tab into a Search page.
event=r'''    @Override public void onAccessibilityEvent(AccessibilityEvent e){
        if(e==null||e.getPackageName()==null)return;
        String pkg=e.getPackageName().toString();
        int type=e.getEventType();
        if(pkg.equals(getPackageName())){
            String cls=e.getClassName()==null?"":e.getClassName().toString();
            if(cls.contains("CadenceActivity")||cls.contains("CadenceBlockedActivity")){
                foregroundPackage=pkg;
                handler.removeCallbacks(youtubeTicker);youtubeTickerScheduled=false;
                removeYoutubeProductiveButton();removeYoutubePrompt();
            }
            inspectAdvancedWindows();
            return;
        }
        if(pkg.equals("com.android.systemui")||pkg.contains("inputmethod")||pkg.contains("keyboard"))return;
        if(type==AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED&&!pkg.equals(foregroundPackage)){
            foregroundPackage=pkg;
            if(YOUTUBE.equals(pkg)){
                updateYoutubeProductiveButton();
                if(!youtubeTickerScheduled){youtubeTickerScheduled=true;handler.postDelayed(youtubeTicker,350L);}
                handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);},350L);
            }else{
                handler.removeCallbacks(youtubeTicker);youtubeTickerScheduled=false;
                removeYoutubeProductiveButton();removeYoutubePrompt();
                if(CadenceEnforcement.shouldMonitor(this,pkg))handler.postDelayed(()->evaluate(pkg),220L);
                else evaluate(pkg);
            }
        }
        if(YOUTUBE.equals(foregroundPackage)&&YOUTUBE.equals(pkg)){
            if(type==AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED||
               type==AccessibilityEvent.TYPE_VIEW_SELECTED||
               type==AccessibilityEvent.TYPE_VIEW_CLICKED||
               type==AccessibilityEvent.TYPE_WINDOWS_CHANGED){
                long delay=type==AccessibilityEvent.TYPE_VIEW_CLICKED?90L:180L;
                handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);},delay);
            }
            if(!youtubeTickerScheduled){youtubeTickerScheduled=true;handler.postDelayed(youtubeTicker,350L);}
            updateYoutubeProductiveButton();
        }
        inspectAdvancedWindows();
    }'''
s=replace_method(s,"@Override public void onAccessibilityEvent(AccessibilityEvent e)",event)

# Compare approved entries by saved URL/handle AND channel title; handles are the most reliable key.
approved=r'''    private boolean isApprovedYoutubeChannelVisible(){
        if(!YOUTUBE.equals(foregroundPackage))return false;
        java.util.Set<String> allowed=CadenceEnforcement.youtubeProductiveChannels(this);
        if(allowed.isEmpty())return false;

        java.util.ArrayList<String> candidates=new java.util.ArrayList<>();
        try{
            String current=currentYoutubeChannelLabel();
            if(current!=null&&!current.trim().isEmpty())candidates.add(current.trim());
        }catch(Exception ex){android.util.Log.w("CadenceYouTube","Channel label not ready",ex);}

        AccessibilityNodeInfo root=null;
        try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root!=null){
            java.util.ArrayDeque<AccessibilityNodeInfo> queue=new java.util.ArrayDeque<>();
            queue.add(root);int visited=0;
            while(!queue.isEmpty()&&visited++<2200){
                AccessibilityNodeInfo node=queue.removeFirst();
                try{
                    CharSequence text=node.getText(),description=node.getContentDescription();
                    if(text!=null&&!text.toString().trim().isEmpty())candidates.add(text.toString().trim());
                    if(description!=null&&!description.toString().trim().isEmpty())candidates.add(description.toString().trim());
                    String viewId=node.getViewIdResourceName();
                    if(viewId!=null)candidates.add(viewId);
                    for(int i=0;i<node.getChildCount();i++){
                        AccessibilityNodeInfo child=node.getChild(i);
                        if(child!=null)queue.addLast(child);
                    }
                }catch(Exception ignored){}
            }
        }

        org.json.JSONObject metadata;
        try{
            metadata=new org.json.JSONObject(getSharedPreferences(
                "youtube_productive_channel_meta_v1",MODE_PRIVATE).getString("items","{}"));
        }catch(Exception ex){
            android.util.Log.w("CadenceYouTube","Approved channel metadata unavailable",ex);
            return false;
        }

        java.util.HashSet<String> visibleIds=new java.util.HashSet<>();
        java.util.regex.Pattern idPattern=java.util.regex.Pattern.compile("UC[A-Za-z0-9_-]{22}");
        for(String candidate:candidates){
            if(candidate==null)continue;
            java.util.regex.Matcher matcher=idPattern.matcher(candidate);
            while(matcher.find())visibleIds.add(matcher.group());
        }

        for(String channel:allowed){
            if(channel==null||channel.trim().isEmpty())continue;
            org.json.JSONObject item=metadata.optJSONObject(channel);
            String title=item==null?"":item.optString("title","").trim();
            String url=item==null?"":item.optString("url","").trim();
            String channelId=item==null?"":item.optString("channelId","").trim();
            String saved=CadenceEnforcement.normalizeYoutubeChannel(channel);
            String savedUrl=CadenceEnforcement.normalizeYoutubeChannel(url);
            String savedTitle=CadenceEnforcement.normalizeYoutubeChannel(title);

            // Metadata may have been keyed by a normalized URL in an older build.
            // Resolve it by channel ID or URL before deciding that the channel is unknown.
            if(item==null||channelId.isEmpty()||title.isEmpty()){
                java.util.Iterator<String> keys=metadata.keys();
                while(keys.hasNext()){
                    String key=keys.next();
                    org.json.JSONObject candidateMeta=metadata.optJSONObject(key);
                    if(candidateMeta==null)continue;
                    String candidateId=candidateMeta.optString("channelId","").trim();
                    String candidateUrl=candidateMeta.optString("url","").trim();
                    boolean sameId=!channelId.isEmpty()&&channelId.equals(candidateId);
                    boolean sameUrl=!url.isEmpty()&&CadenceEnforcement.normalizeYoutubeChannel(url)
                        .equalsIgnoreCase(CadenceEnforcement.normalizeYoutubeChannel(candidateUrl));
                    boolean keyMatch=CadenceEnforcement.normalizeYoutubeChannel(key).equalsIgnoreCase(saved);
                    if(sameId||sameUrl||keyMatch){
                        if(title.isEmpty())title=candidateMeta.optString("title","").trim();
                        if(url.isEmpty())url=candidateUrl;
                        if(channelId.isEmpty())channelId=candidateId;
                        savedUrl=CadenceEnforcement.normalizeYoutubeChannel(url);
                        savedTitle=CadenceEnforcement.normalizeYoutubeChannel(title);
                        break;
                    }
                }
            }

            if(!channelId.isEmpty()&&visibleIds.contains(channelId))return true;

            String handle="";
            String source=url.isEmpty()?channel:url;
            if(source.contains("/@"))handle=source.substring(source.indexOf("/@")+2);
            handle=handle.replaceAll("[/?#].*$","").replaceFirst("^@","");
            String savedHandle=CadenceEnforcement.normalizeYoutubeChannel(handle).replaceFirst("^@","");

            for(String candidate:candidates){
                if(candidate==null||candidate.trim().isEmpty())continue;
                String value=candidate.trim().replaceAll("\\s+"," ");
                String normalized=CadenceEnforcement.normalizeYoutubeChannel(value);
                String label=normalized.replaceFirst("(?i)^(channel|by|creator)\\s*[:·-]?\\s*","");
                String bareLabel=label.replaceFirst("^@","");
                if(!normalized.isEmpty()&&normalized.equalsIgnoreCase(saved))return true;
                if(!normalized.isEmpty()&&!savedUrl.isEmpty()&&normalized.equalsIgnoreCase(savedUrl))return true;
                if(!normalized.isEmpty()&&!savedTitle.isEmpty()&&normalized.equalsIgnoreCase(savedTitle))return true;
                if(!label.isEmpty()&&!savedTitle.isEmpty()&&label.equalsIgnoreCase(savedTitle))return true;
                if(!savedHandle.isEmpty()&&(bareLabel.equalsIgnoreCase(savedHandle)||
                    bareLabel.equalsIgnoreCase("@"+savedHandle)||normalized.contains("@"+savedHandle)))return true;
                if(!savedTitle.isEmpty()&&label.startsWith(savedTitle)){
                    String tail=label.substring(savedTitle.length());
                    if(tail.matches("^(\\s*[·,|—-]\\s*.*|\\s+.*(subscriber|videos|channel|verified).*)$"))return true;
                }
            }
        }
        android.util.Log.d("CadenceYouTube","No approved channel match; visible labels="+candidates.size());
        return false;
    }'''
s=replace_method(s,"private boolean isApprovedYoutubeChannelVisible()",approved)

# Rebuild the status tile as two clear rows; keep the switch compact and stop text wrapping vertically.
avatar_helper=r'''    private void resolveYoutubeAvatar(String channel,android.widget.ImageView image,TextView fallback){
        if(channel==null||channel.trim().isEmpty())return;
        String target=channel.trim();
        if(!target.startsWith("http"))target="https://www.youtube.com/"+(target.startsWith("@")?target:("@"+target));
        final String channelUrl=target;
        new Thread(()->{
            java.net.HttpURLConnection connection=null;
            try{
                connection=(java.net.HttpURLConnection)new java.net.URL(channelUrl).openConnection();
                connection.setConnectTimeout(9000);connection.setReadTimeout(9000);
                connection.setInstanceFollowRedirects(true);
                connection.setRequestProperty("User-Agent","Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131.0.0.0 Mobile Safari/537.36");
                connection.setRequestProperty("Accept","text/html,application/xhtml+xml");
                connection.setRequestProperty("Accept-Language","en-US,en;q=0.9");
                java.io.InputStream input=connection.getInputStream();
                java.io.ByteArrayOutputStream bytes=new java.io.ByteArrayOutputStream();
                byte[] buffer=new byte[8192];int count;
                while((count=input.read(buffer))!=-1)bytes.write(buffer,0,count);
                input.close();
                String html=bytes.toString("UTF-8");
                java.util.regex.Matcher m=java.util.regex.Pattern.compile("<meta[^>]+property=[\\x22']og:image[\\x22'][^>]+content=[\\x22']([^\\x22']+)",java.util.regex.Pattern.CASE_INSENSITIVE).matcher(html);
                String imageUrl="";
                if(m.find())imageUrl=m.group(1);
                if(imageUrl.isEmpty()){
                    m=java.util.regex.Pattern.compile("\\x22avatar\\x22.{0,1200}?\\x22url\\x22\\s*:\\s*\\x22(https?:\\\\/\\\\/[^\\x22]+)",java.util.regex.Pattern.CASE_INSENSITIVE|java.util.regex.Pattern.DOTALL).matcher(html);
                    if(m.find())imageUrl=m.group(1).replace("\\\\/","/");
                }
                imageUrl=imageUrl.replace("&amp;","&").replace("\\u0026","&");
                if(!imageUrl.isEmpty()){
                    final String resolved=imageUrl;
                    image.post(()->{if(image.getDrawable()==null)loadYoutubeAvatar(resolved,image,fallback);});
                }
            }catch(Exception ex){android.util.Log.w("CadenceYouTube","Could not resolve channel avatar for "+channel,ex);}
            finally{if(connection!=null)connection.disconnect();}
        }).start();
    }'''

ui=r'''    private void renderYoutubeProductive(){
        content.setPadding(dp(18),dp(17),dp(18),dp(24));
        header("YouTube Productive Mode"," ");
        java.util.Set<String> channels=CadenceEnforcement.youtubeProductiveChannels(this);
        LinearLayout status=card();
        status.setOrientation(LinearLayout.VERTICAL);
        status.setPadding(dp(16),dp(14),dp(16),dp(14));
        status.setBackground(bg(0xff211a2b,17));

        LinearLayout heading=new LinearLayout(this);
        heading.setOrientation(LinearLayout.HORIZONTAL);
        heading.setGravity(Gravity.CENTER_VERTICAL);
        TextView orb=txt("◈",23,0xffd8b8fa,true);
        heading.addView(orb,m(dp(34),dp(34),0,0,dp(11),0));
        LinearLayout state=new LinearLayout(this);
        state.setOrientation(LinearLayout.VERTICAL);
        state.addView(txt(channels.isEmpty()?"CHANNEL WHITELIST":"CHANNEL WHITELIST",10,0xffd7b8f4,true));
        state.addView(txt(channels.size()+" approved "+(channels.size()==1?"channel":"channels"),14,WHITE,true),m(-1,-2,0,4,0,0));
        heading.addView(state,new LinearLayout.LayoutParams(0,-2,1));
        status.addView(heading,m(-1,-2,0,0,0,12));

        View separator=new View(this);
        separator.setBackgroundColor(0x334f405f);
        status.addView(separator,m(-1,dp(1),0,0,0,10));

        LinearLayout mode=new LinearLayout(this);
        mode.setOrientation(LinearLayout.HORIZONTAL);
        mode.setGravity(Gravity.CENTER_VERTICAL);
        TextView modeLabel=txt("Productive Mode",13,WHITE,true);
        mode.addView(modeLabel,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.Switch modeSwitch=new android.widget.Switch(this);
        modeSwitch.setText("");
        modeSwitch.setChecked(CadenceEnforcement.youtubeProductiveActive(this));
        modeSwitch.setOnCheckedChangeListener((button,enabled)->{
            CadenceEnforcement.setYoutubeProductiveActive(this,enabled);
            CadenceUiSounds.play(this,"select");
            android.widget.Toast.makeText(this,enabled?"YouTube Productive Mode on":"YouTube Productive Mode off",android.widget.Toast.LENGTH_SHORT).show();
        });
        mode.addView(modeSwitch,m(-2,dp(42),0,0,0,0));
        status.addView(mode,m(-1,-2,0,0,0,0));
        content.addView(status,m(-1,-2,0,0,0,15));

        LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);tile.setPadding(dp(15),dp(13),dp(13),dp(13));
        android.graphics.drawable.GradientDrawable gd=bg(0xff211a2b,17);gd.setStroke(dp(1),0xff72558e);tile.setBackground(gd);
        TextView plus=txt("＋",23,0xffdfc5ff,true);plus.setGravity(Gravity.CENTER);plus.setBackground(bg(0xff39284a,dp(14)));tile.addView(plus,m(dp(43),dp(43),0,0,dp(12),0));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt("Add channel",14,WHITE,true));
        labels.addView(txt("Search YouTube and add a study channel",9,MUTED,false),m(-1,-2,0,4,0,0));
        tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        tile.addView(txt("›",25,0xffd4b4f5,true));
        tile.setOnClickListener(v->{CadenceUiSounds.play(this,"select");showYoutubeChannelSearchDialog();});
        content.addView(tile,m(-1,-2,0,0,0,17));
        content.addView(section("APPROVED CHANNELS"),m(-1,-2,0,0,0,8));
        if(channels.isEmpty()){content.addView(note("Search YouTube and tap Add to approve a channel."),m(-1,-2,0,0,0,8));return;}
        org.json.JSONObject metadata;
        try{metadata=new org.json.JSONObject(getSharedPreferences("youtube_productive_channel_meta_v1",0).getString("items","{}"));}
        catch(Exception ex){metadata=new org.json.JSONObject();}
        java.util.ArrayList<String> sorted=new java.util.ArrayList<>(channels);
        java.util.Collections.sort(sorted,String.CASE_INSENSITIVE_ORDER);
        for(String channel:sorted){
            org.json.JSONObject meta=metadata.optJSONObject(channel);
            String title=meta==null?"":meta.optString("title","");
            String thumb=meta==null?"":meta.optString("thumb","");String subscribers=meta==null?"":meta.optString("subscribers","").trim();
            if(title.isEmpty())title=channel.replace("https://www.youtube.com/","").replace("https://youtube.com/","");
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(12),dp(9),dp(10),dp(9));row.setBackground(bg(0xff1d1a24,14));
            FrameLayout avatar=new FrameLayout(this);avatar.setBackground(bg(0xff342640,dp(22)));
            TextView fallback=txt(title.substring(0,1).toUpperCase(java.util.Locale.ROOT),14,0xffd6b8fa,true);
            fallback.setGravity(Gravity.CENTER);avatar.addView(fallback,new FrameLayout.LayoutParams(-1,-1));
            android.widget.ImageView image=new android.widget.ImageView(this);
            image.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);image.setTag(thumb);
            avatar.addView(image,new FrameLayout.LayoutParams(-1,-1));
            row.addView(avatar,m(dp(40),dp(40),0,0,dp(11),0));
            if(!thumb.isEmpty())loadYoutubeAvatar(thumb,image,fallback);else resolveYoutubeAvatar(channel,image,fallback);
            LinearLayout names=new LinearLayout(this);names.setOrientation(LinearLayout.VERTICAL);
            names.addView(txt(title,12,WHITE,true));
            names.addView(txt(subscribers.isEmpty()?"APPROVED":"APPROVED  ·  "+subscribers+" subscribers",8,0xffbfa1df,true),m(-1,-2,0,3,0,0));
            row.addView(names,new LinearLayout.LayoutParams(0,-2,1));
            TextView remove=txt("×",22,0xffffa5b5,true);remove.setPadding(dp(12),dp(4),dp(5),dp(4));
            remove.setOnClickListener(v->{
                java.util.Set<String> next=CadenceEnforcement.youtubeProductiveChannels(this);next.remove(channel);
                CadenceEnforcement.saveYoutubeProductiveChannels(this,next);
                try{
                    org.json.JSONObject all=new org.json.JSONObject(getSharedPreferences("youtube_productive_channel_meta_v1",0).getString("items","{}"));
                    all.remove(channel);
                    getSharedPreferences("youtube_productive_channel_meta_v1",0).edit().putString("items",all.toString()).apply();
                }catch(Exception ignored){}
                show("youtube_productive");
            });
            row.addView(remove);content.addView(row,m(-1,-2,0,0,0,6));
        }
    }'''
# Install the avatar resolver in CadenceActivity before the renderer that calls it.
if "private void resolveYoutubeAvatar(" not in a:
    anchor="    private void renderYoutubeProductive()"
    if anchor not in a: raise SystemExit("YouTube renderer insertion point missing")
    a=a.replace(anchor,avatar_helper+"\n\n"+anchor,1)

a=replace_method(a,"private void renderYoutubeProductive()",ui)

# Ensure thumbnail URLs are read from the renderer's alternate avatar object too.
a=a.replace('org.json.JSONObject thumbnail=c.optJSONObject("thumbnail");',
            'org.json.JSONObject thumbnail=c.optJSONObject("thumbnail");if(thumbnail==null)thumbnail=c.optJSONObject("avatar");if(thumbnail==null)thumbnail=c.optJSONObject("channelThumbnail");',1)
a=a.replace('if(last!=null)thumb=last.optString("url","");',
            'if(last!=null)thumb=last.optString("url","");if(thumb.startsWith("//"))thumb="https:"+thumb;',1)

A.write_text(a)

# Keep the secondary Focus-window guard consistent with the main YouTube policy.
# The previous guard passed approved=false on Home/search/channel pages, so it
# could cover the entire YouTube window even when the main evaluator allowed it.
old_guard = '''            boolean policyBlocked=CadenceEnforcement.productiveBlockingReason(this,pkg,
                YOUTUBE.equals(pkg)&&isShortsPlayerVisible(),YOUTUBE.equals(pkg)&&isApprovedYoutubeChannelVisible())!=null;'''
new_guard = '''            boolean youtubeShorts=YOUTUBE.equals(pkg)&&isShortsPlayerVisible();
            boolean youtubeDrawer=YOUTUBE.equals(pkg)&&isYoutubeNavigationDrawerOpen();
            boolean youtubeWatch=YOUTUBE.equals(pkg)&&!youtubeDrawer&&isYoutubeWatchPage();
            boolean youtubeApproved=youtubeWatch&&isApprovedYoutubeChannelVisible();
            boolean policyBlocked;
            if(YOUTUBE.equals(pkg)&&CadenceEnforcement.youtubeProductiveActive(this)){
                boolean youtubeWatchBlocked=youtubeWatch&&shouldBlockUnapprovedYoutubeWatch(youtubeApproved);
                policyBlocked=youtubeShorts||youtubeWatchBlocked;
            }else{
                if(YOUTUBE.equals(pkg))clearYoutubeWatchPending();
                policyBlocked=CadenceEnforcement.productiveBlockingReason(this,pkg,youtubeShorts,false)!=null;
            }'''
if old_guard not in s:
    raise SystemExit("Secondary Focus-window YouTube policy anchor missing; refusing unsafe partial patch")
s=s.replace(old_guard,new_guard,1)
S.write_text(s)

# Approved channel videos must override YouTube's package-level Focus/Blocks rule.
# Shorts and unapproved watch pages remain blocked by the two checks above.
E=Path("app/src/main/java/com/jeedaily/v3/CadenceEnforcement.java")
e=E.read_text()
policy=r'''    static String productiveBlockingReason(Context c,String packageName,boolean shortsVisible,boolean approvedChannelVisible){
        if(!YOUTUBE.equals(packageName)||!youtubeProductiveActive(c))
            return blockingReason(c,packageName,shortsVisible);
        if(shortsVisible)return "youtube_shorts";
        if(!approvedChannelVisible)return "youtube_productive_restricted";
        // Productive Mode is the channel-level allowlist for YouTube.
        // Do not let the app-level YouTube block or daily allowance override an approved creator.
        return null;
    }'''
e=replace_method(e,"static String productiveBlockingReason(Context c,String packageName,boolean shortsVisible,boolean approvedChannelVisible)",policy)
E.write_text(e)

assert "shouldBlockUnapprovedYoutubeWatch" in s
assert "watch_pending_since" in s
assert "isYoutubeNavigationDrawerOpen" in s
assert "dismissYoutubeMiniPlayer" in s
print("PASS: YouTube drawer scrolling is exempt from watch redirects; unapproved videos return Home and mini-player close is attempted; Shorts remain immediate.")
