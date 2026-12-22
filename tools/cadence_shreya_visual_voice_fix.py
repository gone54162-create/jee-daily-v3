from pathlib import Path
import re

p=Path('app/src/main/java/com/jeedaily/v3/CadenceActivity.java')
s=p.read_text()

# Remove system TTS completely; never fall back to robotic Android speech.
s=s.replace('    private android.speech.tts.TextToSpeech shreyaTts;\n    private boolean shreyaTtsReady=false;\n','',1)
old='''        shreyaTts=new android.speech.tts.TextToSpeech(this,status->{
            if(status==android.speech.tts.TextToSpeech.SUCCESS){
                int result=shreyaTts.setLanguage(new java.util.Locale("en","IN"));
                shreyaTts.setPitch(0.84f);shreyaTts.setSpeechRate(0.94f);
                shreyaTtsReady=result!=android.speech.tts.TextToSpeech.LANG_MISSING_DATA&&result!=android.speech.tts.TextToSpeech.LANG_NOT_SUPPORTED;
            }
        });
'''
if old not in s: raise SystemExit('TTS init anchor missing')
s=s.replace(old,'',1)
s=s.replace('    private static final int SHREYA_AUDIO_PERMISSION=7314;','    private static final int SHREYA_AUDIO_PERMISSION=7314;\n    private boolean suppressShreyaGuideOnce=false;',1)
s=s.replace('        if(content!=null)show(page);','        if(content!=null){suppressShreyaGuideOnce=true;show(page);}',1)
old='''        if(!target.equals("active_focus")&&!target.equals("shreya_onboarding")&&!target.equals("shreya_assistant")){
            addShreyaCompanionChip();
            showShreyaPageGuide(target);
        }
'''
new='''        if(!target.equals("active_focus")&&!target.equals("shreya_onboarding")&&!target.equals("shreya_assistant")){
            addShreyaCompanionChip();
            if(suppressShreyaGuideOnce){suppressShreyaGuideOnce=false;}else{showShreyaPageGuide(target);}
        }
'''
if old not in s: raise SystemExit('guide invocation anchor missing')
s=s.replace(old,new,1)
start=s.index('    @Override protected void onDestroy(){')
end=s.index('    private String shreyaPageTitle(',start)
s=s[:start]+'''    @Override protected void onDestroy(){super.onDestroy();}
    // Natural neural voice will be enabled only after a real voice provider is configured.
    // This intentionally has no Android system-TTS fallback.
    private void speakShreya(String text){ }
'''+s[end:]
start=s.index('    private void showShreyaPageGuide(String target){')
end=s.index('    private void addShreyaCompanionChip(){',start)
s=s[:start]+'''    private void showShreyaPageGuide(String target){
        if(CadenceStore.sessionRunning(this))return;
        String key="seen_"+target;
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_shreya_guides",MODE_PRIVATE);
        if(prefs.getBoolean(key,false))return;
        prefs.edit().putBoolean(key,true).apply();
        LinearLayout card=new LinearLayout(this);card.setGravity(Gravity.CENTER_VERTICAL);card.setPadding(dp(10),dp(10),dp(10),dp(10));card.setBackground(bg(0xff211a2b,17));
        ImageView avatar=new ImageView(this);avatar.setImageResource(R.drawable.shreya_companion);avatar.setScaleType(ImageView.ScaleType.FIT_CENTER);avatar.setContentDescription("Companion avatar");
        card.addView(avatar,new LinearLayout.LayoutParams(dp(82),dp(92)));
        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);copy.setPadding(dp(10),0,0,0);
        TextView message=txt(shreyaPageDescription(target),12,0xffeee6f5,false);message.setLineSpacing(dp(2),1f);copy.addView(message,m(-1,-2,0,0,0,6));
        TextView dismiss=txt("GOT IT  ✓",9,0xffd7b7ff,true);dismiss.setGravity(Gravity.RIGHT);dismiss.setPadding(0,dp(5),0,0);dismiss.setOnClickListener(v->{content.removeView(card);});copy.addView(dismiss,m(-1,-2,0,0,0,0));
        card.addView(copy,new LinearLayout.LayoutParams(0,-2,1));content.addView(card,1,m(-1,-2,0,0,0,13));
    }
'''+s[end:]
s=s.replace('copy.addView(txt("Shreya",13,WHITE,true));copy.addView(txt("Need a hand? Tap to ask me.",10,MUTED,false),m(-1,-2,0,2,0,0));','copy.addView(txt("Need a hand? Tap here for help.",11,WHITE,true),m(-1,-2,0,2,0,0));',1)
s=s.replace('row.setContentDescription("Open Shreya assistant");','row.setContentDescription("Open companion help");',1)
s=s.replace('words.addView(txt("HEY, I\'M SHREYA ✨",10,0xffd7b7ff,true));words.addView(txt("What\'s up? Ask me about Cadence, your focus or how to use a feature.",14,WHITE,true),m(-1,-2,0,6,0,0));','words.addView(txt("What\'s up? Ask me about Cadence, your focus or how to use a feature.",14,WHITE,true),m(-1,-2,0,6,0,0));',1)
old='''        android.content.SharedPreferences prefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);Button mute=button(prefs.getBoolean("muted",false)?"Turn voice on":"Mute Shreya");mute.setOnClickListener(v->{boolean value=!prefs.getBoolean("muted",false);prefs.edit().putBoolean("muted",value).apply();mute.setText(value?"Turn voice on":"Mute Shreya");});content.addView(mute,m(-1,dp(42),0,0,0,8));
        TextView memoryTitle=txt("SHREYA MEMORY · THIS DEVICE",10,0xffd7b7ff,true);'''
