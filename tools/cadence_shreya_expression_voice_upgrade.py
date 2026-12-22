from pathlib import Path
import re
p=Path('app/src/main/java/com/jeedaily/v3/CadenceActivity.java')
s=p.read_text()

# Add a face overlay that changes brows, eyelids and eye highlights while retaining the approved base character.
a='''        frame.addView(avatar,new android.widget.FrameLayout.LayoutParams(-1,-1));
        String mark='''
b='''        android.widget.FrameLayout character=new android.widget.FrameLayout(this);
        character.addView(avatar,new android.widget.FrameLayout.LayoutParams(-1,-1));
        frame.addView(character,new android.widget.FrameLayout.LayoutParams(-1,-1));
        // Subtle mood cues sit over the face without repainting the approved artwork.
        character.addView(shreyaExpressionOverlay(mood),new android.widget.FrameLayout.LayoutParams(-1,-1));
        String mark='''
if a not in s: raise SystemExit('avatar overlay anchor missing')
s=s.replace(a,b,1)
for old,new in [
    ('ofFloat(avatar,"translationY"','ofFloat(character,"translationY"'),
    ('ofFloat(avatar,"rotation"','ofFloat(character,"rotation"'),
    ('ofFloat(avatar,"scaleX"','ofFloat(character,"scaleX"'),
    ('ofFloat(avatar,"scaleY"','ofFloat(character,"scaleY"'),
    ('frame.setOnClickListener(v->{avatar.animate().cancel();avatar.setRotation(0f);avatar.setTranslationY(0f);avatar.animate().translationY(-dp(11)).rotation(4f).setDuration(180).withEndAction(()->avatar.animate().translationY(0f).rotation(0f).setDuration(260).start()).start();});',
     'frame.setOnClickListener(v->{character.animate().cancel();character.setRotation(0f);character.setTranslationY(0f);character.animate().translationY(-dp(11)).rotation(4f).setDuration(180).withEndAction(()->character.animate().translationY(0f).rotation(0f).setDuration(260).start()).start();});')
]:
    if old not in s: raise SystemExit('character motion anchor missing: '+old[:45])
    s=s.replace(old,new,1)
method=r"""
    private View shreyaExpressionOverlay(String mood){
        return new View(this){
            final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            final android.graphics.Path q=new android.graphics.Path();
            @Override protected void onDraw(android.graphics.Canvas c){
                super.onDraw(c);c.save();
                float sc=Math.min(getWidth()/185f,getHeight()/192f);
                c.translate((getWidth()-185f*sc)/2f,(getHeight()-192f*sc)/2f);c.scale(sc,sc);
                p.setStyle(android.graphics.Paint.Style.STROKE);
                p.setStrokeCap(android.graphics.Paint.Cap.ROUND);p.setStrokeJoin(android.graphics.Paint.Join.ROUND);
                p.setStrokeWidth(2.0f);p.setColor(0x99512b78);
                if("thinking".equals(mood)){
                    q.reset();q.moveTo(68,55);q.quadTo(78,49,89,54);c.drawPath(q,p);
                    q.reset();q.moveTo(103,54);q.quadTo(114,47,124,53);c.drawPath(q,p);
                    p.setStrokeWidth(1.7f);p.setColor(0x77512b78);
                    q.reset();q.moveTo(70,68);q.quadTo(78,64,86,68);c.drawPath(q,p);
                    q.reset();q.moveTo(105,67);q.quadTo(113,63,121,67);c.drawPath(q,p);
                }else if("listen".equals(mood)){
                    q.reset();q.moveTo(69,59);q.quadTo(78,54,88,59);c.drawPath(q,p);
                    q.reset();q.moveTo(103,59);q.quadTo(113,54,122,59);c.drawPath(q,p);
                }else if("celebrate".equals(mood)||"welcome".equals(mood)||"wave".equals(mood)){
                    p.setStrokeWidth(2.4f);
                    q.reset();q.moveTo(68,54);q.quadTo(78,43,89,52);c.drawPath(q,p);
                    q.reset();q.moveTo(102,52);q.quadTo(113,42,124,52);c.drawPath(q,p);
                }else if("curious".equals(mood)){
                    q.reset();q.moveTo(68,51);q.quadTo(78,42,89,51);c.drawPath(q,p);
                    q.reset();q.moveTo(103,56);q.quadTo(114,52,124,55);c.drawPath(q,p);
                }else if("concern".equals(mood)){
                    p.setStrokeWidth(2.2f);
                    q.reset();q.moveTo(68,49);q.quadTo(78,57,89,57);c.drawPath(q,p);
                    q.reset();q.moveTo(103,57);q.quadTo(114,57,124,49);c.drawPath(q,p);
                }else if("disappointed".equals(mood)){
                    p.setStrokeWidth(2.2f);
                    q.reset();q.moveTo(68,59);q.quadTo(78,52,89,56);c.drawPath(q,p);
                    q.reset();q.moveTo(103,56);q.quadTo(114,52,124,59);c.drawPath(q,p);
                }else if("reassure".equals(mood)){
                    q.reset();q.moveTo(68,55);q.quadTo(78,48,89,54);c.drawPath(q,p);
                    q.reset();q.moveTo(103,54);q.quadTo(114,48,124,55);c.drawPath(q,p);
                }else if("reflective".equals(mood)){
                    q.reset();q.moveTo(68,54);q.quadTo(78,50,89,55);c.drawPath(q,p);
                    q.reset();q.moveTo(103,55);q.quadTo(114,49,124,54);c.drawPath(q,p);
                }else if("explain".equals(mood)||"guide".equals(mood)){
                    q.reset();q.moveTo(68,56);q.quadTo(78,51,89,56);c.drawPath(q,p);
                    q.reset();q.moveTo(103,56);q.quadTo(114,51,124,56);c.drawPath(q,p);
                }else{
                    q.reset();q.moveTo(68,53);q.quadTo(78,47,89,53);c.drawPath(q,p);
                    q.reset();q.moveTo(103,53);q.quadTo(114,47,124,53);c.drawPath(q,p);
                }
                c.restore();
            }
        };
    }
"""
insert_at=s.rfind('\n}')
if insert_at < 0: raise SystemExit('CadenceActivity class closing brace missing')
s=s[:insert_at]+'\n'+method+'\n'+s[insert_at:]

