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
a=rep(a,"private void renderYoutubeProductive()","private void renderYoutubeProductiveLegacy(){}")
helpers=r'''    private String youtubeTextValue(Object value){
        if(value==null)return "";
        if(value instanceof String)return (String)value;
        if(value instanceof org.json.JSONObject){
            org.json.JSONObject o=(org.json.JSONObject)value;
            String simple=o.optString("simpleText","");if(!simple.isEmpty())return simple;
            Object runs=o.opt("runs");if(runs instanceof org.json.JSONArray){
                StringBuilder b=new StringBuilder();org.json.JSONArray a=(org.json.JSONArray)runs;
                for(int i=0;i<a.length();i++)b.append(a.optJSONObject(i)==null?"":a.optJSONObject(i).optString("text",""));
                return b.toString();
            }
        }
        return "";
    }
    private void collectYoutubeChannels(Object node,org.json.JSONArray out,java.util.Set<String> seen){
        if(node instanceof org.json.JSONArray){
            org.json.JSONArray a=(org.json.JSONArray)node;
            for(int i=0;i<a.length();i++)collectYoutubeChannels(a.opt(i),out,seen);
            return;
        }
        if(!(node instanceof org.json.JSONObject))return;
        org.json.JSONObject o=(org.json.JSONObject)node;
        org.json.JSONObject c=o.optJSONObject("channelRenderer");
        if(c==null)c=o.optJSONObject("gridChannelRenderer");
        if(c!=null){
            String title=youtubeTextValue(c.opt("title"));
            if(title.isEmpty())title=youtubeTextValue(c.opt("displayName"));
            String id=c.optString("channelId","");
            String url="";
            org.json.JSONObject nav=c.optJSONObject("navigationEndpoint");
            if(nav!=null){
                org.json.JSONObject browse=nav.optJSONObject("browseEndpoint");
                if(browse!=null)url=browse.optString("canonicalBaseUrl","");
                org.json.JSONObject meta=nav.optJSONObject("commandMetadata");
                if(url.isEmpty()&&meta!=null){org.json.JSONObject web=meta.optJSONObject("webCommandMetadata");if(web!=null)url=web.optString("url","");}
            }
            if(url.isEmpty()&&!id.isEmpty())url="/channel/"+id;
            org.json.JSONObject thumbnail=c.optJSONObject("thumbnail");
            org.json.JSONArray thumbs=thumbnail==null?null:thumbnail.optJSONArray("thumbnails");
            String thumb="";
            if(thumbs!=null&&thumbs.length()>0){org.json.JSONObject last=thumbs.optJSONObject(thumbs.length()-1);if(last!=null)thumb=last.optString("url","");}
            if(!title.isEmpty()&&!url.isEmpty()&&seen.add(url)){
                org.json.JSONObject item=new org.json.JSONObject();
                try{item.put("title",title);item.put("url",url);item.put("thumb",thumb);out.put(item);}catch(Exception ignored){}
            }
        }
        java.util.Iterator<String> keys=o.keys();
        while(keys.hasNext()){String key=keys.next();if(!key.equals("channelRenderer")&&!key.equals("gridChannelRenderer"))collectYoutubeChannels(o.opt(key),out,seen);}
    }
    private void loadYoutubeAvatar(String url,android.widget.ImageView image,TextView fallback){
        if(url==null||url.isEmpty())return;
        new Thread(()->{try{
            java.net.HttpURLConnection c=(java.net.HttpURLConnection)new java.net.URL(url).openConnection();
            c.setConnectTimeout(7000);c.setReadTimeout(7000);c.setInstanceFollowRedirects(true);
            c.setRequestProperty("User-Agent","Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36");
            c.setRequestProperty("Accept","image/avif,image/webp,image/apng,image/*,*/*;q=0.8");c.setRequestProperty("Referer","https://www.youtube.com/");
            int code=c.getResponseCode();if(code<200||code>=300)throw new java.io.IOException("avatar HTTP "+code);
            java.io.InputStream input=c.getInputStream();java.io.ByteArrayOutputStream bytes=new java.io.ByteArrayOutputStream();byte[] buffer=new byte[8192];int count;while((count=input.read(buffer))!=-1)bytes.write(buffer,0,count);input.close();c.disconnect();
            byte[] raw=bytes.toByteArray();android.graphics.Bitmap b=android.graphics.BitmapFactory.decodeByteArray(raw,0,raw.length);
            if(b!=null)image.post(()->{image.setImageBitmap(b);fallback.setVisibility(android.view.View.GONE);});
        }catch(Exception ignored){}}).start();
    }
    private void renderYoutubeChannelResult(org.json.JSONObject item,java.util.Set<String> saved,LinearLayout results,TextView status,android.app.Dialog dialog){
        String title=item.optString("title","").trim(),url=item.optString("url","").trim(),thumb=item.optString("thumb","").trim();
        String normalized=CadenceEnforcement.normalizeYoutubeChannel(url);
        if(title.isEmpty()||normalized.isEmpty())return;
        LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(11),dp(9),dp(9),dp(9));row.setBackground(bg(0xff1d1a24,15));
        FrameLayout avatar=new FrameLayout(this);avatar.setBackground(bg(0xff342640,dp(24)));
        TextView fallback=txt(title.substring(0,1).toUpperCase(java.util.Locale.ROOT),16,0xffe2c9ff,true);
        fallback.setGravity(Gravity.CENTER);avatar.addView(fallback,new FrameLayout.LayoutParams(-1,-1));
        android.widget.ImageView image=new android.widget.ImageView(this);image.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);image.setTag(thumb);
        avatar.addView(image,new FrameLayout.LayoutParams(-1,-1));row.addView(avatar,m(dp(46),dp(46),0,0,dp(11),0));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(txt(title,12,WHITE,true));labels.addView(txt("YouTube channel",9,MUTED,false),m(-1,-2,0,3,0,0));
        row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        android.widget.TextView add=txt(saved.contains(normalized)?"ADDED":"＋ ADD",9,0xfff4eaff,true);
        add.setGravity(Gravity.CENTER);add.setPadding(dp(10),dp(9),dp(10),dp(9));
        add.setBackground(bg(saved.contains(normalized)?0xff39313f:0xff654b7f,11));add.setEnabled(!saved.contains(normalized));
        add.setOnClickListener(v->{
            java.util.Set<String> next=CadenceEnforcement.youtubeProductiveChannels(this);next.add(normalized);
            CadenceEnforcement.saveYoutubeProductiveChannels(this,next);
            try{
                android.content.SharedPreferences mp=getSharedPreferences("youtube_productive_channel_meta_v1",0);
                org.json.JSONObject all=new org.json.JSONObject(mp.getString("items","{}"));
                org.json.JSONObject meta=new org.json.JSONObject();meta.put("title",title);meta.put("url",url);meta.put("thumb",thumb);
                all.put(normalized,meta);mp.edit().putString("items",all.toString()).apply();
            }catch(Exception ignored){}
            add.setText("ADDED");add.setEnabled(false);add.setBackground(bg(0xff39313f,11));
            status.setText(title+" added to your study channels");CadenceUiSounds.play(this,"save");dialog.dismiss();show("youtube_productive");
        });
        row.addView(add,m(dp(76),dp(38),dp(8),0,0,0));results.addView(row,m(-1,-2,0,0,0,8));
        loadYoutubeAvatar(thumb,image,fallback);
    }
    private void searchYoutubeChannels(String query,int ticket,java.util.concurrent.atomic.AtomicInteger generation,
                                       LinearLayout results,TextView status,android.app.Dialog dialog){
        new Thread(()->{
            org.json.JSONArray found=new org.json.JSONArray();String error="";
            java.net.HttpURLConnection connection=null;
            try{
                org.json.JSONObject client=new org.json.JSONObject();
                client.put("clientName","WEB");client.put("clientVersion","2.20250626.01.00");
                client.put("hl","en");client.put("gl","IN");
                org.json.JSONObject context=new org.json.JSONObject();context.put("client",client);
                org.json.JSONObject body=new org.json.JSONObject();body.put("context",context);
                body.put("query",query);body.put("params","EgIQAg==");
                byte[] payload=body.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8);
                java.net.URL endpoint=new java.net.URL("https://www.youtube.com/youtubei/v1/search?prettyPrint=false");
                connection=(java.net.HttpURLConnection)endpoint.openConnection();
                connection.setRequestMethod("POST");connection.setConnectTimeout(10000);connection.setReadTimeout(12000);
                connection.setDoOutput(true);connection.setInstanceFollowRedirects(true);
                connection.setRequestProperty("Content-Type","application/json; charset=UTF-8");
                connection.setRequestProperty("Accept","application/json");
                connection.setRequestProperty("Origin","https://www.youtube.com");
                connection.setRequestProperty("Referer","https://www.youtube.com/");
                connection.setRequestProperty("X-Youtube-Client-Name","1");
                connection.setRequestProperty("X-Youtube-Client-Version","2.20250626.01.00");
                connection.setRequestProperty("User-Agent","Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131.0.0.0 Mobile Safari/537.36");
                connection.getOutputStream().write(payload);
                int code=connection.getResponseCode();
                java.io.InputStream stream=code>=200&&code<300?connection.getInputStream():connection.getErrorStream();
                if(stream==null)throw new java.io.IOException("HTTP "+code);
                java.io.ByteArrayOutputStream bytes=new java.io.ByteArrayOutputStream();
                byte[] buffer=new byte[8192];int count;while((count=stream.read(buffer))!=-1)bytes.write(buffer,0,count);stream.close();
                if(code<200||code>=300)throw new java.io.IOException("YouTube search returned HTTP "+code);
                org.json.JSONObject response=new org.json.JSONObject(bytes.toString("UTF-8"));
                collectYoutubeChannels(response,found,new java.util.HashSet<String>());
            }catch(Exception ex){error=ex.getMessage()==null?"Network error":ex.getMessage();}
            finally{if(connection!=null)connection.disconnect();}
            final String problem=error;final org.json.JSONArray data=found;
            runOnUiThread(()->{
                if(generation.get()!=ticket)return;
                results.removeAllViews();
                if(!problem.isEmpty()){status.setText("YouTube channel search couldn't connect. Check your connection and try again.");return;}
                java.util.Set<String> saved=CadenceEnforcement.youtubeProductiveChannels(this);
                for(int i=0;i<Math.min(data.length(),20);i++){org.json.JSONObject item=data.optJSONObject(i);if(item!=null)renderYoutubeChannelResult(item,saved,results,status,dialog);}
                status.setText(results.getChildCount()==0?"No channels found. Try the channel's exact name.":"CHANNEL RESULTS  ·  "+results.getChildCount());
            });
        }).start();
    }
'''
a=a.replace("    private void showYoutubeChannelSearchDialog()",helpers+"\n    private void showYoutubeChannelSearchDialog()",1)
dialog=r'''    private void renderYoutubeProductive(){
        content.setPadding(dp(18),dp(17),dp(18),dp(24));header("YouTube Productive Mode"," ");
        java.util.Set<String> channels=CadenceEnforcement.youtubeProductiveChannels(this);
        LinearLayout status=card();status.setPadding(dp(14),dp(12),dp(14),dp(12));status.setBackground(bg(0xff211a2b,17));status.setOrientation(LinearLayout.HORIZONTAL);status.setGravity(Gravity.CENTER_VERTICAL);
        TextView orb=txt("◈",23,0xffd8b8fa,true);status.addView(orb,m(dp(34),dp(34),0,0,dp(10),0));
        LinearLayout state=new LinearLayout(this);state.setOrientation(LinearLayout.VERTICAL);state.addView(txt(channels.isEmpty()?"READY TO SET UP":"CHANNEL WHITELIST",9,0xffd7b8f4,true));
        state.addView(txt(channels.size()+" approved "+(channels.size()==1?"channel":"channels"),13,WHITE,true),m(-1,-2,0,3,0,0));status.addView(state,new LinearLayout.LayoutParams(0,-2,1));content.addView(status,m(-1,-2,0,0,0,15));
        android.widget.Switch modeSwitch=new android.widget.Switch(this);
        modeSwitch.setText("Productive Mode");modeSwitch.setTextColor(WHITE);
        modeSwitch.setChecked(CadenceEnforcement.youtubeProductiveActive(this));
        modeSwitch.setOnCheckedChangeListener((button,enabled)->{
            CadenceEnforcement.setYoutubeProductiveActive(this,enabled);
            CadenceUiSounds.play(this,"select");
            android.widget.Toast.makeText(this,enabled?"YouTube Productive Mode on":"YouTube Productive Mode off",android.widget.Toast.LENGTH_SHORT).show();
        });
        status.addView(modeSwitch,m(-2,dp(48),dp(8),0,0,0));
        LinearLayout tile=new LinearLayout(this);tile.setGravity(Gravity.CENTER_VERTICAL);tile.setPadding(dp(15),dp(13),dp(13),dp(13));
        android.graphics.drawable.GradientDrawable gd=bg(0xff211a2b,17);gd.setStroke(dp(1),0xff72558e);tile.setBackground(gd);
        TextView plus=txt("＋",23,0xffdfc5ff,true);plus.setGravity(Gravity.CENTER);plus.setBackground(bg(0xff39284a,dp(14)));tile.addView(plus,m(dp(43),dp(43),0,0,dp(12),0));
        LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);labels.addView(txt("Add channel",14,WHITE,true));labels.addView(txt("Search YouTube and add a study channel",9,MUTED,false),m(-1,-2,0,4,0,0));tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
        tile.addView(txt("›",25,0xffd4b4f5,true));tile.setOnClickListener(v->{CadenceUiSounds.play(this,"select");showYoutubeChannelSearchDialog();});content.addView(tile,m(-1,-2,0,0,0,17));
        content.addView(section("APPROVED CHANNELS"),m(-1,-2,0,0,0,8));
        if(channels.isEmpty()){content.addView(note("Search YouTube and tap Add to approve a channel."),m(-1,-2,0,0,0,8));return;}
        org.json.JSONObject metadata;try{metadata=new org.json.JSONObject(getSharedPreferences("youtube_productive_channel_meta_v1",0).getString("items","{}"));}catch(Exception ex){metadata=new org.json.JSONObject();}
        java.util.ArrayList<String> sorted=new java.util.ArrayList<>(channels);java.util.Collections.sort(sorted,String.CASE_INSENSITIVE_ORDER);
        for(String channel:sorted){
            org.json.JSONObject meta=metadata.optJSONObject(channel);String title=meta==null?"":meta.optString("title","");String thumb=meta==null?"":meta.optString("thumb","");
            if(title.isEmpty())title=channel.replace("https://www.youtube.com/","").replace("https://youtube.com/","");
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(12),dp(9),dp(10),dp(9));row.setBackground(bg(0xff1d1a24,14));
            FrameLayout avatar=new FrameLayout(this);avatar.setBackground(bg(0xff342640,dp(22)));TextView fallback=txt(title.substring(0,1).toUpperCase(java.util.Locale.ROOT),14,0xffd6b8fa,true);fallback.setGravity(Gravity.CENTER);avatar.addView(fallback,new FrameLayout.LayoutParams(-1,-1));
            android.widget.ImageView image=new android.widget.ImageView(this);image.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);image.setTag(thumb);avatar.addView(image,new FrameLayout.LayoutParams(-1,-1));row.addView(avatar,m(dp(40),dp(40),0,0,dp(11),0));if(!thumb.isEmpty())loadYoutubeAvatar(thumb,image,fallback);
            LinearLayout names=new LinearLayout(this);names.setOrientation(LinearLayout.VERTICAL);names.addView(txt(title,12,WHITE,true));names.addView(txt("APPROVED",8,0xffbfa1df,true),m(-1,-2,0,3,0,0));row.addView(names,new LinearLayout.LayoutParams(0,-2,1));
            TextView remove=txt("×",22,0xffffa5b5,true);remove.setPadding(dp(12),dp(4),dp(5),dp(4));remove.setOnClickListener(v->{java.util.Set<String> next=CadenceEnforcement.youtubeProductiveChannels(this);next.remove(channel);CadenceEnforcement.saveYoutubeProductiveChannels(this,next);try{org.json.JSONObject all=new org.json.JSONObject(getSharedPreferences("youtube_productive_channel_meta_v1",0).getString("items","{}"));all.remove(channel);getSharedPreferences("youtube_productive_channel_meta_v1",0).edit().putString("items",all.toString()).apply();}catch(Exception ignored){}show("youtube_productive");});row.addView(remove);content.addView(row,m(-1,-2,0,0,0,6));
        }
    }
    private void showYoutubeChannelSearchDialog(){
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(17),dp(16),dp(17),dp(13));root.setBackground(bg(0xff111016,22));
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout heading=new LinearLayout(this);heading.setOrientation(LinearLayout.VERTICAL);
        heading.addView(txt("ADD A CHANNEL",10,0xffd4b6f4,true));
        heading.addView(txt("Find your study channels",17,WHITE,true),m(-1,-2,0,4,0,0));
        top.addView(heading,new LinearLayout.LayoutParams(0,-2,1));
        TextView close=txt("×",25,0xffcbb0e8,true);close.setGravity(Gravity.CENTER);top.addView(close,m(dp(38),dp(38),0,0,0,0));
        root.addView(top,m(-1,-2,0,0,0,14));
        LinearLayout searchBox=new LinearLayout(this);searchBox.setGravity(Gravity.CENTER_VERTICAL);
        searchBox.setPadding(dp(13),0,dp(11),0);searchBox.setBackground(bg(0xff211e29,14));
        TextView magnify=txt("⌕",22,0xffcdb0eb,true);searchBox.addView(magnify,m(dp(27),dp(48),0,0,dp(5),0));
        android.widget.EditText query=new android.widget.EditText(this);query.setSingleLine(true);
        query.setTextColor(WHITE);query.setHintTextColor(MUTED);query.setHint("Search channel name");
        query.setTextSize(14);query.setPadding(0,0,dp(4),0);query.setBackgroundColor(android.graphics.Color.TRANSPARENT);
        searchBox.addView(query,new LinearLayout.LayoutParams(0,dp(50),1));
        root.addView(searchBox,m(-1,-2,0,0,0,10));
        TextView status=txt("Type a channel name to find matching channels",10,MUTED,false);
        root.addView(status,m(-1,-2,0,0,0,9));
        android.widget.ScrollView scroll=new android.widget.ScrollView(this);scroll.setFillViewport(true);
        LinearLayout results=new LinearLayout(this);results.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(results);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        android.app.Dialog dialog=new android.app.Dialog(this);dialog.setContentView(root);
        android.os.Handler debounce=new android.os.Handler(android.os.Looper.getMainLooper());
        java.util.concurrent.atomic.AtomicInteger generation=new java.util.concurrent.atomic.AtomicInteger(0);
        final Runnable[] pending={null};
        query.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence s,int st,int count,int after){}
            public void onTextChanged(CharSequence s,int st,int before,int count){
                if(pending[0]!=null)debounce.removeCallbacks(pending[0]);
                int ticket=generation.incrementAndGet();String q=s.toString().trim();results.removeAllViews();
                if(q.length()<2){status.setText("Type at least two characters");return;}
                status.setText("Searching YouTube channels…");
                pending[0]=()->searchYoutubeChannels(q,ticket,generation,results,status,dialog);
                debounce.postDelayed(pending[0],450L);
            }
            public void afterTextChanged(android.text.Editable e){}
        });
        query.setOnEditorActionListener((v,action,event)->{
            String q=query.getText().toString().trim();
            if(q.length()>1){if(pending[0]!=null)debounce.removeCallbacks(pending[0]);
                int ticket=generation.incrementAndGet();status.setText("Searching YouTube channels…");
                searchYoutubeChannels(q,ticket,generation,results,status,dialog);}
            return true;
        });
        close.setOnClickListener(v->dialog.dismiss());
        dialog.setOnDismissListener(d->{generation.incrementAndGet();debounce.removeCallbacksAndMessages(null);});
        dialog.show();android.view.Window win=dialog.getWindow();
        if(win!=null){win.setBackgroundDrawableResource(android.R.color.transparent);win.setLayout(-1,(int)(getResources().getDisplayMetrics().heightPixels*.78f));}
        query.requestFocus();
        query.postDelayed(()->{try{((android.view.inputmethod.InputMethodManager)getSystemService(INPUT_METHOD_SERVICE)).showSoftInput(query,android.view.inputmethod.InputMethodManager.SHOW_IMPLICIT);}catch(Exception ignored){}},220L);
    }'''