new='''        TextView memoryTitle=txt("SAVED NOTES · THIS DEVICE",10,0xffd7b7ff,true);'''
if old not in s: raise SystemExit('mute/memory heading anchor missing')
s=s.replace(old,new,1)
s=s.replace('things you want Shreya to remember','things you want the companion to remember')
s=s.replace('new android.app.AlertDialog.Builder(this).setTitle("Clear Shreya history?")','new android.app.AlertDialog.Builder(this).setTitle("Clear conversation history?")')
s=s.replace('Shreya will no longer use the notes you saved here.','The companion will no longer use the notes you saved here.')
s=s.replace('mascot.setContentDescription("Shreya, your Cadence companion");','mascot.setContentDescription("Cadence companion avatar");',1)
s=s.replace('''        TextView name=txt("SHREYA",10,0xffd7b7ff,true);name.setGravity(Gravity.CENTER);name.setLetterSpacing(.24f);box.addView(name,m(-1,-2,0,0,0,3));
        TextView heading=txt(step==0?"Hey! I'm Shreya 💜":step==5?"Your phone-use snapshot":"Let's get to know you",22,WHITE,true);''','''        TextView heading=txt(step==0?"Welcome to Cadence 💜":step==5?"Your phone-use snapshot":"Let's get to know you",22,WHITE,true);''',1)
s=s.replace('shreyaSaveTurn(q,a);answer.setText(shreyaConversationText());speakShreya(a);input.setText("");','shreyaSaveTurn(q,a);answer.setText(shreyaConversationText());input.setText("");',1)
s=s.replace('item.optString("role").equals("user")?"You: ":"Shreya: "','item.optString("role").equals("user")?"You: ":"Companion: "',1)
for token in ['Shreya ·','Mute Shreya','SHREYA MEMORY','Shreya history']:
    if token in s: raise SystemExit('Visible character-name token remains: '+token)

