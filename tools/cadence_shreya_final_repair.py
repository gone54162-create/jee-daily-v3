from pathlib import Path

JAVA = Path('app/src/main/java/com/jeedaily/v3/CadenceActivity.java')
s = JAVA.read_text()

def replace_block(source, signature, replacement):
    start = source.index(signature)
    brace = source.index('{', start)
    depth = 0
    end = None
    for i in range(brace, len(source)):
        if source[i] == '{':
            depth += 1
        elif source[i] == '}':
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end is None:
        raise SystemExit('Block boundary missing: ' + signature)
    return source[:start] + replacement + source[end:]

old_destroy = '    @Override protected void onDestroy(){super.onDestroy();}'
new_destroy = '    @Override protected void onDestroy(){super.onDestroy();if(shreyaPlayer!=null){try{shreyaPlayer.release();}catch(Exception ignored){}shreyaPlayer=null;}}'
if old_destroy not in s:
    raise SystemExit('Activity cleanup anchor missing')
s = s.replace(old_destroy, new_destroy, 1)

voice_block = r'''    private android.media.MediaPlayer shreyaPlayer;
    private static final String SHREYA_VOICE_ENDPOINT = "https://shreya-voice-service.onrender.com/v1/speak";
    private void speakShreya(String text){
        if(text==null||text.trim().isEmpty())return;
        final String spoken=text.trim();
        new Thread(()->{java.io.File file=null;java.net.HttpURLConnection conn=null;try{
            conn=(java.net.HttpURLConnection)new java.net.URL(SHREYA_VOICE_ENDPOINT).openConnection();
            conn.setRequestMethod("POST");conn.setConnectTimeout(15000);conn.setReadTimeout(90000);conn.setDoOutput(true);
            conn.setRequestProperty("Content-Type","application/json; charset=utf-8");conn.setRequestProperty("Accept","audio/wav");
            org.json.JSONObject body=new org.json.JSONObject();body.put("text",spoken);
            byte[] data=body.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8);conn.setFixedLengthStreamingMode(data.length);
            try(java.io.OutputStream out=conn.getOutputStream()){out.write(data);}
            int code=conn.getResponseCode();String mime=conn.getContentType()==null?"":conn.getContentType().toLowerCase(java.util.Locale.ROOT);
            if(code<200||code>=300||!mime.contains("audio"))throw new java.io.IOException("Voice service response: HTTP "+code+" / "+mime);
            file=java.io.File.createTempFile("cadence-shreya-",".wav",getCacheDir());
            try(java.io.InputStream in=conn.getInputStream();java.io.FileOutputStream out=new java.io.FileOutputStream(file)){byte[] buf=new byte[8192];int n;while((n=in.read(buf))>0)out.write(buf,0,n);}
            if(file.length()<44)throw new java.io.IOException("Voice service returned an empty audio file");
            java.io.File ready=file;file=null;runOnUiThread(()->{try{
                if(shreyaPlayer!=null){try{shreyaPlayer.stop();}catch(Exception ignored){}shreyaPlayer.release();}
                shreyaPlayer=new android.media.MediaPlayer();shreyaPlayer.setDataSource(ready.getAbsolutePath());
                shreyaPlayer.setOnPreparedListener(android.media.MediaPlayer::start);
                shreyaPlayer.setOnCompletionListener(mp->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();});
                shreyaPlayer.setOnErrorListener((mp,w,e)->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();return true;});
                shreyaPlayer.prepareAsync();
            }catch(Exception e){ready.delete();}});
        }catch(Exception e){if(file!=null)file.delete();runOnUiThread(()->android.widget.Toast.makeText(this,"Shreya's voice service is temporarily unavailable. Check your connection and try again.",android.widget.Toast.LENGTH_LONG).show());}
        finally{if(conn!=null)conn.disconnect();}},"Cadence-Shreya-Neural-Voice").start();
    }
'''
start = s.index('    private android.media.MediaPlayer shreyaPlayer;')
end = s.index('    private String shreyaPageTitle(', start)
s = s[:start] + voice_block + s[end:]