# Neural voice client: secure HTTPS backend, MP3 response, no Android TTS fallback.
old='''    // Natural neural voice will be enabled only after a real voice provider is configured.
    // This intentionally has no Android system-TTS fallback.
    private void speakShreya(String text){ }'''
new=r"""    private android.media.MediaPlayer shreyaPlayer;
    private android.content.SharedPreferences shreyaVoicePrefs(){return getSharedPreferences("cadence_shreya_voice",MODE_PRIVATE);}
    private void speakShreya(String text){
        if(text==null||text.trim().isEmpty()||shreyaVoicePrefs().getBoolean("muted",false))return;
        String endpoint=shreyaVoicePrefs().getString("endpoint","https://shreya-voice-service.onrender.com/v1/speak").trim();if(!endpoint.startsWith("https://"))return;
        new Thread(()->{java.io.File file=null;java.net.HttpURLConnection conn=null;try{
            conn=(java.net.HttpURLConnection)new java.net.URL(endpoint).openConnection();conn.setRequestMethod("POST");conn.setConnectTimeout(12000);conn.setReadTimeout(45000);conn.setDoOutput(true);conn.setRequestProperty("Content-Type","application/json; charset=utf-8");conn.setRequestProperty("Accept","audio/wav");
            org.json.JSONObject body=new org.json.JSONObject();body.put("text",text);byte[] data=body.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8);conn.setFixedLengthStreamingMode(data.length);try(java.io.OutputStream out=conn.getOutputStream()){out.write(data);}
            int code=conn.getResponseCode();if(code<200||code>=300)throw new java.io.IOException("HTTP "+code);file=java.io.File.createTempFile("cadence-voice-",".wav",getCacheDir());try(java.io.InputStream in=conn.getInputStream();java.io.FileOutputStream out=new java.io.FileOutputStream(file)){byte[] buf=new byte[8192];int n;while((n=in.read(buf))>0)out.write(buf,0,n);}
            java.io.File ready=file;runOnUiThread(()->{try{if(shreyaPlayer!=null)shreyaPlayer.release();shreyaPlayer=new android.media.MediaPlayer();shreyaPlayer.setDataSource(ready.getAbsolutePath());shreyaPlayer.setOnPreparedListener(android.media.MediaPlayer::start);shreyaPlayer.setOnCompletionListener(mp->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();});shreyaPlayer.setOnErrorListener((mp,w,e)->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();return true;});shreyaPlayer.prepareAsync();}catch(Exception e){ready.delete();}});file=null;
        }catch(Exception e){if(file!=null)file.delete();runOnUiThread(()->android.widget.Toast.makeText(this,"Natural voice is unavailable. Text still works.",android.widget.Toast.LENGTH_SHORT).show());}finally{if(conn!=null)conn.disconnect();}},"Cadence-Neural-Voice").start();
    }
    private void configureShreyaVoice(){
        EditText field=new EditText(this);field.setSingleLine(true);field.setHint("https://shreya-voice-service.onrender.com/v1/speak");field.setText(shreyaVoicePrefs().getString("endpoint",""));field.setTextColor(WHITE);
        LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);box.setPadding(dp(18),dp(8),dp(18),dp(4));box.addView(txt("Use an HTTPS neural-voice backend. Keep provider API keys on the server, never in this app.",12,MUTED,false));box.addView(field,m(-1,dp(48),0,dp(8),0,0));
        new android.app.AlertDialog.Builder(this).setTitle("Natural voice setup").setView(box).setNegativeButton("Cancel",null).setPositiveButton("Save",(d,w)->{String u=field.getText().toString().trim();if(!u.startsWith("https://")){android.widget.Toast.makeText(this,"A valid HTTPS endpoint is required.",android.widget.Toast.LENGTH_LONG).show();return;}shreyaVoicePrefs().edit().putString("endpoint",u).apply();speakShreya("Hi. I'm here to help you make your time count.");}).show();
    }"""