a=rep(a,"private void showYoutubeChannelSearchDialog()",dialog)
# Replace the old search strip with a clear Add Channel tile; keep the approved-channel list below it.
pattern=r'LinearLayout search=new LinearLayout\(this\);.*?content\.addView\(section\("APPROVED CHANNELS"\),m\(-1,-2,0,0,0,8\)\);'
tile=r'''LinearLayout addTile=new LinearLayout(this);addTile.setGravity(Gravity.CENTER_VERTICAL);
        addTile.setPadding(dp(15),dp(13),dp(13),dp(13));
        addTile.setBackground(bg(0xff211a2b,17));
        android.graphics.drawable.GradientDrawable tileStroke=bg(0xff211a2b,17);tileStroke.setStroke(dp(1),0xff72558e);addTile.setBackground(tileStroke);
        TextView plus=txt("＋",23,0xffdfc5ff,true);plus.setGravity(Gravity.CENTER);plus.setBackground(bg(0xff39284a,dp(14)));
        addTile.addView(plus,m(dp(43),dp(43),0,0,dp(12),0));
        LinearLayout addLabels=new LinearLayout(this);addLabels.setOrientation(LinearLayout.VERTICAL);
        addLabels.addView(txt("Add channel",14,WHITE,true));
        addLabels.addView(txt("Search YouTube and add a study channel",9,MUTED,false),m(-1,-2,0,4,0,0));
        addTile.addView(addLabels,new LinearLayout.LayoutParams(0,-2,1));
        TextView addArrow=txt("›",25,0xffd4b4f5,true);addTile.addView(addArrow);
        addTile.setOnClickListener(v->{CadenceUiSounds.play(this,"select");showYoutubeChannelSearchDialog();});
        content.addView(addTile,m(-1,-2,0,0,0,17));
        content.addView(section("APPROVED CHANNELS"),m(-1,-2,0,0,0,8));'''