pose_method = r'''    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        ShreyaMascotView character=new ShreyaMascotView(this,mood);
        frame.addView(character,new android.widget.FrameLayout.LayoutParams(-1,-1));
        String mark="guide".equals(mood)?"✦":"thinking".equals(mood)?"💭":"celebrate".equals(mood)?"🌟":"listen".equals(mood)?"💜":"✧";
        android.widget.TextView moodMark=txt(mark,12,0xfff0d7ff,true);moodMark.setGravity(Gravity.CENTER);moodMark.setBackground(bg(0xff4a3264,20));
        android.widget.FrameLayout.LayoutParams badge=new android.widget.FrameLayout.LayoutParams(dp(24),dp(24),Gravity.TOP|Gravity.RIGHT);badge.topMargin=dp(2);badge.rightMargin=dp(2);frame.addView(moodMark,badge);
        frame.setOnClickListener(v->character.nextPose());
        frame.setContentDescription("Shreya companion. Tap to change pose.");
        return frame;
    }
'''
s = replace_block(s, '    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){', pose_method)
s = replace_block(s, '    private View shreyaExpressionOverlay(String mood){', '')

mascot_class = r'''    private final class ShreyaMascotView extends View{
        private final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.Path path=new android.graphics.Path();
        private final android.graphics.RectF rect=new android.graphics.RectF();
        private final android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper());
        private final String mood;
        private final int[] sequence;
        private int poseIndex=0;
        private float phase=0f;
        private android.animation.ValueAnimator idle;
        private final Runnable thisCycle=this::advancePose;
        ShreyaMascotView(Context c,String mood){super(c);this.mood=mood;sequence=poseSequence(mood);setLayerType(View.LAYER_TYPE_SOFTWARE,null);setContentDescription("Shreya animated mascot");}
        private int[] poseSequence(String m){
            if("celebrate".equals(m))return new int[]{5,6,1};
            if("reassure".equals(m))return new int[]{0,7,1};
            if("concern".equals(m))return new int[]{4,2,3};
            if("reflective".equals(m))return new int[]{8,3,2};
            if("thinking".equals(m))return new int[]{2,3,2};
            if("listen".equals(m))return new int[]{3,8,4};
            if("curious".equals(m))return new int[]{3,7,2};
            if("explain".equals(m)||"guide".equals(m))return new int[]{4,1,6};
            if("wave".equals(m))return new int[]{1,0,6};
            if("surprised".equals(m))return new int[]{7,3,0};
            if("meditate".equals(m))return new int[]{8,0,8};
            if("welcome".equals(m))return new int[]{0,1,5};
            return new int[]{6,0,1};
        }
        private void advancePose(){poseIndex=(poseIndex+1)%sequence.length;invalidate();if(isAttachedToWindow())handler.postDelayed(thisCycle,2600L);}
        void nextPose(){poseIndex=(poseIndex+1)%sequence.length;invalidate();}
        @Override protected void onAttachedToWindow(){super.onAttachedToWindow();handler.removeCallbacks(thisCycle);handler.postDelayed(thisCycle,1800L);if(idle==null){idle=android.animation.ValueAnimator.ofFloat(0f,1f);idle.setDuration("celebrate".equals(mood)?1200L:2200L);idle.setRepeatCount(android.animation.ValueAnimator.INFINITE);idle.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidate();});idle.start();}else if(!idle.isStarted())idle.start();}
        @Override protected void onDetachedFromWindow(){handler.removeCallbacks(thisCycle);if(idle!=null)idle.cancel();super.onDetachedFromWindow();}
        private void fill(android.graphics.Canvas c,int color){p.setStyle(android.graphics.Paint.Style.FILL);p.setColor(color);p.setShader(null);p.clearShadowLayer();}
        private void circle(android.graphics.Canvas c,float x,float y,float r,int color){fill(c,color);c.drawCircle(x,y,r,p);}
        private void limb(android.graphics.Canvas c,float x1,float y1,float x2,float y2,float x3,float y3,float width){path.reset();path.moveTo(x1,y1);path.quadTo(x2,y2,x3,y3);p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeWidth(width);p.setStrokeCap(android.graphics.Paint.Cap.ROUND);p.setColor(0xff8243bd);p.setShader(new android.graphics.LinearGradient(x1,y1,x3,y3,0xffc18aff,0xff7135aa,android.graphics.Shader.TileMode.CLAMP));p.setShadowLayer(5,0,2,0x884d1b79);c.drawPath(path,p);p.setShader(null);p.clearShadowLayer();p.setStyle(android.graphics.Paint.Style.FILL);}
        private void star(android.graphics.Canvas c,float x,float y,float z){path.reset();for(int i=0;i<10;i++){double a=-Math.PI/2+i*Math.PI/5;float r=i%2==0?z:z*.42f;float xx=x+(float)Math.cos(a)*r,yy=y+(float)Math.sin(a)*r;if(i==0)path.moveTo(xx,yy);else path.lineTo(xx,yy);}path.close();fill(c,0xffffdcff);p.setShadowLayer(7,0,0,0xffd18cff);c.drawPath(path,p);p.clearShadowLayer();}
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);float scale=Math.min(getWidth()/220f,getHeight()/240f);if(scale<=0)return;
            c.save();c.translate((getWidth()-220f*scale)/2f,(getHeight()-240f*scale)/2f);c.scale(scale,scale);
            int pose=sequence[poseIndex];float bob=(float)Math.sin(phase*Math.PI*2)*3.5f;c.translate(0,bob);c.rotate((float)Math.sin(phase*Math.PI*2)*1.4f,110,140);
            fill(c,0x33200b35);rect.set(42,211,178,231);c.drawOval(rect,p);
            if(pose==8){limb(c,84,177,58,201,95,205,23);limb(c,137,177,162,201,125,205,23);}else{limb(c,91,183,84,202,82,214,23);limb(c,129,183,136,202,138,214,23);}
            p.setStyle(android.graphics.Paint.Style.FILL);p.setShader(new android.graphics.LinearGradient(62,112,159,207,0xffc28aff,0xff773ab5,android.graphics.Shader.TileMode.CLAMP));p.setShadowLayer(10,0,4,0x995b2592);rect.set(56,104,164,202);c.drawRoundRect(rect,48,48,p);p.setShader(null);p.clearShadowLayer();
            if(pose==1){limb(c,69,130,47,113,46,78,24);circle(c,46,77,12,0xffa96ce0);}
            else if(pose==2||pose==3){limb(c,70,133,53,116,82,91,23);circle(c,82,91,12,0xffb47be8);limb(c,150,133,165,151,155,166,20);}
            else if(pose==4){limb(c,66,133,43,122,28,137,22);circle(c,28,137,11,0xffb47be8);limb(c,154,133,177,122,192,137,22);circle(c,192,137,11,0xffb47be8);}
            else if(pose==5){limb(c,67,128,44,100,52,68,24);circle(c,52,67,12,0xffb47be8);limb(c,153,128,177,100,168,68,24);circle(c,168,67,12,0xffb47be8);}
            else if(pose==6){limb(c,66,137,43,150,48,168,22);limb(c,153,135,178,113,176,83,22);circle(c,176,79,12,0xffb47be8);}
            else if(pose==7){limb(c,68,130,52,112,75,91,22);circle(c,75,91,12,0xffb47be8);limb(c,152,130,168,112,145,91,22);circle(c,145,91,12,0xffb47be8);}
            else{limb(c,68,132,52,151,68,167,20);limb(c,152,132,168,151,152,167,20);}
            int[] curls={0xff66309b,0xff7839ae,0xff8b4bc0,0xff7134a5};
            for(int i=0;i<22;i++){double a=i*Math.PI*2/22.0;float x=110+(float)Math.cos(a)*68,y=83+(float)Math.sin(a)*62;circle(c,x,y,23,curls[i%4]);}
            p.setStyle(android.graphics.Paint.Style.FILL);p.setShader(new android.graphics.RadialGradient(91,70,85,new int[]{0xffe1b9ff,0xffaa69df,0xff8b4bc0},null,android.graphics.Shader.TileMode.CLAMP));rect.set(48,25,172,153);c.drawOval(rect,p);p.setShader(null);
            for(int i=0;i<7;i++)circle(c,56+i*18,39+(i%2)*8,17,curls[(i+1)%4]);
            boolean closed=pose==5||pose==6||pose==8;boolean surprised=pose==7;
            if(closed){p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeCap(android.graphics.Paint.Cap.ROUND);p.setStrokeWidth(4);p.setColor(0xff54206f);path.reset();path.moveTo(67,88);path.quadTo(79,75,91,88);c.drawPath(path,p);path.reset();path.moveTo(129,88);path.quadTo(141,75,153,88);c.drawPath(path,p);}
            else{
                fill(c,0xff35134f);c.drawOval(66,73,94,105,p);c.drawOval(126,73,154,105,p);
                circle(c,80,88,surprised?11:9,0xffa95cff);circle(c,140,88,surprised?11:9,0xffa95cff);circle(c,83,83,4,Color.WHITE);circle(c,143,83,4,Color.WHITE);
                p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeWidth(3);p.setColor(0xff53226f);path.reset();path.moveTo(66,67);path.quadTo(79,59,93,66);c.drawPath(path,p);path.reset();path.moveTo(127,66);path.quadTo(141,59,154,67);c.drawPath(path,p);
            }
            p.setStyle(android.graphics.Paint.Style.FILL);p.setColor(0x55f48bcf);c.drawOval(57,108,79,122,p);c.drawOval(141,108,163,122,p);
            p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeCap(android.graphics.Paint.Cap.ROUND);p.setStrokeWidth(3);p.setColor(0xff54206f);path.reset();
            if(surprised){rect.set(100,111,120,132);p.setStyle(android.graphics.Paint.Style.FILL);c.drawOval(rect,p);}
            else if(pose==2||pose==3){path.moveTo(99,121);path.quadTo(110,114,121,120);c.drawPath(path,p);}
            else{path.moveTo(91,116);path.quadTo(110,132,129,116);c.drawPath(path,p);}
            p.setStyle(android.graphics.Paint.Style.FILL);
            star(c,77,148,7);star(c,143,151,7);star(c,110,181,6);star(c,62,191,4);star(c,158,190,4);
            c.restore();
        }
    }
'''
s = replace_block(s, '    private final class ShreyaMascotView extends View{', mascot_class)