if old not in s: raise SystemExit('voice stub anchor missing')
s=s.replace(old,new,1)

# Add setup + mute controls beside the companion, and speak only explicit user-requested replies.
a='''words.addView(txt("What's up? Ask me about Cadence, your focus or how to use a feature.",14,WHITE,true),m(-1,-2,0,6,0,0));head.addView(words,new LinearLayout.LayoutParams(0,-2,1));content.addView(head,m(-1,-2,0,0,0,13));'''
b='''words.addView(txt("What's up? Ask me about Cadence, your focus or how to use a feature.",14,WHITE,true),m(-1,-2,0,6,0,0));Button setupVoice=button("Set up natural voice");setupVoice.setOnClickListener(v->configureShreyaVoice());words.addView(setupVoice,m(-1,dp(36),0,dp(7),0,0));Button muteVoice=button(shreyaVoicePrefs().getBoolean("muted",false)?"Voice off":"Voice on");muteVoice.setOnClickListener(v->{boolean off=!shreyaVoicePrefs().getBoolean("muted",false);shreyaVoicePrefs().edit().putBoolean("muted",off).apply();muteVoice.setText(off?"Voice off":"Voice on");});words.addView(muteVoice,m(-1,dp(32),0,dp(4),0,0));head.addView(words,new LinearLayout.LayoutParams(0,-2,1));content.addView(head,m(-1,-2,0,0,0,13));'''
if a not in s: raise SystemExit('voice UI anchor missing')
s=s.replace(a,b,1)
a='''send.setOnClickListener(v->{String q=input.getText().toString().trim();if(q.isEmpty())return;String a=shreyaLocalReply(q);shreyaSaveTurn(q,a);answer.setText(shreyaConversationText());input.setText("");});'''
b='''send.setOnClickListener(v->{String q=input.getText().toString().trim();if(q.isEmpty())return;String a=shreyaLocalReply(q);shreyaSaveTurn(q,a);answer.setText(shreyaConversationText());input.setText("");speakShreya(a);});'''
if a not in s: raise SystemExit('assistant reply speech anchor missing')
s=s.replace(a,b,1)
a='''card.addView(copy,new LinearLayout.LayoutParams(0,-2,1));content.addView(card,1,m(-1,-2,0,0,0,13));'''
b='''card.addView(copy,new LinearLayout.LayoutParams(0,-2,1));content.addView(card,1,m(-1,-2,0,0,0,13));speakShreya(shreyaPageDescription(target));'''
if a not in s: raise SystemExit('page guide speech anchor missing')
s=s.replace(a,b,1)

p.write_text(s)
manifest=Path('app/src/main/AndroidManifest.xml');m=manifest.read_text()
if 'android.permission.INTERNET' not in m:
    pos=m.find('>',m.find('<manifest'))+1;m=m[:pos]+'\n    <uses-permission android:name="android.permission.INTERNET" />'+m[pos:]
manifest.write_text(m)
g=Path('app/build.gradle');t=g.read_text();t=re.sub(r'versionCode\s+\d+','versionCode 32',t,count=1);t=re.sub(r"versionName\s+'[^']+'","versionName '1.31'",t,count=1);g.write_text(t)
if 'character.addView(avatar' not in p.read_text() or 'configureShreyaVoice()' not in p.read_text() or 'android.speech.tts.TextToSpeech' in p.read_text(): raise SystemExit('Shreya expression/voice verification failed')
print('Shreya expression and HTTPS neural voice client applied.')
