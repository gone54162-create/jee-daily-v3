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
# Original 48-second cinematic score: felt piano, warm strings, airy choir-like synth and restrained low pulse.
# Four musical acts follow the onboarding arc; no copyrighted melody or sample is used.
raw=root/'app/src/main/res/raw';raw.mkdir(parents=True,exist_ok=True);sr=22050;duration=48
def note(freq,t,decay=2.8):
    return math.sin(2*math.pi*freq*t)*math.exp(-t/decay)
def env(t,attack=.8,release=1.8,length=duration):
    return min(1.0,t/max(.001,attack),max(0.0,(length-t)/max(.001,release)))
chords=[
    [110.00,146.83,174.61,220.00],
    [98.00,130.81,164.81,196.00],
    [130.81,164.81,196.00,261.63],
    [116.54,146.83,174.61,233.08],
    [130.81,164.81,196.00,261.63],
    [146.83,174.61,220.00,293.66]
]
melody=[440.00,392.00,349.23,392.00,523.25,493.88,440.00,392.00,349.23,392.00,440.00,523.25]
with wave.open(str(raw/'cadence_cinematic_score.wav'),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);buf=bytearray()
    for n in range(sr*duration):
        t=n/sr;bar=int(t//8);ch=chords[min(5,bar)];local=t%8
        fade=env(t,1.6,3.0,duration)
        # Warm string bed: layered fundamentals and fifths with gentle beating.
        strings=sum(.035*math.sin(2*math.pi*f*t)+.012*math.sin(2*math.pi*(f*2.003)*t) for f in ch[:3])
        # Felt-piano arpeggio, four notes per bar, softly struck with natural decay.
        beat=local%2;idx=int(local//2)%4;pf=ch[idx]*2
        piano=.13*note(pf,beat,.72)+.035*note(pf*2.002,beat,.42)
        # A restrained melodic line enters in the second act and resolves at the finale.
        mi=int(t//2)%len(melody);mt=t%2
        lead=(.055*note(melody[mi],mt,1.05)+.018*note(melody[mi]*2.01,mt,.5))*(.0 if t<8 else 1.0)
        # Soft low cinematic pulse every four seconds, never a loud beat.
        pulsephase=t%4;pulse=.035*math.sin(2*math.pi*55*pulsephase)*math.exp(-pulsephase*2.2)
        # Airy upper harmonics create lift without a synthetic alarm-like sound.
        air=.018*math.sin(2*math.pi*(ch[3]*3)*t)*(.5+.5*math.sin(2*math.pi*.08*t))
        mono=(strings+piano+lead+pulse+air)*fade
        pan=.025*math.sin(2*math.pi*.035*t)
        left=max(-.8,min(.8,mono*(.98-pan)));right=max(-.8,min(.8,mono*(.98+pan)))
        buf.extend(struct.pack('<hh',int(left*32767),int(right*32767)))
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
        final int total=17;int step=Math.max(0,Math.min(16,p.getInt("step",0)));String goal=p.getString("goal","JEE");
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
        LinearLayout footer=new LinearLayout(this);footer.setOrientation(LinearLayout.VERTICAL);Button next=button(step==0?"Enter the story":step==16?"Complete chapter 5":"Continue");next.setOnClickListener(v->{if((step==3&&!shreyaHasMulti(p,"distractions"))||(step==4&&!shreyaHasMulti(p,"interrupted"))||(step==8&&!shreyaHasMulti(p,"subjects"))){toastOnboarding("Choose at least one answer.");return;}String req=step==9?"return_support":step==11?"first_change":step==12?"target_confirm":step==13?"commitment":step==14?"schedule_pref":"";if(!req.isEmpty()&&!p.contains(req)){toastOnboarding("Choose an answer before continuing.");return;}CadenceUiSounds.play(this,"select");int chapter=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;boolean chapterEnd=step==3||step==7||step==10||step==13||step==16;if(chapterEnd){p.edit().putInt("story_step",chapter).putInt("resume_step",step+1).apply();stopCinematicScore();show("shreya_story");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}});footer.addView(next,m(-1,dp(50),0,0,0,5));if(step>0){TextView back=txt("‹  Back",11,0xffaaa0b5,true);back.setGravity(Gravity.CENTER);back.setOnClickListener(v->{p.edit().putInt("step",step-1).apply();show("shreya_onboarding");});footer.addView(back);}lower.addView(footer,m(-1,-2,0,dp(12),0,0));content.addView(lower,m(-1,-2,0,0,0,0));
    }
'''
s=s[:start]+method+s[end:]
# Release the score from the Activity's existing lifecycle method.
# CadenceActivity already defines onDestroy(); add cleanup there instead of
# injecting a second override (which makes Java compilation fail).
destroy=re.search(r'@Override\s+protected\s+void\s+onDestroy\s*\(\s*\)\s*\{',s)
if destroy:
 s=s[:destroy.end()]+'stopCinematicScore();'+s[destroy.end():]
else:
 anchor='    @Override protected void onNewIntent(Intent intent) {'
 if anchor not in s: raise SystemExit('Could not find Activity lifecycle insertion point')
 s=s.replace(anchor,'    @Override protected void onDestroy(){stopCinematicScore();super.onDestroy();}\n\n'+anchor,1)
p.write_text(s)

# Add the answer-driven cinematic interpretation as a distinct final act.
s=p.read_text()
route='        if(target.equals("shreya_onboarding")) { renderShreyaOnboarding(); }'
if 'renderShreyaStory();' not in s:
    if route not in s: raise SystemExit('Shreya story route anchor missing')
    s=s.replace(route,route+'\n        else if(target.equals("shreya_story")) { renderShreyaStory(); }',1)
old='if(step==16){p.edit().putBoolean("completed",true).putInt("step",17).apply();stopCinematicScore();show("focus");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}'
new='if(step==16){p.edit().putInt("step",17).putInt("story_step",0).apply();stopCinematicScore();show("shreya_story");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}'
if old in s: s=s.replace(old,new,1)
elif 'boolean chapterEnd=step==3||step==7||step==10||step==13||step==16' not in s: raise SystemExit('Shreya chapter transition missing')
anchor='    private void toastOnboarding(String s){'
if 'private void renderShreyaStory()' not in s:
    story=r'''    private String shreyaStoryMulti(android.content.SharedPreferences p,String key,String fallback){
        try{org.json.JSONArray a=new org.json.JSONArray(p.getString(key,"[]"));java.util.ArrayList<String> v=new java.util.ArrayList<>();for(int i=0;i<a.length();i++)v.add(a.optString(i));return v.isEmpty()?fallback:android.text.TextUtils.join(", ",v);}catch(Exception e){return fallback;}
    }
    private String shreyaStoryAdvice(android.content.SharedPreferences p){
        String change=p.getString("first_change","Track my routine for a week first").toLowerCase(java.util.Locale.ROOT);
        if(change.contains("short-form"))return "Set a modest boundary for short-form apps, then protect one study window. Keep the limit realistic and review it after seven days.";
        if(change.contains("interrupt"))return "Reduce interruptions during one planned work window. Start with the notifications and apps you identified, not every app on your phone.";
        if(change.contains("starting"))return "Make the first action tiny: open one topic, solve one question, or review one page. Then use a protected Focus session.";
        if(change.contains("study window"))return "Protect one repeatable study window in your preferred time of day. Give it a clear task and a defined finish.";
        return "Track your routine for seven days before tightening limits. Use the measured pattern to decide what deserves a boundary.";
    }
    private void renderShreyaStory(){
        playCinematicScore();nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,dp(16));
        android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        final int[] scene={Math.max(0,Math.min(4,p.getInt("story_step",0)))};
        final String goal=p.getString("goal","your goal"),phone=p.getString("phone_time","Not sure"),rhythm=p.getString("rhythm","Still finding a routine"),window=p.getString("schedule_pref","Different every day"),target=p.getString("focus_target","1 hour"),pull=shreyaStoryMulti(p,"distractions","the usual digital interruptions"),interrupted=shreyaStoryMulti(p,"interrupted","the things you want to make time for"),subjects=shreyaStoryMulti(p,"subjects","your priorities");
        final String[] titles={"The pattern comes into focus.","Where attention gets pulled.","What your answers tell me.","A plan that fits your real day.","Your next chapter starts here."};
        final String[] chapters={"CHAPTER 01  ·  THE PATTERN","CHAPTER 02  ·  THE FRICTION","CHAPTER 03  ·  THE INTERPRETATION","CHAPTER 04  ·  THE INTERVENTION","CHAPTER 05  ·  THE BEGINNING"};
        final String[] dialogue={
            "You told me you're working towards "+goal+". Your phone use estimate is "+phone.toLowerCase(java.util.Locale.ROOT)+" a day, and your usual rhythm is: "+rhythm.toLowerCase(java.util.Locale.ROOT)+". That is our starting picture—not a judgement.",
            "You selected "+pull+" as distractions. You also said "+interrupted+" can get pushed aside. I won't assume every minute on your phone is wasted. The useful question is: which interruptions repeatedly get in the way of what matters to you?",
            "Here's the pattern I can reasonably infer from your answers: your priorities include "+subjects+", your preferred focus window is "+window.toLowerCase(java.util.Locale.ROOT)+", and your chosen repeatable target is "+target+". These are your reports, not hidden measurements. We can test this picture against real usage data later.",
            "You chose: "+p.getString("first_change","Track my routine for a week first")+". "+shreyaStoryAdvice(p)+" Your first experiment should happen during "+window.toLowerCase(java.util.Locale.ROOT)+". Keep it small enough to repeat.",
            "Cadence can help you protect that window with Focus, create boundaries for selected apps in Blocks, and compare actual Android usage over time if you enable Usage Access. Your first goal is "+target+". Start with one ordinary day. Then we learn and adjust together."
        };
        final int[] backgrounds={0,1,3,4,5};final String[] moods={"thinking","explain","guide","point","celebrate"};
        android.widget.FrameLayout stage=new android.widget.FrameLayout(this);stage.setClipChildren(true);stage.setBackgroundColor(0xff08070d);
        ImageView backdrop=new ImageView(this);backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);int rid=getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());if(rid!=0)backdrop.setImageResource(rid);backdrop.setScaleX(1.12f);backdrop.setScaleY(1.12f);stage.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));
        View shade=new View(this);shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x18000000,0x48080610,0xe908070d,0xff08070d}));stage.addView(shade,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout top=new LinearLayout(this);top.setOrientation(LinearLayout.VERTICAL);top.setPadding(dp(22),dp(20),dp(22),0);top.addView(txt("CADENCE  /  SHREYA'S INTERPRETATION",9,0xffe2d5ef,true));TextView chapter=txt(chapters[scene[0]],9,0xffc8a8ee,true);chapter.setPadding(0,dp(12),0,0);top.addView(chapter);stage.addView(top,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));
        LinearLayout dialogueCard=new LinearLayout(this);dialogueCard.setOrientation(LinearLayout.HORIZONTAL);dialogueCard.setGravity(Gravity.CENTER_VERTICAL);dialogueCard.setPadding(dp(14),dp(12),dp(16),dp(14));
        android.graphics.drawable.GradientDrawable cardBg=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xee171222,0xf5090710});cardBg.setCornerRadius(dp(20));cardBg.setStroke(dp(1),0x997e5aa9);dialogueCard.setBackground(cardBg);dialogueCard.setElevation(dp(12));
        FrameLayout avatar=shreyaAvatarFrame(moods[scene[0]],112,124);LinearLayout.LayoutParams avatarLp=new LinearLayout.LayoutParams(dp(112),dp(124));avatarLp.rightMargin=dp(10);dialogueCard.addView(avatar,avatarLp);
        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);copy.setGravity(Gravity.CENTER_VERTICAL);TextView title=txt(titles[scene[0]],21,0xfffaf7ff,true);title.setLineSpacing(dp(1),1f);copy.addView(title,m(-1,-2,0,0,0,8));TextView words=txt(dialogue[scene[0]],13,0xffe7e0ee,false);words.setLineSpacing(dp(3),1.06f);copy.addView(words,m(-1,-2,0,0,0,0));dialogueCard.addView(copy,new LinearLayout.LayoutParams(0,-2,1f));
        FrameLayout.LayoutParams dialogueLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);dialogueLp.setMargins(dp(14),0,dp(14),dp(16));stage.addView(dialogueCard,dialogueLp);
        content.addView(stage,m(-1,dp(560),0,0,0,0));
        stage.setAlpha(0f);stage.setScaleX(1.035f);stage.setScaleY(1.035f);stage.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(900).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        backdrop.setCameraDistance(dp(1800));float zoomEnd=scene[0]==1?1.22f:scene[0]==4?1.26f:1.17f;float panEnd=(scene[0]%2==0?-1f:1f)*dp(24);
        ObjectAnimator zoom=ObjectAnimator.ofFloat(backdrop,"scaleX",1.08f,zoomEnd);zoom.setDuration(14500);zoom.setRepeatCount(-1);zoom.setRepeatMode(ObjectAnimator.REVERSE);zoom.setInterpolator(new AccelerateDecelerateInterpolator());
        ObjectAnimator zoomY=ObjectAnimator.ofFloat(backdrop,"scaleY",1.08f,zoomEnd+0.035f);zoomY.setDuration(14500);zoomY.setRepeatCount(-1);zoomY.setRepeatMode(ObjectAnimator.REVERSE);zoomY.setInterpolator(new AccelerateDecelerateInterpolator());
        ObjectAnimator pan=ObjectAnimator.ofFloat(backdrop,"translationX",0f,panEnd);pan.setDuration(17500);pan.setRepeatCount(-1);pan.setRepeatMode(ObjectAnimator.REVERSE);pan.setInterpolator(new AccelerateDecelerateInterpolator());
        ObjectAnimator tilt=ObjectAnimator.ofFloat(backdrop,"rotationY",scene[0]%2==0?-1.2f:1.2f,scene[0]%2==0?1.2f:-1.2f);tilt.setDuration(19000);tilt.setRepeatCount(-1);tilt.setRepeatMode(ObjectAnimator.REVERSE);
        android.animation.AnimatorSet camera=new android.animation.AnimatorSet();camera.playTogether(zoom,zoomY,pan,tilt);camera.start();
        LinearLayout controls=new LinearLayout(this);controls.setOrientation(LinearLayout.VERTICAL);controls.setPadding(dp(20),dp(14),dp(20),0);LinearLayout dots=new LinearLayout(this);dots.setGravity(Gravity.CENTER);
        for(int i=0;i<5;i++){View dot=new View(this);dot.setBackground(bg(i==scene[0]?0xffc8a0f0:0xff49424f,20));LinearLayout.LayoutParams dl=new LinearLayout.LayoutParams(dp(i==scene[0]?22:6),dp(5));dl.setMargins(dp(3),0,dp(3),0);dots.addView(dot,dl);}controls.addView(dots,m(-1,dp(12),0,0,0,12));
        Button next=button(scene[0]==4?"Enter Cadence":"Continue to chapter "+(scene[0]+2)+"  ›");next.setOnClickListener(v->{if(scene[0]<4){int resume=p.getInt("resume_step",scene[0]==0?4:scene[0]==1?8:scene[0]==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();stopCinematicScore();CadenceUiSounds.play(this,"page");show("shreya_onboarding");}else{p.edit().putBoolean("completed",true).putInt("step",17).remove("story_step").remove("resume_step").apply();stopCinematicScore();CadenceUiSounds.play(this,"complete");show("focus");}});controls.addView(next,m(-1,dp(50),0,0,0,7));
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);TextView back=txt("‹  Review chapter answers",10,0xffbdb2ca,true);back.setPadding(dp(14),dp(8),dp(14),dp(8));back.setOnClickListener(v->{int[] lastQuestion={3,7,10,13,16};p.edit().putInt("step",lastQuestion[scene[0]]).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");});actions.addView(back);TextView skip=txt("SKIP SCENE",9,0xff8e849a,true);skip.setPadding(dp(14),dp(8),dp(14),dp(8));skip.setOnClickListener(v->{if(scene[0]<4){int resume=p.getInt("resume_step",scene[0]==0?4:scene[0]==1?8:scene[0]==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");}else{p.edit().putBoolean("completed",true).putInt("step",17).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("focus");}});actions.addView(skip);controls.addView(actions,m(-1,-2,0,0,0,0));content.addView(controls,m(-1,-2,0,0,0,0));
        speakShreya(dialogue[scene[0]]);
    }

'''
    if anchor not in s: raise SystemExit('Shreya story insertion anchor missing')
    s=s.replace(anchor,story+anchor,1)
p.write_text(s)

g=root/'app/build.gradle';t=g.read_text();t=re.sub(r'versionCode\s+\d+','versionCode 40',t,count=1);t=re.sub(r"versionName\s+(['\"])[^'\"]+\1","versionName '1.39'",t,count=1);g.write_text(t)
for i in range(6):
 if not (out/f'cadence_scene_{i}.jpg').exists():raise SystemExit('Missing cinematic plate')
print('Cinematic onboarding patch complete')