old = 'ImageView avatar=new ImageView(this);avatar.setImageResource(R.drawable.shreya_companion);avatar.setScaleType(ImageView.ScaleType.FIT_CENTER);avatar.setContentDescription("Companion avatar");\n        card.addView(avatar,new LinearLayout.LayoutParams(dp(82),dp(92)));'
new = 'android.widget.FrameLayout avatar=shreyaAvatarFrame(shreyaMoodForPage(target),82,92);\n        card.addView(avatar,new LinearLayout.LayoutParams(dp(82),dp(92)));'
if old not in s:
    raise SystemExit('Page-guide single-image anchor missing')
s = s.replace(old, new, 1)

old = 'ImageView splashCompanion=new ImageView(this);splashCompanion.setImageResource(R.drawable.shreya_companion);splashCompanion.setScaleType(ImageView.ScaleType.FIT_CENTER);splashCompanion.setAlpha(0f);splashCompanion.setScaleX(.72f);splashCompanion.setScaleY(.72f);splashCompanion.setContentDescription("Cadence companion");'
new = 'android.widget.FrameLayout splashCompanion=shreyaAvatarFrame("welcome",104,112);splashCompanion.setAlpha(0f);splashCompanion.setScaleX(.72f);splashCompanion.setScaleY(.72f);splashCompanion.setContentDescription("Cadence companion");'
if old not in s:
    raise SystemExit('Splash single-image anchor missing')