# Replace the low-resolution, partially decoded companion frame with a full-canvas,
# properly sized drawable and add coordinated mood/pose animation states.
insert = r'''
    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        ImageView avatar=new ImageView(this);
        avatar.setImageResource(R.drawable.shreya_companion);
        avatar.setScaleType(ImageView.ScaleType.FIT_CENTER);
        avatar.setAdjustViewBounds(true);avatar.setCropToPadding(false);
        avatar.setPadding(0,0,0,dp(3));
        avatar.setContentDescription("Cadence companion");
        frame.addView(avatar,new android.widget.FrameLayout.LayoutParams(-1,-1));
        String mark="guide".equals(mood)?"✨":"thinking".equals(mood)?"💭":"celebrate".equals(mood)?"🌟":"listen".equals(mood)?"💜":"happy".equals(mood)?"✦":"!";
        TextView moodMark=txt(mark,12,0xfff0d7ff,true);
        moodMark.setGravity(Gravity.CENTER);
        moodMark.setBackground(bg(0xff4a3264,20));
        android.widget.FrameLayout.LayoutParams badge=new android.widget.FrameLayout.LayoutParams(dp(24),dp(24),Gravity.TOP|Gravity.RIGHT);
        badge.topMargin=dp(2);badge.rightMargin=dp(2);frame.addView(moodMark,badge);
        float tilt="thinking".equals(mood)?-3.2f:"listen".equals(mood)?2.0f:1.6f;
        float lift="celebrate".equals(mood)?-dp(8):"thinking".equals(mood)?-dp(3):-dp(5);
        long duration="celebrate".equals(mood)?760L:"listen".equals(mood)?2100L:1650L;
        android.animation.ObjectAnimator bob=android.animation.ObjectAnimator.ofFloat(avatar,"translationY",0f,lift,0f);
        bob.setDuration(duration);bob.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.ObjectAnimator sway=android.animation.ObjectAnimator.ofFloat(avatar,"rotation",-tilt,tilt,-tilt);
        sway.setDuration(duration*2);sway.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.ObjectAnimator pulse=android.animation.ObjectAnimator.ofFloat(avatar,"scaleX",1f,1.025f,1f);
        pulse.setDuration(duration*2);pulse.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.ObjectAnimator pulseY=android.animation.ObjectAnimator.ofFloat(avatar,"scaleY",1f,1.025f,1f);
        pulseY.setDuration(duration*2);pulseY.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.AnimatorSet motion=new android.animation.AnimatorSet();
        motion.playTogether(bob,sway,pulse,pulseY);motion.start();
        frame.setOnClickListener(v->{avatar.animate().cancel();avatar.setRotation(0f);avatar.setTranslationY(0f);avatar.animate().translationY(-dp(11)).rotation(4f).setDuration(180).withEndAction(()->avatar.animate().translationY(0f).rotation(0f).setDuration(260).start()).start();});
        return frame;
    }
    private String shreyaMoodForPage(String target){
        if("focus".equals(target)||target.startsWith("focus_progress"))return "celebrate";
        if("schedule".equals(target)||"jee_daily".equals(target))return "thinking";
        if("permissions".equals(target)||"blocks".equals(target)||"apps".equals(target))return "guide";
        return "happy";
    }
'''
marker='    private void showShreyaPageGuide(String target){'
if marker not in s: raise SystemExit('avatar helper insertion marker missing')
s=s.replace(marker,insert+'\n'+marker,1)
old='ImageView avatar=new ImageView(this);avatar.setImageResource(R.drawable.shreya_companion);avatar.setScaleType(ImageView.ScaleType.FIT_CENTER);avatar.setContentDescription("Companion avatar");\n        card.addView(avatar,new LinearLayout.LayoutParams(dp(82),dp(92)));'
new='android.widget.FrameLayout avatar=shreyaAvatarFrame(shreyaMoodForPage(target),82,92);\n        card.addView(avatar,new LinearLayout.LayoutParams(dp(82),dp(92)));'
if old not in s: raise SystemExit('page guide avatar anchor missing')
s=s.replace(old,new,1)
old='ImageView avatar=new ImageView(this);avatar.setImageResource(R.drawable.shreya_companion);avatar.setScaleType(ImageView.ScaleType.FIT_CENTER);row.addView(avatar,new LinearLayout.LayoutParams(dp(48),dp(48)));'
new='android.widget.FrameLayout avatar=shreyaAvatarFrame("happy",48,48);row.addView(avatar,new LinearLayout.LayoutParams(dp(48),dp(48)));'
if old not in s: raise SystemExit('companion chip avatar anchor missing')
s=s.replace(old,new,1)
old='ImageView art=new ImageView(this);art.setImageResource(R.drawable.shreya_companion);art.setScaleType(ImageView.ScaleType.FIT_CENTER);head.addView(art,new LinearLayout.LayoutParams(dp(112),dp(130)));'
new='android.widget.FrameLayout art=shreyaAvatarFrame("listen",112,130);head.addView(art,new LinearLayout.LayoutParams(dp(112),dp(130)));'
if old not in s: raise SystemExit('assistant avatar anchor missing')
s=s.replace(old,new,1)
old='ImageView mascot=new ImageView(this);mascot.setImageResource(R.drawable.shreya_companion);mascot.setScaleType(ImageView.ScaleType.FIT_CENTER);mascot.setContentDescription("Cadence companion avatar");\n        LinearLayout.LayoutParams mlp=new LinearLayout.LayoutParams(dp(190),dp(190));mlp.gravity=Gravity.CENTER;mlp.bottomMargin=dp(5);box.addView(mascot,mlp);\n        mascot.setScaleX(.88f);mascot.setScaleY(.88f);mascot.setAlpha(0f);mascot.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(550).start();\n        android.animation.ObjectAnimator bob=android.animation.ObjectAnimator.ofFloat(mascot,"translationY",0f,-dp(5),0f);bob.setDuration(2400);bob.setRepeatCount(-1);bob.start();'
new='android.widget.FrameLayout mascot=shreyaAvatarFrame("welcome",190,190);\n        LinearLayout.LayoutParams mlp=new LinearLayout.LayoutParams(dp(190),dp(190));mlp.gravity=Gravity.CENTER;mlp.bottomMargin=dp(5);box.addView(mascot,mlp);\n        mascot.setScaleX(.88f);mascot.setScaleY(.88f);mascot.setAlpha(0f);mascot.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(550).start();'
if old not in s: raise SystemExit('onboarding avatar anchor missing')
s=s.replace(old,new,1)
p.write_text(s)

p.write_text(s)

# The supplied animated WebP has a malformed animation chunk. Decode its first approved frame into a static PNG.
import subprocess
asset=Path('app/src/main/res/drawable-nodpi/shreya_companion.webp')
if asset.exists():
    png=asset.with_suffix('.png')
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(asset),'-frames:v','1','-vf','scale=555:576:flags=lanczos',str(png)],check=True)
    if not png.exists() or png.stat().st_size<1000: raise SystemExit('Companion avatar PNG conversion failed')
    asset.unlink()

g=Path('app/build.gradle'); gs=g.read_text()
gs=re.sub(r'versionCode\s+\d+', 'versionCode 31', gs, count=1)
gs=re.sub(r"versionName\s+'[^']+'", "versionName '1.30'", gs, count=1)
g.write_text(gs)
print('Companion visual guide, silent page transitions, no robotic TTS, and name-free UI applied.')

# Layer the expression-state renderer and secure neural-voice client after the base companion repair.
exec(compile(Path('tools/cadence_shreya_expression_voice_upgrade.py').read_text(), 'tools/cadence_shreya_expression_voice_upgrade.py', 'exec'))
