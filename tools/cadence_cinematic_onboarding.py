from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import math,wave,struct,re
root=Path('.'); p=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'; s=p.read_text()
out=root/'app/src/main/res/drawable-nodpi';out.mkdir(parents=True,exist_ok=True)
# Six original atmospheric anime-style plates, generated deterministically for reproducible builds.
pal=[((7,7,22),(82,48,113)),((7,10,25),(65,52,85)),((9,6,25),(100,52,127)),((10,9,28),(57,48,83)),((14,12,32),(105,80,135)),((25,17,42),(204,132,158))]
for k,(a,b) in enumerate(pal):
 im=Image.new('RGB',(540,900));px=im.load()
 for y in range(900):
  t=y/899;c=tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
  for x in range(540):px[x,y]=c
 d=ImageDraw.Draw(im,'RGBA')
 for j in range(90):
  x=(j*83+k*47)%540;y=(j*137+k*61)%550;r=1+(j%3)
  d.ellipse((x-r,y-r,x+r,y+r),fill=(230,211,255,35+(j%75)))
 if k in (0,1,2,3):
  for j in range(14):
   x=j*42-12;h=110+((j*79+k*31)%210);d.rectangle((x,640-h,x+34,700),fill=(11,10,23,210))
   for wy in range(650-h+12,690,22):
    if (j+wy)%3:d.rectangle((x+8,wy,x+13,wy+7),fill=(255,190,145,120))
 else:
  d.polygon([(0,610),(100,430),(210,560),(350,320),(440,540),(540,410),(540,900),(0,900)],fill=(27,23,52,230))
  d.polygon([(0,740),(150,560),(280,710),(430,550),(540,690),(540,900),(0,900)],fill=(13,14,35,245))
 if k in (0,5):d.ellipse((405,110,480,185),fill=(241,222,255,210))
 if k==2:
  d.rounded_rectangle((170,570,370,720),radius=26,fill=(18,14,32,250),outline=(194,145,237,190),width=4)
  d.rounded_rectangle((188,590,352,690),radius=17,fill=(112,68,150,120))
 im.save(out/f'cadence_scene_{k}.jpg',quality=90,optimize=True)