s = s.replace(old, new, 1)
old = 'android.widget.FrameLayout mascot=shreyaAvatarFrame("welcome",190,190);'
new = 'String[] onboardingMoods={"welcome","wave","thinking","curious","explain","thinking","curious","guide","celebrate"};android.widget.FrameLayout mascot=shreyaAvatarFrame(onboardingMoods[step],190,190);'
if old not in s:
    raise SystemExit('Onboarding pose anchor missing')
s = s.replace(old, new, 1)

old = 'LinearLayout words=new LinearLayout(this);words.setOrientation(LinearLayout.VERTICAL);words.addView(txt("What\'s up? Ask me about Cadence, your focus or how to use a feature.",14,WHITE,true),m(-1,-2,0,6,0,0));Button setupVoice=button("Set up natural voice");setupVoice.setOnClickListener(v->configureShreyaVoice());words.addView(setupVoice,m(-1,dp(36),0,dp(7),0,0));Button muteVoice=button(shreyaVoicePrefs().getBoolean("muted",false)?"Voice off":"Voice on");muteVoice.setOnClickListener(v->{boolean off=!shreyaVoicePrefs().getBoolean("muted",false);shreyaVoicePrefs().edit().putBoolean("muted",off).apply();muteVoice.setText(off?"Voice off":"Voice on");});words.addView(muteVoice,m(-1,dp(32),0,dp(4),0,0));head.addView(words,new LinearLayout.LayoutParams(0,-2,1));content.addView(head,m(-1,-2,0,0,0,13));'
new = 'LinearLayout words=new LinearLayout(this);words.setOrientation(LinearLayout.VERTICAL);words.addView(txt("What\'s up? Ask me about Cadence, your focus or how to use a feature.",14,WHITE,true),m(-1,-2,0,6,0,0));words.addView(txt("✦  NATURAL VOICE · ACTIVE",9,0xffc7a6ef,true),m(-1,-2,0,dp(8),0,0));head.addView(words,new LinearLayout.LayoutParams(0,-2,1));content.addView(head,m(-1,-2,0,0,0,13));'
if old not in s:
    raise SystemExit('Voice setup/mute controls anchor missing')
