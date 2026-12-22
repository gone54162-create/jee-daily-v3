from pathlib import Path
import re

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()

def replace_method(src, signature, replacement):
    start = src.index(signature)
    brace = src.index("{", start)
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[:start] + replacement + src[i + 1:]
    raise SystemExit("Method boundary missing: " + signature)

# Keep Shreya's original approved artwork and animate the full character.
avatar = r"""    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        ImageView avatar=new ImageView(this);
        avatar.setImageResource(R.drawable.shreya_companion);
        avatar.setScaleType(ImageView.ScaleType.FIT_CENTER);
        avatar.setAdjustViewBounds(true);
        avatar.setContentDescription("Shreya companion");
        // Keep the base artwork and mood-specific face overlay in one animated container.
        android.widget.FrameLayout character=new android.widget.FrameLayout(this);
        character.addView(avatar,new android.widget.FrameLayout.LayoutParams(-1,-1));
        View expression=shreyaExpressionOverlay(mood);
        expression.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        character.addView(expression,new android.widget.FrameLayout.LayoutParams(-1,-1));
        frame.addView(character,new android.widget.FrameLayout.LayoutParams(-1,-1));
        android.widget.TextView moodMark=txt("guide".equals(mood)?"✦":"thinking".equals(mood)?"💭":"celebrate".equals(mood)?"🌟":"listen".equals(mood)?"💜":"✧",12,0xfff0d7ff,true);
        moodMark.setGravity(Gravity.CENTER);moodMark.setBackground(bg(0xff4a3264,20));
        android.widget.FrameLayout.LayoutParams badge=new android.widget.FrameLayout.LayoutParams(dp(24),dp(24),Gravity.TOP|Gravity.RIGHT);
        badge.topMargin=dp(2);badge.rightMargin=dp(2);frame.addView(moodMark,badge);
        android.animation.ObjectAnimator lift,tilt,squash,stretch;
        if("celebrate".equals(mood)||"welcome".equals(mood)||"wave".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(12),0f,-dp(6),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",0f,-7f,0f,7f,0f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.06f,.98f,1.04f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.94f,1.03f,.97f,1f);
        }else if("thinking".equals(mood)||"curious".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(3),-dp(1),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-6f,-2f,-6f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,.985f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.025f,1f);
        }else if("explain".equals(mood)||"guide".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(7),0f,-dp(3),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-3f,3f,-3f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.025f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.985f,1f);
        }else if("concern".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(2),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-1.5f,1.5f,0f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,.995f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.012f,1f);
        }else if("reflective".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(2),-dp(1),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-2f,-.5f,-2f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,.992f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.018f,1f);
        }else if("reassure".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(4),0f,-dp(2),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-1.5f,1.5f,-1.5f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.018f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.992f,1f);
        }else{
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(3),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-2f,2f,-2f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.012f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.018f,1f);
        }
        long duration="celebrate".equals(mood)?950L:"thinking".equals(mood)?2800L:"reflective".equals(mood)?3100L:"concern".equals(mood)?2500L:"reassure".equals(mood)?2200L:1900L;
        android.animation.AnimatorSet motion=new android.animation.AnimatorSet();
        for(android.animation.Animator a:new android.animation.Animator[]{lift,tilt,squash,stretch}){
            ((android.animation.ValueAnimator)a).setDuration(duration);
            ((android.animation.ValueAnimator)a).setRepeatCount(android.animation.ValueAnimator.INFINITE);
            ((android.animation.ValueAnimator)a).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        }
        motion.playTogether(lift,tilt,squash,stretch);motion.start();
        frame.setContentDescription("Shreya companion with animated movement");
        return frame;
    }"""

