from pathlib import Path
import re
R=Path("app/src/main/java/com/jeedaily/v3")
A=R/"CadenceActivity.java"; S=R/"CadenceAccessibilityService.java"
def rep(src,sig,new):
    st=src.index(sig); b=src.index("{",st); d=0; q=None; esc=False; lc=bc=False; i=b
    while i<len(src):
        c=src[i]; n=src[i+1] if i+1<len(src) else ""
        if lc:
            if c=="\n": lc=False
        elif bc:
            if c=="*" and n=="/": bc=False; i+=1
        elif q:
            if esc: esc=False
            elif c=="\\": esc=True
            elif c==q: q=None
        elif c=="/" and n=="/": lc=True; i+=1
        elif c=="/" and n=="*": bc=True; i+=1
        elif c in ("'",'"'): q=c
        elif c=="{": d+=1
        elif c=="}":
            d-=1
            if d==0:return src[:st]+new+src[i+1:]
        i+=1
    raise RuntimeError("unclosed "+sig)

a=A.read_text()
a=a.replace("Add the channels you use for learning. Everything else stays restricted.",
"Find study channels, add them here, and keep your YouTube Home feed out of the way.")
dialog=r'''    private void showYoutubeChannelSearchDialog(){
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16),dp(15),dp(16),dp(12));root.setBackground(bg(0xff111016,20));
        root.addView(txt("ADD STUDY CHANNELS",10,0xffcbb0e8,true),m(-1,-2,0,0,0,10));
        android.widget.EditText query=new android.widget.EditText(this);
        query.setSingleLine(true);query.setTextColor(WHITE);query.setHintTextColor(MUTED);
        query.setHint("Search channels");query.setTextSize(14);query.setPadding(dp(13),0,dp(8),0);
        query.setBackground(bg(0xff211e29,13));root.addView(query,m(-1,dp(48),0,0,0,8));
        TextView status=txt("Start typing a channel name",10,MUTED,false);
        root.addView(status,m(-1,-2,0,dp(3),0,8));
        android.widget.ScrollView scroll=new android.widget.ScrollView(this);
        LinearLayout results=new LinearLayout(this);results.setOrientation(LinearLayout.VERTICAL);
        LinearLayout savedChannels=new LinearLayout(this);savedChannels.setOrientation(LinearLayout.VERTICAL);
        try{
            android.content.SharedPreferences mp=getSharedPreferences("youtube_productive_channel_meta_v1",0);
            org.json.JSONObject all=new org.json.JSONObject(mp.getString("items","{}"));
            java.util.Iterator<String> keys=all.keys();
            if(keys.hasNext())savedChannels.addView(txt("YOUR STUDY CHANNELS",9,0xffcbb0e8,true),m(-1,-2,0,dp(4),0,7));
            while(keys.hasNext()){
                String key=keys.next();org.json.JSONObject meta=all.optJSONObject(key);if(meta==null)continue;
                String savedTitle=meta.optString("title",key),savedThumb=meta.optString("thumb","");
                LinearLayout savedRow=new LinearLayout(this);savedRow.setGravity(Gravity.CENTER_VERTICAL);
                savedRow.setPadding(dp(9),dp(7),dp(9),dp(7));savedRow.setBackground(bg(0xff191620,12));
                android.widget.ImageView savedAvatar=new android.widget.ImageView(this);
                savedAvatar.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
                savedAvatar.setBackground(bg(0xff342640,dp(22)));
                savedRow.addView(savedAvatar,m(dp(36),dp(36),0,0,dp(9),0));
                TextView initial=txt(savedTitle.substring(0,1).toUpperCase(java.util.Locale.ROOT),14,0xffe2c9ff,true);
                initial.setGravity(Gravity.CENTER);initial.setBackground(bg(0xff342640,dp(22)));
                savedAvatar.setImageDrawable(initial.getBackground());
                savedRow.addView(txt(savedTitle,11,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
                savedRow.addView(txt("ADDED",8,0xffcbb0e8,true));
                savedChannels.addView(savedRow,m(-1,-2,0,0,0,5));
                if(!savedThumb.isEmpty())new Thread(()->{try{
                    java.net.HttpURLConnection cc=(java.net.HttpURLConnection)new java.net.URL(savedThumb).openConnection();
                    cc.setConnectTimeout(4500);cc.setReadTimeout(4500);java.io.InputStream ii=cc.getInputStream();
                    android.graphics.Bitmap bb=android.graphics.BitmapFactory.decodeStream(ii);ii.close();cc.disconnect();
                    if(bb!=null)savedAvatar.post(()->savedAvatar.setImageBitmap(bb));
                }catch(Exception ignored){}}).start();
            }
        }catch(Exception ignored){}
        if(savedChannels.getChildCount()>0)root.addView(savedChannels,m(-1,-2,0,0,0,8));
        scroll.addView(results);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        android.app.Dialog dialog=new android.app.Dialog(this);dialog.setContentView(root);
        android.webkit.WebView scraper=new android.webkit.WebView(this);
        scraper.setVisibility(android.view.View.INVISIBLE);scraper.setAlpha(0.01f);
        root.addView(scraper,new LinearLayout.LayoutParams(1,1));
        scraper.getSettings().setJavaScriptEnabled(true);
        scraper.getSettings().setDomStorageEnabled(true);scraper.getSettings().setLoadsImagesAutomatically(false);
        scraper.addJavascriptInterface(new Object(){
            @android.webkit.JavascriptInterface public void onResults(String raw){
                runOnUiThread(()->{
                    results.removeAllViews();
                    try{
                        org.json.JSONArray items=new org.json.JSONArray(raw);
                        java.util.Set<String> saved=CadenceEnforcement.youtubeProductiveChannels(CadenceActivity.this);
                        if(items.length()==0){status.setText("No matching channels yet. Try a shorter name.");return;}
                        status.setText("CHANNEL SUGGESTIONS");
                        for(int ix=0;ix<Math.min(items.length(),12);ix++){
                            org.json.JSONObject item=items.optJSONObject(ix);if(item==null)continue;
                            String title=item.optString("title","").trim(),url=item.optString("url","").trim(),thumb=item.optString("thumb","").trim();
                            String normalized=CadenceEnforcement.normalizeYoutubeChannel(url);
                            if(title.isEmpty()||normalized.isEmpty())continue;
                            LinearLayout row=new LinearLayout(CadenceActivity.this);row.setGravity(Gravity.CENTER_VERTICAL);
                            row.setPadding(dp(9),dp(8),dp(8),dp(8));row.setBackground(bg(0xff1d1a24,14));
                            android.widget.ImageView avatar=new android.widget.ImageView(CadenceActivity.this);
                            avatar.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
                            avatar.setBackground(bg(0xff342640,dp(24)));row.addView(avatar,m(dp(44),dp(44),0,0,dp(10),0));
                            TextView fallback=txt(title.substring(0,1).toUpperCase(java.util.Locale.ROOT),16,0xffe2c9ff,true);
                            fallback.setGravity(Gravity.CENTER);fallback.setBackground(bg(0xff342640,dp(24)));
                            avatar.setImageDrawable(fallback.getBackground());
                            LinearLayout labels=new LinearLayout(CadenceActivity.this);labels.setOrientation(LinearLayout.VERTICAL);
                            labels.addView(txt(title,12,WHITE,true));labels.addView(txt(normalized,9,MUTED,false),m(-1,-2,0,3,0,0));
                            row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
                            android.widget.Button add=new android.widget.Button(CadenceActivity.this);
                            boolean already=saved.contains(normalized);add.setText(already?"ADDED":"ADD");add.setAllCaps(false);
                            add.setTextSize(10);add.setTextColor(0xfff4eaff);add.setEnabled(!already);
                            add.setBackground(bg(already?0xff39313f:0xff654b7f,11));
                            add.setOnClickListener(v->{
                                java.util.Set<String> next=CadenceEnforcement.youtubeProductiveChannels(CadenceActivity.this);
                                next.add(normalized);CadenceEnforcement.saveYoutubeProductiveChannels(CadenceActivity.this,next);
                                try{
                                    android.content.SharedPreferences mp=getSharedPreferences("youtube_productive_channel_meta_v1",0);
                                    org.json.JSONObject all=new org.json.JSONObject(mp.getString("items","{}"));
                                    org.json.JSONObject meta=new org.json.JSONObject();meta.put("title",title);meta.put("url",url);meta.put("thumb",thumb);
                                    all.put(normalized,meta);mp.edit().putString("items",all.toString()).apply();
                                }catch(Exception ignored){}
                                add.setText("ADDED");add.setEnabled(false);status.setText(title+" added to your study channels");
                                CadenceUiSounds.play(CadenceActivity.this,"save");
                            });
                            row.addView(add,m(dp(70),dp(38),dp(8),0,0,0));results.addView(row,m(-1,-2,0,0,0,7));
                            if(!thumb.isEmpty()){
                                new Thread(()->{try{
                                    java.net.HttpURLConnection c=(java.net.HttpURLConnection)new java.net.URL(thumb).openConnection();
                                    c.setConnectTimeout(5000);c.setReadTimeout(5000);java.io.InputStream in=c.getInputStream();
                                    android.graphics.Bitmap bm=android.graphics.BitmapFactory.decodeStream(in);in.close();c.disconnect();
                                    if(bm!=null)avatar.post(()->avatar.setImageBitmap(bm));
                                }catch(Exception ignored){}}).start();
                            }
                        }
                    }catch(Exception ex){status.setText("Couldn't load channel suggestions. Try again.");}
                });
            }
        },"CadenceSearch");
        scraper.setWebViewClient(new android.webkit.WebViewClient(){
            @Override public void onPageFinished(android.webkit.WebView view,String url){
                String js="(function(){try{var out=[],seen={};function val(x){if(!x)return '';if(typeof x==='string')return x;if(x.simpleText)return x.simpleText;if(x.runs)return x.runs.map(function(r){return r.text||''}).join('');return '';}function walk(o){if(!o||typeof o!=='object')return;if(Array.isArray(o)){o.forEach(walk);return;}['channelRenderer','gridChannelRenderer'].forEach(function(k){var c=o[k];if(c){var title=val(c.title)||val(c.displayName),id=c.channelId||'',ep=c.navigationEndpoint&&c.navigationEndpoint.commandMetadata&&c.navigationEndpoint.commandMetadata.webCommandMetadata,u=ep&&ep.url?ep.url:(c.navigationEndpoint&&c.navigationEndpoint.browseEndpoint&&c.navigationEndpoint.browseEndpoint.canonicalBaseUrl)||'';if(!u&&id)u='/channel/'+id;var th=c.thumbnail&&c.thumbnail.thumbnails,img=th&&th.length?th[th.length-1].url:'';if(title&&u&&!seen[u]){seen[u]=1;out.push({title:title,url:u,thumb:img});}}});Object.keys(o).forEach(function(k){if(k!=='channelRenderer'&&k!=='gridChannelRenderer')walk(o[k]);});}if(window.ytInitialData)walk(window.ytInitialData);document.querySelectorAll('ytd-channel-renderer,ytm-compact-channel-renderer,ytd-grid-channel-renderer').forEach(function(n){var l=n.querySelector('a[href*=\"/@\"],a[href*=\"/channel/\"],a[href*=\"/c/\"],a[href*=\"/user/\"]');if(!l)return;var im=n.querySelector('img'),title=(n.querySelector('#channel-title')||n.querySelector('yt-formatted-string')||l).textContent||'',u=l.href||l.getAttribute('href')||'',th=im?(im.src||im.getAttribute('data-src')||''):'';title=title.trim();if(title&&u&&!seen[u]){seen[u]=1;out.push({title:title,url:u,thumb:th});}});window.CadenceSearch.onResults(JSON.stringify(out));}catch(e){window.CadenceSearch.onResults('[]');}})();";
                view.postDelayed(()->view.evaluateJavascript(js,null),700L);
            }
        });
        android.os.Handler debounce=new android.os.Handler(android.os.Looper.getMainLooper());
        final Runnable[] pending={null};
        query.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence s,int st,int count,int after){}
            public void onTextChanged(CharSequence s,int st,int before,int count){
                if(pending[0]!=null)debounce.removeCallbacks(pending[0]);
                String q=s.toString().trim();results.removeAllViews();
                if(q.length()<2){status.setText("Start typing a channel name");return;}
                status.setText("Finding channels…");
                pending[0]=()->scraper.loadUrl("https://www.youtube.com/results?search_query="+android.net.Uri.encode(q));
                debounce.postDelayed(pending[0],450L);
            }
            public void afterTextChanged(android.text.Editable e){}
        });
        query.setOnEditorActionListener((v,action,event)->{
            String q=query.getText().toString().trim();if(q.length()>1){
                if(pending[0]!=null)debounce.removeCallbacks(pending[0]);
                status.setText("Finding channels…");
                scraper.loadUrl("https://www.youtube.com/results?search_query="+android.net.Uri.encode(q)+"&sp=EgIQAg%3D%3D");
            }return true;
        });
        dialog.setOnDismissListener(d->{debounce.removeCallbacksAndMessages(null);scraper.stopLoading();scraper.destroy();});
        dialog.show();android.view.Window win=dialog.getWindow();
        if(win!=null){win.setBackgroundDrawableResource(android.R.color.transparent);win.setLayout(-1,(int)(getResources().getDisplayMetrics().heightPixels*.84f));}
    }'''