# 24-second original ambient pad score, gentle and low-volume.
raw=root/'app/src/main/res/raw';raw.mkdir(parents=True,exist_ok=True);sr=16000
with wave.open(str(raw/'cadence_cinematic_score.wav'),'wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);buf=bytearray()
 for n in range(sr*24):
  t=n/sr;f=[146.83,174.61,196,220,196,174][int(t//4)%6]
  v=(.17*math.sin(2*math.pi*f*t)+.06*math.sin(2*math.pi*f*1.5*t)+.025*math.sin(2*math.pi*55*t))*min(1,t/2,(24-t)/2)
  buf.extend(struct.pack('<h',int(v*23000)))
 w.writeframes(buf)
# Android decodes WAV; no external codec required.
imports=['import android.animation.ObjectAnimator;','import android.view.animation.AccelerateDecelerateInterpolator;','import android.media.MediaPlayer;']
for x in imports:
 if x not in s:s=s.replace('import android.app.Activity;','import android.app.Activity;\n'+x,1)
if 'private MediaPlayer cinematicScore;' not in s:
 s=s.replace('private boolean suppressShreyaGuideOnce=false;','private boolean suppressShreyaGuideOnce=false; private MediaPlayer cinematicScore;\n private void playCinematicScore(){try{if(cinematicScore==null){cinematicScore=MediaPlayer.create(this,R.raw.cadence_cinematic_score);if(cinematicScore!=null){cinematicScore.setLooping(true);cinematicScore.setVolume(.28f,.28f);}}if(cinematicScore!=null&&!cinematicScore.isPlaying())cinematicScore.start();}catch(Exception ignored){}}\n private void stopCinematicScore(){try{if(cinematicScore!=null){cinematicScore.stop();cinematicScore.release();cinematicScore=null;}}catch(Exception ignored){}}',1)
start=s.index('    private void renderShreyaOnboarding(){');end=s.index('    private void toastOnboarding(',start)
method=r'''    private void renderShreyaOnboarding(){
        nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,dp(24));
        android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        final int total=17;int step=Math.max(0,Math.min(16,p.getInt("step",0)));String goal=p.getString("goal","JEE");if(step==0)playCinematicScore();
        String[] titles={"A different kind of day begins.","What are you moving towards?","Let's look at your everyday rhythm.","What keeps pulling your attention?","What gets pushed aside?","Every journey has a pattern.","How much focus feels repeatable?","How do you like to learn?","What deserves your attention?","Picture the next hour.","A clearer picture, without judgement.","Choose the first small shift.","Build a target you can return to.","Make a promise you can keep.","When does your mind feel ready?","Let's connect the useful signals.","Your story starts here."};
        String[] lines={"I'm Shreya. This isn't a test. It's a chance to understand your days and shape a rhythm that feels like yours.","Tell me what you're building towards. I'll shape the next steps around it.","An estimate is enough. We're looking for a useful starting point.","Choose the things that most often pull you away. No judgement here.","When attention gets scattered, what tends to lose its place?","Which one sounds most like an ordinary week?","A target should fit your real life. We can adjust it later.","There isn't one correct way to learn.","Let's keep the important subjects and projects in view.","You sit down with one clear task. A notification appears. What helps you return?","Your phone time includes useful things, conversations and rest too.","One useful change is better than ten rules that collapse by Friday.","Start with something you can repeat on an ordinary day.","This is a direction, not a demand for perfection.","Choose the time window that usually gives you the best chance to focus.","Usage Access is optional. It provides app foreground-time totals, not messages.","A starting point, not a verdict. You can change every preference later."};
        String[] mood={"welcome","wave","curious","thinking","explain","thinking","guide","curious","point","listen","thinking","guide","explain","celebrate","curious","explain","celebrate"};
        int scene=step==0?0:step<=4?1:step<=8?3:step<=11?2:step<=14?4:5;
        FrameLayout hero=new FrameLayout(this);hero.setClipChildren(true);ImageView bg=new ImageView(this);bg.setScaleType(ImageView.ScaleType.CENTER_CROP);int id=getResources().getIdentifier("cadence_scene_"+scene,"drawable",getPackageName());if(id!=0)bg.setImageResource(id);hero.addView(bg,new FrameLayout.LayoutParams(-1,-1));
        ObjectAnimator zx=ObjectAnimator.ofFloat(bg,"scaleX",1.1f,1.2f),zy=ObjectAnimator.ofFloat(bg,"scaleY",1.1f,1.18f),pan=ObjectAnimator.ofFloat(bg,"translationX",0f,-dp(12));for(ObjectAnimator a:new ObjectAnimator[]{zx,zy,pan}){a.setDuration(19000);a.setRepeatCount(-1);a.setRepeatMode(ObjectAnimator.REVERSE);a.setInterpolator(new AccelerateDecelerateInterpolator());a.start();}
        View shade=new View(this);shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x22000000,0x22000000,0xe908070d,0xff08070d}));hero.addView(shade,new FrameLayout.LayoutParams(-1,-1));
        TextView label=txt("CADENCE  /  PERSONAL JOURNEY",9,0xffe2d5ef,true);FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(-1,dp(24),Gravity.TOP);lp.setMargins(dp(22),dp(20),dp(22),0);hero.addView(label,lp);
        LinearLayout words=new LinearLayout(this);words.setOrientation(LinearLayout.VERTICAL);words.setPadding(dp(23),0,dp(23),dp(24));words.setGravity(Gravity.BOTTOM);
        words.addView(txt(step==0?"CHAPTER 01  ·  THE BEGINNING":step<9?"CHAPTER 02  ·  YOUR RHYTHM":step<15?"CHAPTER 03  ·  YOUR DIRECTION":"CHAPTER 04  ·  THE FIRST STEP",9,0xffd4bce9,true),m(-1,-2,0,0,0,9));
        TextView title=txt(titles[step],28,0xfffaf7ff,true);title.setLineSpacing(dp(1),1f);words.addView(title,m(-1,-2,0,0,0,9));TextView subtitle=txt(lines[step],13,0xffe1d9e9,false);subtitle.setLineSpacing(dp(3),1f);words.addView(subtitle,m(-1,-2,0,0,dp(82),0));hero.addView(words,new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
        FrameLayout avatar=shreyaAvatarFrame(mood[step],84,94);FrameLayout.LayoutParams ap=new FrameLayout.LayoutParams(dp(84),dp(94),Gravity.BOTTOM|Gravity.RIGHT);ap.setMargins(0,0,dp(8),dp(12));hero.addView(avatar,ap);avatar.setAlpha(0f);avatar.animate().alpha(1f).translationY(0).setDuration(800).start();content.addView(hero,m(-1,dp(400),0,0,0,0));
        LinearLayout lower=new LinearLayout(this);lower.setOrientation(LinearLayout.VERTICAL);lower.setPadding(dp(22),dp(18),dp(22),dp(8));lower.setBackgroundColor(0xff09080e);
        if(step==0)lower.addView(txt("A few thoughtful moments. One plan shaped around your real life.",13,0xffc9c0d4,false),m(-1,-2,0,0,0,12));
        if(step==1)shreyaSingleChoices(lower,p,"goal",new String[]{"JEE","NEET","School / board exams","College / university","General productivity"});
        if(step==2)shreyaSingleChoices(lower,p,"phone_time",new String[]{"Under 2 hours","2–4 hours","4–6 hours","6–8 hours","Over 8 hours","Not sure"});
        if(step==3)shreyaMultiChoices(lower,p,"distractions",new String[]{"Short-form videos (Shorts / Reels)","Social media feeds","Long-form video / streaming","Games","Messaging / notifications","Browsing / other apps"});
        if(step==4)shreyaMultiChoices(lower,p,"interrupted",new String[]{"Study or coursework","Sleep / winding down","Exercise or movement","Family / offline time","Personal projects","Nothing specific"});
        if(step==5)shreyaSingleChoices(lower,p,"rhythm",new String[]{"Mostly consistent","Good days and difficult days","Often start late","Frequent interruptions","Still finding a routine"});
        if(step==6)shreyaSingleChoices(lower,p,"focus_target",new String[]{"30 minutes","1 hour","2 hours","3 hours","4 hours","5+ hours","Not sure yet"});
        if(step==7)shreyaSingleChoices(lower,p,"prep_style",new String[]{"Lectures + practice questions","Textbooks + problem solving","Revision + mock tests","Projects / independent work","A mix depending on the day"});
        if(step==8)shreyaMultiChoices(lower,p,"subjects",goal.equals("JEE")?new String[]{"Physics","Chemistry","Mathematics"}:goal.equals("NEET")?new String[]{"Physics","Chemistry","Biology"}:new String[]{"Maths / quantitative work","Science","Languages / writing","Projects","Exam preparation","Other"});
        if(step==9)shreyaSingleChoices(lower,p,"return_support",new String[]{"A protected focus session","Fewer notifications","A clear first step","A short planned break","A gentle reminder"});
        if(step==10)lower.addView(txt("You estimated "+p.getString("phone_time","unknown").toLowerCase(java.util.Locale.ROOT)+" of phone use per day. That includes useful, social and relaxing time too.",13,0xffe1dbe8,false));
        if(step==11)shreyaSingleChoices(lower,p,"first_change",new String[]{"Protect one study window","Set a boundary for short-form apps","Reduce interruptions","Make starting easier","Track my routine for a week first"});
        if(step==12)shreyaSingleChoices(lower,p,"target_confirm",new String[]{"This feels realistic","Make it a little easier","I'll choose later"});
        if(step==13)shreyaSingleChoices(lower,p,"commitment",new String[]{"I'll focus on showing up","I'll review progress weekly","I'll adjust without giving up","I'll start small and build gradually"});
        if(step==14)shreyaSingleChoices(lower,p,"schedule_pref",new String[]{"Early morning","Late morning / afternoon","Evening","Night","Different every day"});
        if(step==15){boolean allowed=shreyaUsageAllowed();lower.addView(txt(allowed?"USAGE ACCESS CONNECTED":"OPTIONAL CONNECTION",9,0xffc7b5d9,true));Button perm=button(allowed?"Review permission":"Open Usage Access settings");perm.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});lower.addView(perm,m(-1,dp(44),0,0,0,8));}
        if(step==16)lower.addView(txt("GOAL  ·  "+goal+"\nPHONE ESTIMATE  ·  "+p.getString("phone_time","Not answered")+"\nFOCUS TARGET  ·  "+p.getString("focus_target","1 hour")+"\nFIRST CHANGE  ·  "+p.getString("first_change","Not selected")+"\nPREFERRED WINDOW  ·  "+p.getString("schedule_pref","Not selected"),12,0xffe1dbe8,false));
        LinearLayout footer=new LinearLayout(this);footer.setOrientation(LinearLayout.VERTICAL);Button next=button(step==0?"Enter the story":step==16?"Begin with Cadence":"Continue");next.setOnClickListener(v->{if((step==3&&!shreyaHasMulti(p,"distractions"))||(step==4&&!shreyaHasMulti(p,"interrupted"))||(step==8&&!shreyaHasMulti(p,"subjects"))){toastOnboarding("Choose at least one answer.");return;}String req=step==9?"return_support":step==11?"first_change":step==12?"target_confirm":step==13?"commitment":step==14?"schedule_pref":"";if(!req.isEmpty()&&!p.contains(req)){toastOnboarding("Choose an answer before continuing.");return;}CadenceUiSounds.play(this,step==16?"complete":"select");if(step==16){p.edit().putBoolean("completed",true).putInt("step",17).apply();stopCinematicScore();show("focus");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}});footer.addView(next,m(-1,dp(50),0,0,0,5));if(step>0){TextView back=txt("‹  Back",11,0xffaaa0b5,true);back.setGravity(Gravity.CENTER);back.setOnClickListener(v->{p.edit().putInt("step",step-1).apply();show("shreya_onboarding");});footer.addView(back);}lower.addView(footer,m(-1,-2,0,dp(12),0,0));content.addView(lower,m(-1,-2,0,0,0,0));
    }
'''
s=s[:start]+method+s[end:]
# Release the score from the Activity's existing lifecycle method.
# CadenceActivity already defines onDestroy(); add cleanup there instead of
# injecting a second override (which makes Java compilation fail).
destroy=re.search(r'@Override\\s+protected\\s+void\\s+onDestroy\\s*\\(\\s*\\)\\s*\\{',s)
if destroy:
 s=s[:destroy.end()]+'stopCinematicScore();'+s[destroy.end():]
else:
 anchor='    @Override protected void onNewIntent(Intent intent) {'
 if anchor not in s: raise SystemExit('Could not find Activity lifecycle insertion point')
 s=s.replace(anchor,'    @Override protected void onDestroy(){stopCinematicScore();super.onDestroy();}\\n\\n'+anchor,1)
p.write_text(s)
g=root/'app/build.gradle';t=g.read_text();t=re.sub(r'versionCode\s+\d+','versionCode 39',t,count=1);t=re.sub(r"versionName\s+(['\"])[^'\"]+\1","versionName '1.38'",t,count=1);g.write_text(t)
for i in range(6):
 if not (out/f'cadence_scene_{i}.jpg').exists():raise SystemExit('Missing cinematic plate')
print('Cinematic onboarding patch complete')