voice = r"""    private void speakShreya(String text){
        if(text==null||text.trim().isEmpty()||shreyaVoiceBusy)return;
        final String spoken=text.trim();lastShreyaSpeech=spoken;shreyaVoiceBusy=true;
        if(shreyaVoiceStatusView!=null)runOnUiThread(()->shreyaVoiceStatusView.setText("✦  NEURAL VOICE · CONNECTING"));
        new Thread(()->{
            java.io.File file=null;java.net.HttpURLConnection conn=null;Exception last=null;
            try{
                for(int attempt=0;attempt<2;attempt++){
                    try{
                        conn=(java.net.HttpURLConnection)new java.net.URL(SHREYA_VOICE_ENDPOINT).openConnection();
                        conn.setRequestMethod("POST");conn.setConnectTimeout(90000);conn.setReadTimeout(180000);conn.setDoOutput(true);conn.setUseCaches(false);
                        conn.setRequestProperty("Content-Type","application/json; charset=utf-8");conn.setRequestProperty("Accept","audio/wav, application/octet-stream");
                        org.json.JSONObject body=new org.json.JSONObject();body.put("text",spoken);
                        byte[] data=body.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8);conn.setFixedLengthStreamingMode(data.length);
                        try(java.io.OutputStream out=conn.getOutputStream()){out.write(data);out.flush();}
                        int code=conn.getResponseCode();String mime=conn.getContentType()==null?"":conn.getContentType().toLowerCase(java.util.Locale.ROOT);
                        if(code<200||code>=300||(!mime.contains("audio")&&!mime.contains("octet-stream")))throw new java.io.IOException("Voice endpoint returned HTTP "+code+" ("+mime+")");
                        file=java.io.File.createTempFile("cadence-shreya-",".wav",getCacheDir());
                        try(java.io.InputStream in=conn.getInputStream();java.io.FileOutputStream out=new java.io.FileOutputStream(file)){byte[] buf=new byte[8192];int n;while((n=in.read(buf))>0)out.write(buf,0,n);out.getFD().sync();}
                        if(file.length()<44)throw new java.io.IOException("Voice endpoint returned an empty audio file");
                        last=null;break;
                    }catch(Exception e){last=e;if(file!=null){file.delete();file=null;}if(attempt==0){try{Thread.sleep(1800L);}catch(InterruptedException ignored){Thread.currentThread().interrupt();break;}}}
                    finally{if(conn!=null){conn.disconnect();conn=null;}}
                }
                if(last!=null||file==null)throw last!=null?last:new java.io.IOException("No audio returned");
                java.io.File ready=file;file=null;
                runOnUiThread(()->{
                    try{
                        if(shreyaPlayer!=null){try{shreyaPlayer.stop();}catch(Exception ignored){}shreyaPlayer.release();}
                        if(android.os.Build.VERSION.SDK_INT>=26){
                            android.media.AudioAttributes attrs=new android.media.AudioAttributes.Builder().setUsage(android.media.AudioAttributes.USAGE_ASSISTANCE_ACCESSIBILITY).setContentType(android.media.AudioAttributes.CONTENT_TYPE_SPEECH).build();
                            shreyaPlayer=new android.media.MediaPlayer();shreyaPlayer.setAudioAttributes(attrs);
                        }else{shreyaPlayer=new android.media.MediaPlayer();shreyaPlayer.setAudioStreamType(android.media.AudioManager.STREAM_MUSIC);}
                        shreyaPlayer.setVolume(1f,1f);shreyaPlayer.setDataSource(ready.getAbsolutePath());
                        shreyaPlayer.setOnPreparedListener(mp->{if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  NEURAL VOICE · PLAYING");mp.start();});
                        shreyaPlayer.setOnCompletionListener(mp->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  NEURAL VOICE · READY");});
                        shreyaPlayer.setOnErrorListener((mp,w,e)->{mp.release();if(shreyaPlayer==mp)shreyaPlayer=null;ready.delete();if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  AUDIO FAILED · TAP TO RETRY");return true;});
                        shreyaPlayer.prepareAsync();
                    }catch(Exception e){ready.delete();if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  AUDIO FAILED · TAP TO RETRY");}
                    finally{shreyaVoiceBusy=false;}
                });
            }catch(Exception e){
                if(file!=null)file.delete();
                runOnUiThread(()->{shreyaVoiceBusy=false;if(shreyaVoiceStatusView!=null)shreyaVoiceStatusView.setText("✦  VOICE UNAVAILABLE · TAP TO RETRY");});
            }finally{if(conn!=null)conn.disconnect();}
        },"Cadence-Shreya-Neural-Voice").start();
    }"""

s=replace_method(s,"    private android.widget.FrameLayout shreyaAvatarFrame(",avatar)
if "private volatile boolean shreyaVoiceBusy=false;" not in s:
    s=s.replace("    private android.media.MediaPlayer shreyaPlayer;","    private android.media.MediaPlayer shreyaPlayer;\n    private volatile boolean shreyaVoiceBusy=false;",1)
if "private TextView shreyaVoiceStatusView;" not in s:
    s=s.replace("    private android.media.MediaPlayer shreyaPlayer;","    private android.media.MediaPlayer shreyaPlayer;\n    private TextView shreyaVoiceStatusView;",1)
if 'private String lastShreyaSpeech="";' not in s:
    s=s.replace("    private android.media.MediaPlayer shreyaPlayer;","    private android.media.MediaPlayer shreyaPlayer;\n    private String lastShreyaSpeech=\"\";",1)
s=replace_method(s,"    private void speakShreya(",voice)

# Give the first-run interview a spoken, retryable introduction.
s=s.replace("I'm going to ask a few specific questions, then connect your answers into a practical focus plan. No judgement and no fake productivity maths.","Hi, I'm Shreya, your Cadence companion. I'll ask a few questions, understand your phone habits, and help build a practical focus plan. No judgement and no fake productivity maths.",1)
speech_anchor="        TextView speech=txt(lines[step],14,0xffe1d9e9,false);"
speech_retry="        TextView speech=txt(lines[step],14,0xffe1d9e9,false); TextView voiceState=txt(\"✦  SHREYA · NEURAL VOICE · TAP TO RETRY\",9,0xffc7a6ef,true);shreyaVoiceStatusView=voiceState;voiceState.setGravity(Gravity.CENTER);voiceState.setOnClickListener(v->speakShreya(lastShreyaSpeech));box.addView(voiceState,m(-1,-2,0,dp(2),0,10));"
if speech_anchor in s and "SHREYA · NEURAL VOICE · TAP TO RETRY" not in s:
    s=s.replace(speech_anchor,speech_retry,1)
