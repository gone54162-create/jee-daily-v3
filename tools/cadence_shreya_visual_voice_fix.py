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
p.write_text(s)

# The supplied animated WebP has a malformed animation chunk. Decode its first approved frame into a static PNG.
import subprocess
asset=Path('app/src/main/res/drawable-nodpi/shreya_companion.webp')
if asset.exists():
    png=asset.with_suffix('.png')
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(asset),'-frames:v','1',str(png)],check=True)
    if not png.exists() or png.stat().st_size<1000: raise SystemExit('Companion avatar PNG conversion failed')
    asset.unlink()

g=Path('app/build.gradle'); gs=g.read_text()
gs=re.sub(r'versionCode\s+\d+', 'versionCode 31', gs, count=1)
gs=re.sub(r"versionName\s+'[^']+'", "versionName '1.30'", gs, count=1)
g.write_text(gs)
print('Companion visual guide, silent page transitions, no robotic TTS, and name-free UI applied.')