s = s.replace(old, new, 1)
old = 'mic.setOnClickListener(v->startShreyaListening(input,answer,mic));'
new = 'mic.setOnClickListener(v->startShreyaListening(input,answer,mic));speakShreya("Hi, I\'m Shreya. What\'s on your mind?");'
if old not in s:
    raise SystemExit('Assistant greeting anchor missing')
s = s.replace(old, new, 1)
old = 'TextView speech=txt(lines[step],14,0xffe1d9e9,false);'
new = 'if(prefs.getInt("spoken_step",-1)!=step){prefs.edit().putInt("spoken_step",step).apply();speakShreya(lines[step]);}\n        TextView speech=txt(lines[step],14,0xffe1d9e9,false);'
if old not in s:
    raise SystemExit('Onboarding voice anchor missing')
s = s.replace(old, new, 1)

for forbidden in ['R.drawable.shreya_companion','Set up natural voice','Voice off','configureShreyaVoice()','shreyaExpressionOverlay(']:
    if forbidden in s:
        raise SystemExit('Legacy Shreya implementation remains: ' + forbidden)
if 'https://shreya-voice-service.onrender.com/v1/speak' not in s or 'speakShreya(lines[step])' not in s:
    raise SystemExit('Default neural voice endpoint or onboarding speech missing')
JAVA.write_text(s)
print('Shreya repair applied: vector mascot with 9 expression/pose states, looping movement, automatic neural voice, no setup or mute controls.')