if "speakShreya(lines[step]);" not in s:
    s=s.replace(speech_retry,"        if(prefs.getInt(\"spoken_step\",-1)!=step){speakShreya(lines[step]);prefs.edit().putInt(\"spoken_step\",step).apply();}\n"+speech_retry,1)

# Keep the required onboarding answers mandatory; Usage Access itself remains optional.
next_old = """        Button next=button(step==0?"Let's begin":step==8?"Build my focus plan":"Continue");next.setOnClickListener(v->{CadenceUiSounds.play(this,step==8?"complete":"select");if(step==8){prefs.edit().putBoolean("completed",true).putInt("step",9).apply();show("focus");}else{prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");}});"""
next_new = """        Button next=button(step==0?"Let's begin":step==8?"Build my focus plan":"Continue");next.setOnClickListener(v->{
            String required=step==1?"phone_time":step==2?"distraction":step==3?"distraction_time":step==4?"study_goal":step==5?"phone_pattern":step==6?"return_time":"";
            if(!required.isEmpty()&&prefs.getString(required,"").trim().isEmpty()){android.widget.Toast.makeText(this,"Choose an answer before continuing.",android.widget.Toast.LENGTH_SHORT).show();return;}
            CadenceUiSounds.play(this,step==8?"complete":"select");
            if(step==8){prefs.edit().putBoolean("completed",true).putInt("step",9).apply();show("focus");}
            else{prefs.edit().putInt("step",step+1).apply();show("shreya_onboarding");}
        });"""
if next_old not in s: raise SystemExit("Shreya onboarding next-button anchor missing")
s=s.replace(next_old,next_new,1)
s=re.sub(r'\n\s*TextView skip=txt\(\"Skip introduction\".*?box\.addView\(skip,m\(-1,-2,0,0,0,0\)\);','',s,count=1)

# Make the assistant voice status truthful and retryable instead of showing Android error toasts.
s=s.replace('intro.addView(txt(\"✦  NEURAL VOICE · AUTO-PLAY\",9,0xffc7a6ef,true));','TextView voiceStatus=txt(\"✦  NEURAL VOICE · READY\",9,0xffc7a6ef,true);shreyaVoiceStatusView=voiceStatus;voiceStatus.setOnClickListener(v->speakShreya(lastShreyaSpeech));intro.addView(voiceStatus);',1)
s=s.replace('intro.addView(txt(\"✦  VOICE COMPANION\",9,0xffc7a6ef,true));','TextView voiceStatus=txt(\"✦  NEURAL VOICE · READY\",9,0xffc7a6ef,true);shreyaVoiceStatusView=voiceStatus;voiceStatus.setOnClickListener(v->speakShreya(lastShreyaSpeech));intro.addView(voiceStatus);',1)

# The analytics tabs script replaces this placeholder with the complete five-tab report.
if "private void renderShreyaAnalysis(" not in s:
    placeholder="    private void renderShreyaAnalysis(LinearLayout box){TextView t=txt(\"Focus Intelligence\",16,WHITE,true);box.addView(t);}\n"
    end=s.rfind("}")
    if end<0: raise SystemExit("CadenceActivity class boundary missing")
    s=s[:end]+placeholder+s[end:]
s=s.replace("            TextView report=txt(shreyaReport(),13,0xffe9e0f1,true);report.setGravity(Gravity.CENTER);report.setLineSpacing(dp(4),1f);report.setPadding(dp(14),dp(13),dp(14),dp(13));report.setBackground(bg(0xff282033,18));box.addView(report,m(-1,-2,0,dp(4),0,10));","            renderShreyaAnalysis(box);",1)

# The final repair runs after earlier Shreya patches, which may replace their helper methods.
# Re-install the expression renderer here so the final avatar never calls a missing method.
if "private View shreyaExpressionOverlay(String mood)" not in s:
    source=Path("tools/cadence_shreya_expression_voice_upgrade.py").read_text()
    start=source.find("    private View shreyaExpressionOverlay(String mood){")
    end=source.find('\n"""',start)
    if start<0 or end<0:
        raise SystemExit("Shreya expression renderer source is missing or malformed")
    overlay=source[start:end]
    class_end=s.rfind("\n}")
    if class_end<0:
        raise SystemExit("CadenceActivity class boundary missing for expression renderer")
    s=s[:class_end]+"\n"+overlay+"\n"+s[class_end:]

g=Path("app/build.gradle")
t=g.read_text()
t,n1=re.subn(r"versionCode\s+\d+","versionCode 37",t,count=1)
t,n2=re.subn(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.36'",t,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not advance Cadence version")
p.write_text(s);g.write_text(t)
print("Shreya-only repair applied: original avatar identity, retryable neural voice, mandatory interview and analysis tabs.")