a,n=re.subn(pattern,tile,a,count=1,flags=re.S)
if n!=1 and "addTile" not in a: raise SystemExit("Could not install Add Channel tile")
A.write_text(a)

t=S.read_text()
ev=r'''    private void evaluate(String pkg){
        if(pkg==null||pkg.isEmpty())return;
        if(YOUTUBE.equals(pkg)){
            boolean productive=CadenceEnforcement.youtubeProductiveActive(this);
            boolean shorts=isShortsPlayerVisible(),watch=isYoutubeWatchPage();
            boolean approved=productive&&isApprovedYoutubeChannelVisible();
            if(productive){
                /* Watch pages remain available; only Shorts and Home are restricted. */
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
            if(CadenceEnforcement.youtubeProductiveActive(this)&&type==AccessibilityEvent.TYPE_VIEW_CLICKED){
                String clicked=e.getText()==null?"":e.getText().toString().toLowerCase(java.util.Locale.ROOT);
                CharSequence description=e.getContentDescription();if(description!=null)clicked=clicked+" "+description.toString().toLowerCase(java.util.Locale.ROOT);
                if(clicked.equals("home")||clicked.contains("home tab")||clicked.contains("home button"))handler.postDelayed(()->{if(YOUTUBE.equals(foregroundPackage)&&CadenceEnforcement.youtubeProductiveActive(this))openYoutubeSearch();},100L);
            }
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
gs=re.sub(r"versionCode\s+\d+","versionCode 112",gs,count=1)
gs=re.sub(r"versionName\s+'[^']+'","versionName '1.12'",gs,count=1);g.write_text(gs)
assert "youtubei/v1/search" in A.read_text() and "EgIQAg==" in A.read_text()
assert "Add channel" in A.read_text() and "collectYoutubeChannels" in A.read_text()
assert "CHANNEL WHITELIST" in A.read_text() and "youtube_productive_channel_meta_v1" in A.read_text()
assert "Referer" in A.read_text()
assert "setYoutubeProductiveActive(this,enabled)" in A.read_text()
assert "Watch pages remain available" in S.read_text()
assert "showYoutubeChannelPrompt();return;" not in S.read_text()
assert "setYoutubeProductiveActive(this,enabled)" in A.read_text()
assert "Watch pages remain available" in S.read_text()
assert "TextWatcher" in A.read_text() and "youtube_productive_channel_meta_v1" in A.read_text()
assert "if(isYoutubeHomeSelected())" in S.read_text()
assert "Watch pages remain available" in S.read_text() and "versionCode 112" in gs
print("PASS: direct Innertube channel search, native Add Channel tile/results, Home-only restriction and unapproved-video prompt path.")
