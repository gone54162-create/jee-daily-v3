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

# Keep the Productive Mode pill alive when its own accessibility overlay emits Cadence events.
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
            boolean enteringYoutube=YOUTUBE.equals(pkg)&&!YOUTUBE.equals(foregroundPackage);
            foregroundPackage=pkg;
            if(YOUTUBE.equals(pkg)){
                updateYoutubeProductiveButton();
                if(!youtubeTickerScheduled){youtubeTickerScheduled=true;handler.postDelayed(youtubeTicker,350L);}
                handler.postDelayed(()->{
                    if(YOUTUBE.equals(foregroundPackage)&&CadenceEnforcement.youtubeProductiveActive(this))
                        openYoutubeSearch();
                    else if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);
                },enteringYoutube?500L:250L);
            }else{
                handler.removeCallbacks(youtubeTicker);youtubeTickerScheduled=false;
                removeYoutubeProductiveButton();removeYoutubePrompt();
                if(CadenceEnforcement.shouldMonitor(this,pkg))handler.postDelayed(()->evaluate(pkg),220L);
                else evaluate(pkg);
            }
        }

        if(YOUTUBE.equals(foregroundPackage)&&YOUTUBE.equals(pkg)){
            boolean productive=CadenceEnforcement.youtubeProductiveActive(this);
            if(productive&&type==AccessibilityEvent.TYPE_VIEW_CLICKED){
                String clicked=e.getText()==null?"":e.getText().toString().toLowerCase(java.util.Locale.ROOT);
                CharSequence description=e.getContentDescription();
                if(description!=null)clicked=clicked+" "+description.toString().toLowerCase(java.util.Locale.ROOT);
                if(clicked.equals("home")||clicked.contains("home tab")||clicked.contains("home button")){
                    handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage)&&CadenceEnforcement.youtubeProductiveActive(this))openYoutubeSearch();},120L);
                }
            }
            if(type==AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED||type==AccessibilityEvent.TYPE_VIEW_SELECTED||
               type==AccessibilityEvent.TYPE_VIEW_CLICKED||type==AccessibilityEvent.TYPE_WINDOWS_CHANGED){
                handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);},220L);
            }
            if(!youtubeTickerScheduled){youtubeTickerScheduled=true;handler.postDelayed(youtubeTicker,350L);}
            updateYoutubeProductiveButton();
        }
        inspectAdvancedWindows();
    }'''
s=replace_method(s,"@Override public void onAccessibilityEvent(AccessibilityEvent e)",event)

connected=r'''    @Override protected void onServiceConnected(){
        super.onServiceConnected();
        wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        try{
            AccessibilityServiceInfo info=getServiceInfo();
            if(info!=null){
                info.eventTypes=AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED|
                    AccessibilityEvent.TYPE_WINDOWS_CHANGED|
                    AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED|
                    AccessibilityEvent.TYPE_VIEW_SCROLLED|
                    AccessibilityEvent.TYPE_VIEW_CLICKED|
                    AccessibilityEvent.TYPE_VIEW_SELECTED;
                info.flags|=AccessibilityServiceInfo.FLAG_REPORT_VIEW_IDS|
                    AccessibilityServiceInfo.FLAG_RETRIEVE_INTERACTIVE_WINDOWS;
                info.notificationTimeout=80;
                setServiceInfo(info);
            }
        }catch(Exception ex){android.util.Log.e("CadenceYouTube","Could not update accessibility event mask",ex);}
        handler.removeCallbacks(windowTicker);
        handler.post(windowTicker);
    }'''
s=replace_method(s,"@Override protected void onServiceConnected()",connected)

button=r'''    private void updateYoutubeProductiveButton(){
        if(!YOUTUBE.equals(foregroundPackage)){removeYoutubeProductiveButton();return;}
        if(wm==null)wm=(WindowManager)getSystemService(WINDOW_SERVICE);
        if(wm==null)return;
        boolean active=CadenceEnforcement.youtubeProductiveActive(this);
        if(youtubeProductiveButton instanceof TextView&&youtubeProductiveButton.getParent()!=null){
            TextView existing=(TextView)youtubeProductiveButton;
            existing.setVisibility(android.view.View.VISIBLE);
            existing.setText(active?"◈  PRODUCTIVE ON":"◈  PRODUCTIVE OFF");
            existing.setBackground(productivePillBackground(active));
            return;
        }
        youtubeProductiveButton=null;
        TextView pill=new TextView(this);
        pill.setText(active?"◈  PRODUCTIVE ON":"◈  PRODUCTIVE OFF");
        pill.setTextColor(0xfff4eaff);pill.setTextSize(10);
        pill.setTypeface(null,android.graphics.Typeface.BOLD);pill.setGravity(Gravity.CENTER);
        pill.setPadding(dp(15),dp(11),dp(15),dp(11));
        pill.setBackground(productivePillBackground(active));pill.setElevation(dp(10));pill.setClickable(true);
        pill.setOnClickListener(view->{
            boolean enabled=!CadenceEnforcement.youtubeProductiveActive(this);
            CadenceEnforcement.setYoutubeProductiveActive(this,enabled);
            updateYoutubeProductiveButton();
            if(enabled)handler.postDelayed(()->openYoutubeSearch(),180L);
        });
        WindowManager.LayoutParams lp=new WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,dp(44),
            WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE|
            WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL|
            WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
            PixelFormat.TRANSLUCENT);
        lp.gravity=Gravity.TOP|Gravity.RIGHT;lp.x=dp(14);lp.y=dp(92);
        try{wm.addView(pill,lp);youtubeProductiveButton=pill;}
        catch(Exception ex){
            android.util.Log.e("CadenceYouTube","Could not attach Productive Mode pill",ex);
            youtubeProductiveButton=null;
        }
    }'''
s=replace_method(s,"private void updateYoutubeProductiveButton()",button)

home=r'''    private boolean isYoutubeHomeSelected(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return false;
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);int seen=0;
        while(!q.isEmpty()&&seen++<1200){
            AccessibilityNodeInfo n=q.removeFirst();
            try{
                CharSequence tx=n.getText(),cd=n.getContentDescription();
                String label=((tx==null?"":tx.toString())+" "+(cd==null?"":cd.toString())).trim().toLowerCase(java.util.Locale.ROOT);
                String id=n.getViewIdResourceName();String rid=id==null?"":id.toLowerCase(java.util.Locale.ROOT);
                boolean selected=n.isSelected()||n.isChecked()||n.isActivated();
                if(selected&&((label.equals("home")||label.equals("home tab")||label.equals("home button"))||rid.contains("home")))return true;
                for(int i=0;i<n.getChildCount();i++){AccessibilityNodeInfo child=n.getChild(i);if(child!=null)q.addLast(child);}
            }catch(Exception ignored){}
        }
        return false;
    }'''
s=replace_method(s,"private boolean isYoutubeHomeSelected()",home)

approved=r'''    private boolean isApprovedYoutubeChannelVisible(){
        if(!YOUTUBE.equals(foregroundPackage))return false;
        java.util.Set<String> allowed=CadenceEnforcement.youtubeProductiveChannels(this);
        if(allowed.isEmpty())return false;
        String label=currentYoutubeChannelLabel();
        if(label==null||label.trim().isEmpty())return false;
        label=label.trim();
        String normalized=CadenceEnforcement.normalizeYoutubeChannel(label);
        for(String channel:allowed){
            if(channel==null||channel.isEmpty())continue;
            String saved=CadenceEnforcement.normalizeYoutubeChannel(channel);
            if(!normalized.isEmpty()&&normalized.equalsIgnoreCase(saved))return true;
            if(label.equalsIgnoreCase(saved))return true;
        }
        try{
            org.json.JSONObject metadata=new org.json.JSONObject(
                getSharedPreferences("youtube_productive_channel_meta_v1",MODE_PRIVATE).getString("items","{}"));
            for(String channel:allowed){
                org.json.JSONObject item=metadata.optJSONObject(channel);
                if(item==null)continue;
                String title=item.optString("title","").trim();
                if(!title.isEmpty()&&title.equalsIgnoreCase(label))return true;
            }
        }catch(Exception ignored){}
        return false;
    }'''
s=replace_method(s,"private boolean isApprovedYoutubeChannelVisible()",approved)

evaluate=r'''    private void evaluate(String pkg){
        if(pkg==null||pkg.isEmpty())return;
        if(YOUTUBE.equals(pkg)){
            boolean productive=CadenceEnforcement.youtubeProductiveActive(this);
            boolean shorts=isShortsPlayerVisible();
            if(productive){
                removeYoutubePrompt();
                if(shorts){
                    String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,true,false);
                    if(reason!=null)launchBlock(pkg,reason);
                    return;
                }
                if(isYoutubeWatchPage()){
                    boolean approved=isApprovedYoutubeChannelVisible();
                    String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,false,approved);
                    if(reason!=null)launchBlock(pkg,reason);
                    else{lastBlockedPackage="";lastBlockedReason="";}
                    return;
                }
                if(isYoutubeHomeSelected()){openYoutubeSearch();return;}
                lastBlockedPackage="";lastBlockedReason="";
                return;
            }
            removeYoutubePrompt();
            String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,shorts,false);
            if(reason!=null)launchBlock(pkg,reason);
            else{lastBlockedPackage="";lastBlockedReason="";}
            return;
        }
        if(!pkg.equals(foregroundPackage))return;
        String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,false,false);
        if(reason==null){lastBlockedPackage="";lastBlockedReason="";return;}
        launchBlock(pkg,reason);
    }'''
s=replace_method(s,"private void evaluate(String pkg)",evaluate)

xml=Path("app/src/main/res/xml/cadence_accessibility_service.xml")
xs=xml.read_text()
if "typeViewClicked" not in xs:
    xs=xs.replace("typeWindowContentChanged|typeViewScrolled",
                  "typeWindowContentChanged|typeViewScrolled|typeViewClicked|typeViewSelected")
xml.write_text(xs)

# Some YouTube renderer variants expose the channel image as avatar rather than thumbnail.
a=a.replace('org.json.JSONObject thumbnail=c.optJSONObject("thumbnail");',
            'org.json.JSONObject thumbnail=c.optJSONObject("thumbnail");if(thumbnail==null)thumbnail=c.optJSONObject("avatar");if(thumbnail==null)thumbnail=c.optJSONObject("channelThumbnail");',1)
a=a.replace('if(last!=null)thumb=last.optString("url","");',
            'if(last!=null)thumb=last.optString("url","");if(thumb.startsWith("//"))thumb="https:"+thumb;',1)

avatar=r'''    private void loadYoutubeAvatar(String url,android.widget.ImageView image,TextView fallback){
        if(url==null||url.trim().isEmpty())return;
        String imageUrl=url.trim().replace("&amp;","&");
        if(imageUrl.startsWith("//"))imageUrl="https:"+imageUrl;
        else if(imageUrl.startsWith("http://"))imageUrl="https://"+imageUrl.substring(7);
        final String requested=imageUrl;
        image.setTag(requested);image.setImageDrawable(null);
        fallback.setVisibility(android.view.View.VISIBLE);
        new Thread(()->{
            java.net.HttpURLConnection connection=null;
            try{
                java.net.URL target=new java.net.URL(requested);
                connection=(java.net.HttpURLConnection)target.openConnection();
                connection.setConnectTimeout(10000);connection.setReadTimeout(10000);
                connection.setInstanceFollowRedirects(true);
                connection.setRequestProperty("User-Agent","Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131.0.0.0 Mobile Safari/537.36");
                connection.setRequestProperty("Accept","image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8");
                connection.setRequestProperty("Referer","https://www.youtube.com/");
                connection.setRequestProperty("Accept-Encoding","identity");
                int status=connection.getResponseCode();
                if(status<200||status>=300)throw new java.io.IOException("thumbnail HTTP "+status);
                java.io.InputStream input=new java.io.BufferedInputStream(connection.getInputStream());
                java.io.ByteArrayOutputStream bytes=new java.io.ByteArrayOutputStream();
                byte[] buffer=new byte[8192];int count;
                while((count=input.read(buffer))!=-1)bytes.write(buffer,0,count);
                input.close();
                byte[] raw=bytes.toByteArray();
                android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeByteArray(raw,0,raw.length);
                if(bitmap==null)throw new java.io.IOException("thumbnail could not be decoded");
                image.post(()->{
                    if(requested.equals(image.getTag())){
                        image.setImageBitmap(bitmap);
                        fallback.setVisibility(android.view.View.GONE);
                    }
                });
            }catch(Exception ex){
                android.util.Log.w("CadenceYouTube","Channel avatar unavailable: "+requested,ex);
            }finally{if(connection!=null)connection.disconnect();}
        }).start();
    }'''
a=replace_method(a,"private void loadYoutubeAvatar(String url,android.widget.ImageView image,TextView fallback)",avatar)

A.write_text(a)
S.write_text(s)

g=Path("app/build.gradle")
gs=g.read_text()
gs=re.sub(r"versionCode\\s+\\d+","versionCode 113",gs,count=1)
gs=re.sub(r"versionName\\s+'[^']+'","versionName '1.13'",gs,count=1)
g.write_text(gs)

assert "TYPE_VIEW_CLICKED" in s and "TYPE_VIEW_SELECTED" in s
assert "enteringYoutube" in s
assert "youtubeProductiveButton.getParent()!=null" in s
assert "CadenceEnforcement.productiveBlockingReason(this,pkg,false,approved)" in s
assert "typeViewClicked" in xs and "typeViewSelected" in xs
assert "thumbnail could not be decoded" in a and "channelThumbnail" in a
print("PASS: overlay lifecycle, Home click events, approved-channel video enforcement and avatar fallback.")