a=rep(a,"private void showYoutubeChannelSearchDialog()",dialog);A.write_text(a)

t=S.read_text()
ev=r'''    private void evaluate(String pkg){
        if(pkg==null||pkg.isEmpty())return;
        if(YOUTUBE.equals(pkg)){
            boolean productive=CadenceEnforcement.youtubeProductiveActive(this);
            boolean shorts=isShortsPlayerVisible(),watch=isYoutubeWatchPage();
            boolean approved=productive&&isApprovedYoutubeChannelVisible();
            if(productive){
                if(watch){if(approved)removeYoutubePrompt();else showYoutubeChannelPrompt();return;}
                removeYoutubePrompt();
                if(shorts){
                    String sr=CadenceEnforcement.productiveBlockingReason(this,pkg,true,false);
                    if(sr!=null)launchBlock(pkg,sr);return;
                }
                if(isYoutubeHomeSelected()){openYoutubeSearch();return;}
                lastBlockedPackage="";lastBlockedReason="";return;
            }
            removeYoutubePrompt();
            String nr=CadenceEnforcement.productiveBlockingReason(this,pkg,shorts,false);
            if(nr!=null)launchBlock(pkg,nr);else{lastBlockedPackage="";lastBlockedReason="";}
            return;
        }
        if(!pkg.equals(foregroundPackage))return;
        String reason=CadenceEnforcement.productiveBlockingReason(this,pkg,false,false);
        if(reason==null){lastBlockedPackage="";lastBlockedReason="";return;}
        launchBlock(pkg,reason);
    }
    private void launchBlock(String packageName,String reason){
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
t=rep(t,"private void evaluate(String pkg)",ev)
event=r'''    @Override public void onAccessibilityEvent(AccessibilityEvent e){
        if(e==null||e.getPackageName()==null)return;
        String pkg=e.getPackageName().toString();int type=e.getEventType();
        if(pkg.equals(getPackageName())){
            // Accessibility overlay events are reported under Cadence package.
            // Do not tear down the YouTube pill in response: that caused its blink loop.
            inspectAdvancedWindows();return;
        }
        if(pkg.equals("com.android.systemui")||pkg.contains("inputmethod")||pkg.contains("keyboard"))return;
        if(type==AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED&&!pkg.equals(foregroundPackage)){
            foregroundPackage=pkg;
            if(YOUTUBE.equals(pkg)){
                updateYoutubeProductiveButton();
                if(!youtubeTickerScheduled){youtubeTickerScheduled=true;handler.postDelayed(youtubeTicker,500L);}
                handler.postDelayed(()->evaluate(YOUTUBE),450L);
            }else{
                handler.removeCallbacks(youtubeTicker);youtubeTickerScheduled=false;
                removeYoutubeProductiveButton();removeYoutubePrompt();
                if(CadenceEnforcement.shouldMonitor(this,pkg))handler.postDelayed(()->evaluate(pkg),220L);
                else evaluate(pkg);
            }
        }
        if(YOUTUBE.equals(foregroundPackage)&&YOUTUBE.equals(pkg)){
            if(type==AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED||type==AccessibilityEvent.TYPE_VIEW_SELECTED||
               type==AccessibilityEvent.TYPE_VIEW_CLICKED||type==AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED)
                handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage))evaluate(YOUTUBE);},220L);
            if(!youtubeTickerScheduled){youtubeTickerScheduled=true;handler.postDelayed(youtubeTicker,500L);}
            updateYoutubeProductiveButton();
        }
        inspectAdvancedWindows();
    }'''
t=rep(t,"@Override public void onAccessibilityEvent(AccessibilityEvent e)",event)
if "private boolean isYoutubeHomeSelected()" not in t:
    helper=r'''    private boolean isYoutubeHomeSelected(){
        AccessibilityNodeInfo root=null;try{root=getRootInActiveWindow();}catch(Exception ignored){}
        if(root==null)return false;
        java.util.ArrayDeque<AccessibilityNodeInfo> q=new java.util.ArrayDeque<>();q.add(root);int seen=0;
        while(!q.isEmpty()&&seen++<1000){
            AccessibilityNodeInfo n=q.removeFirst();
            try{
                CharSequence tx=n.getText(),cd=n.getContentDescription();
                String label=((tx==null?"":tx.toString())+" "+(cd==null?"":cd.toString())).trim().toLowerCase(java.util.Locale.ROOT);
                String id=n.getViewIdResourceName();String rid=id==null?"":id.toLowerCase(java.util.Locale.ROOT);
                if((label.equals("home")||label.equals("home tab")||label.equals("home button")||rid.contains("home"))&&n.isSelected())return true;
                for(int i=0;i<n.getChildCount();i++){AccessibilityNodeInfo c=n.getChild(i);if(c!=null)q.addLast(c);}
            }catch(Exception ignored){}
        }
        return false;
    }
'''
    anchor="    private boolean isHomeLauncher("
    if anchor not in t:raise SystemExit("No insertion point for Home detector")
    t=t.replace(anchor,helper+"\n"+anchor,1)
S.write_text(t)
g=Path("app/build.gradle");gs=g.read_text()
gs=re.sub(r"versionCode\s+\d+","versionCode 111",gs,count=1)
gs=re.sub(r"versionName\s+'[^']+'","versionName '1.11'",gs,count=1);g.write_text(gs)
assert "TextWatcher" in A.read_text() and "youtube_productive_channel_meta_v1" in A.read_text()
assert "TextWatcher" in A.read_text() and "youtube_productive_channel_meta_v1" in A.read_text()
assert "root.addView(scraper,new LinearLayout.LayoutParams(1,1))" in A.read_text()
assert "if(isYoutubeHomeSelected())" in S.read_text()
assert "if(watch)" in S.read_text() and "versionCode 111" in gs
print("PASS: debounced channel-only suggestions, saved channel metadata, Home-only restriction and unapproved-video prompt path.")
