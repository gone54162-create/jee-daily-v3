from pathlib import Path
import math, wave, struct, sys
root=Path(sys.argv[1]); java=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'
s=java.read_text()
old='''        final int[] scene={Math.max(0,Math.min(4,p.getInt("story_step",0)))};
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
        final int[] backgrounds={0,1,3,4,5};final String[] moods={"thinking","explain","guide","point","celebrate"};'''
new='''        final int[] scene={Math.max(0,Math.min(14,p.getInt("story_step",0)))};
        final int chapterIndex=scene[0]/3;final int beatIndex=scene[0]%3;
        final String goal=p.getString("goal","your goal"),phone=p.getString("phone_time","Not sure"),rhythm=p.getString("rhythm","Still finding a routine"),window=p.getString("schedule_pref","Different every day"),target=p.getString("focus_target","1 hour"),pull=shreyaStoryMulti(p,"distractions","the usual digital interruptions"),interrupted=shreyaStoryMulti(p,"interrupted","the things you want to make time for"),subjects=shreyaStoryMulti(p,"subjects","your priorities");
        final String[] titles={"A familiar evening.","The routine repeats.","This is where it begins.","The pull is everywhere.","A moment becomes another.","What gets left waiting?","Let's read the pattern.","Your priorities matter.","No assumptions. Just evidence.","A plan that can bend.","One small change.","Make room for focus.","A different kind of day.","The next step is yours.","Your next chapter starts here."};
        final String[] chapters={"CHAPTER 01  ·  THE PATTERN","CHAPTER 01  ·  THE PATTERN","CHAPTER 01  ·  THE PATTERN","CHAPTER 02  ·  THE FRICTION","CHAPTER 02  ·  THE FRICTION","CHAPTER 02  ·  THE FRICTION","CHAPTER 03  ·  THE INTERPRETATION","CHAPTER 03  ·  THE INTERPRETATION","CHAPTER 03  ·  THE INTERPRETATION","CHAPTER 04  ·  THE INTERVENTION","CHAPTER 04  ·  THE INTERVENTION","CHAPTER 04  ·  THE INTERVENTION","CHAPTER 05  ·  THE BEGINNING","CHAPTER 05  ·  THE BEGINNING","CHAPTER 05  ·  THE BEGINNING"};
        final String[] dialogue={
            "You told me you're working towards "+goal+". Let's start with an ordinary evening. No judgement—just the scene as it is.",
            "Your phone use estimate is "+phone.toLowerCase(java.util.Locale.ROOT)+" a day. Your usual rhythm is: "+rhythm.toLowerCase(java.util.Locale.ROOT)+". Patterns are easier to change once we can see them.",
            "This is our starting picture. We don't need a perfect routine tonight. We need one honest next step.",
            "You selected "+pull+" as distractions. The pull can be loud, especially when every app wants your attention at once.",
            "You also said "+interrupted+" can get pushed aside. One interruption becomes another, and the original plan slips further away.",
            "I won't label every minute as wasted. The useful question is: which interruptions repeatedly get in the way of what matters to you?",
            "Here's what your answers tell me so far. Your priorities include "+subjects+". That's the part we should protect.",
            "Your preferred focus window is "+window.toLowerCase(java.util.Locale.ROOT)+", and your chosen repeatable target is "+target+".",
            "These are your reports, not hidden measurements. We can compare this picture with real usage data later.",
            "You chose: "+p.getString("first_change","Track my routine for a week first")+". "+shreyaStoryAdvice(p),
            "Your first experiment should happen during "+window.toLowerCase(java.util.Locale.ROOT)+". Keep it small enough to repeat.",
            "A useful plan should fit your real day—not demand that every day look identical.",
            "Cadence can help you protect that window with Focus and create boundaries for selected apps in Blocks.",
            "You can compare actual Android usage over time if you enable Usage Access. Your first goal is "+target+".",
            "Start with one ordinary day. Then we learn and adjust together. Your next chapter starts here."
        };
        final int[] backgrounds={0,0,0,1,1,1,3,3,3,4,4,4,5,5,5};final String[] moods={"thinking","thinking","explain","explain","concerned","guide","thinking","explain","guide","point","guide","celebrate","celebrate","celebrate","celebrate"};'''
if old not in s: raise SystemExit('Story source no longer matches expected Phase 2 baseline')
s=s.replace(old,new,1)
s=s.replace('playCinematicScore();if(cinematicScore!=null){try{cinematicScore.seekTo(Math.min(40000,Math.max(0,getSharedPreferences("cadence_shreya",MODE_PRIVATE).getInt("story_step",0)*8000)));}catch(Exception ignored){}}','playCinematicScore();',1)
s=s.replace('final int[] scene={Math.max(0,Math.min(14,p.getInt("story_step",0)))};','final int[] scene={Math.max(0,Math.min(14,p.getInt("story_step",0)))};',1)
s=s.replace('final int chapterIndex=scene[0]/3;final int beatIndex=scene[0]%3;','final int chapterIndex=scene[0]/3;final int beatIndex=scene[0]%3;playShreyaCinematicSfx(chapterIndex);',1)
s=s.replace('FrameLayout actor=shreyaAvatarFrame(moods[scene[0]],196,218);','FrameLayout actor=scene[0]==0?shreyaChapterOneActorFrame(196,218):shreyaAvatarFrame(moods[scene[0]],196,218);',1)
s=s.replace('float zoomEnd=scene[0]==1?1.22f:scene[0]==4?1.26f:1.17f;float panEnd=(scene[0]%2==0?-1f:1f)*dp(24);','float zoomEnd=chapterIndex==1?1.22f:chapterIndex==4?1.26f:1.17f;float panEnd=(chapterIndex%2==0?-1f:1f)*dp(24);',1)
s=s.replace('scene[0]%2==0?-1.2f:1.2f,scene[0]%2==0?1.2f:-1.2f','chapterIndex%2==0?-1.2f:1.2f,chapterIndex%2==0?1.2f:-1.2f',1)
s=s.replace('for(int i=0;i<5;i++){View dot=new View(this);dot.setBackground(bg(i==scene[0]?0xffc8a0f0:0xff49424f,20));LinearLayout.LayoutParams dl=new LinearLayout.LayoutParams(dp(i==scene[0]?22:6),dp(5));','for(int i=0;i<15;i++){View dot=new View(this);dot.setBackground(bg(i==scene[0]?0xffc8a0f0:0xff49424f,20));LinearLayout.LayoutParams dl=new LinearLayout.LayoutParams(dp(i==scene[0]?12:4),dp(4));',1)
oldnext='''        Button next=button(scene[0]==4?"Enter Cadence":"Continue to chapter "+(scene[0]+2)+"  ›");next.setOnClickListener(v->{if(scene[0]<4){int resume=p.getInt("resume_step",scene[0]==0?4:scene[0]==1?8:scene[0]==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();stopCinematicScore();CadenceUiSounds.play(this,"page");show("shreya_onboarding");}else{p.edit().putBoolean("completed",true).putInt("step",17).remove("story_step").remove("resume_step").apply();stopCinematicScore();CadenceUiSounds.play(this,"complete");show("focus");}});controls.addView(next,m(-1,dp(50),0,0,0,7));'''
newnext='''        Button next=button(scene[0]==14?"Enter Cadence":beatIndex<2?"Continue story  ›": "Continue to chapter "+(chapterIndex+2)+"  ›");next.setOnClickListener(v->{CadenceUiSounds.play(this,"page");if(scene[0]<14&&beatIndex<2){p.edit().putInt("story_step",scene[0]+1).apply();renderShreyaStory();}else if(scene[0]<14){int resume=p.getInt("resume_step",chapterIndex==0?4:chapterIndex==1?8:chapterIndex==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");}else{p.edit().putBoolean("completed",true).putInt("step",17).remove("story_step").remove("resume_step").apply();stopCinematicScore();CadenceUiSounds.play(this,"complete");show("focus");}});controls.addView(next,m(-1,dp(50),0,0,0,7));'''
if oldnext not in s: raise SystemExit('Next control not found')
s=s.replace(oldnext,newnext,1)
oldback='''        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);TextView back=txt("‹  Review chapter answers",10,0xffbdb2ca,true);back.setPadding(dp(14),dp(8),dp(14),dp(8));back.setOnClickListener(v->{int[] lastQuestion={3,7,10,13,16};p.edit().putInt("step",lastQuestion[scene[0]]).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");});actions.addView(back);TextView skip=txt("SKIP SCENE",9,0xff8e849a,true);skip.setPadding(dp(14),dp(8),dp(14),dp(8));skip.setOnClickListener(v->{if(scene[0]<4){int resume=p.getInt("resume_step",scene[0]==0?4:scene[0]==1?8:scene[0]==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");}else{p.edit().putBoolean("completed",true).putInt("step",17).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("focus");}});actions.addView(skip);controls.addView(actions,m(-1,-2,0,0,0,0));content.addView(controls,m(-1,-2,0,0,0,0));'''
newback='''        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);TextView back=txt("‹  Review chapter answers",10,0xffbdb2ca,true);back.setPadding(dp(14),dp(8),dp(14),dp(8));back.setOnClickListener(v->{int[] lastQuestion={3,7,10,13,16};p.edit().putInt("step",lastQuestion[chapterIndex]).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");});actions.addView(back);TextView skip=txt("SKIP CHAPTER",9,0xff8e849a,true);skip.setPadding(dp(14),dp(8),dp(14),dp(8));skip.setOnClickListener(v->{if(chapterIndex<4){int resume=p.getInt("resume_step",chapterIndex==0?4:chapterIndex==1?8:chapterIndex==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");}else{p.edit().putBoolean("completed",true).putInt("step",17).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("focus");}});actions.addView(skip);controls.addView(actions,m(-1,-2,0,0,0,0));content.addView(controls,m(-1,-2,0,0,0,0));'''
if oldback not in s: raise SystemExit('Back/skip controls not found')
s=s.replace(oldback,newback,1)
s=s.replace('putInt("story_step",chapter).putInt("resume_step",step+1)','putInt("story_step",chapter*3).putInt("resume_step",step+1)',1)
oldmusic=''' private void playCinematicScore(){try{if(cinematicScore==null){cinematicScore=MediaPlayer.create(this,R.raw.cadence_cinematic_score);if(cinematicScore!=null){cinematicScore.setLooping(true);cinematicScore.setVolume(.28f,.28f);}}if(cinematicScore!=null&&!cinematicScore.isPlaying())cinematicScore.start();}catch(Exception ignored){}}'''
newmusic=''' private int cinematicScoreChapter=-1;
 private void playCinematicScore(){try{int chapter=Math.max(0,Math.min(4,getSharedPreferences("cadence_shreya",MODE_PRIVATE).getInt("story_step",0)/3));if(cinematicScore!=null&&cinematicScoreChapter==chapter&&cinematicScore.isPlaying())return;if(cinematicScore!=null){cinematicScore.stop();cinematicScore.release();cinematicScore=null;}int[] tracks={R.raw.shreya_music_pattern,R.raw.shreya_music_friction,R.raw.shreya_music_interpretation,R.raw.shreya_music_intervention,R.raw.shreya_music_beginning};cinematicScore=MediaPlayer.create(this,tracks[chapter]);cinematicScoreChapter=chapter;if(cinematicScore!=null){cinematicScore.setLooping(true);cinematicScore.setVolume(.30f,.30f);cinematicScore.start();}}catch(Exception ignored){}}
 private void playShreyaCinematicSfx(int chapter){try{int[] sounds={R.raw.shreya_sfx_soft,R.raw.shreya_sfx_tension,R.raw.shreya_sfx_reveal,R.raw.shreya_sfx_playful,R.raw.shreya_sfx_triumph};MediaPlayer fx=MediaPlayer.create(this,sounds[Math.max(0,Math.min(4,chapter))]);if(fx!=null){fx.setVolume(.62f,.62f);fx.setOnCompletionListener(mp->{mp.release();});fx.start();}}catch(Exception ignored){}}'''
if oldmusic not in s: raise SystemExit('Original score method not found')
s=s.replace(oldmusic,newmusic,1)
s=s.replace('cinematicScore=null;}}catch(Exception ignored){}}','cinematicScore=null;}cinematicScoreChapter=-1;}catch(Exception ignored){}}',1)
java.write_text(s)
raw=root/'app/src/main/res/raw';raw.mkdir(parents=True,exist_ok=True); sr=22050
tracks=[('pattern',72,'soft'),('friction',104,'tense'),('interpretation',66,'dream'),('intervention',112,'play'),('beginning',84,'triumph')]
def writewav(path,seconds,fn):
 n=int(sr*seconds); frames=[]
 for i in range(n):
  t=i/sr; v=fn(t,i); frames.append(struct.pack('<h',int(max(-.9,min(.9,v))*32767)))
 with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(b''.join(frames))
for name,bpm,kind in tracks:
 base={'soft':196,'tense':110,'dream':164.81,'play':220,'triumph':146.83}[kind]
 scale={'soft':[0,3,7,10,12],'tense':[0,1,5,7,8],'dream':[0,2,7,9,12],'play':[0,4,7,11,12],'triumph':[0,4,7,9,12]}[kind]
 beat=60/bpm
 def bed(t,i,base=base,kind=kind,scale=scale,beat=beat):
  bar=int(t/(beat*4));step=int(t/beat)%4;f=base*2**(scale[bar%len(scale)]/12);env=min(1,t*2)*min(1,(18-t)*2)
  v=(math.sin(2*math.pi*f*t)+.4*math.sin(2*math.pi*f*1.5*t)+.2*math.sin(2*math.pi*f*2*t))*.10
  v+=math.sin(2*math.pi*base*.5*t)*(.035 if step in (0,2) else .012)
  if kind=='tense':v+=math.sin(2*math.pi*base*.25*t)*.045
  if kind=='play':v+=math.sin(2*math.pi*base*2*t)*(.025 if step==2 else .006)
  if kind=='triumph':v+=math.sin(2*math.pi*base*1.5*t)*.018
  return v*env
 writewav(raw/('shreya_music_'+name+'.wav'),18,bed)
for name,freqs in [('soft',[523,659]),('tension',[110,117,131]),('reveal',[392,523,784]),('playful',[659,784,988]),('triumph',[392,494,587,784])]:
 def fx(t,i,freqs=freqs,name=name):
  env=(1-math.exp(-t*35))*math.exp(-t*(2.1 if name in ('tension','triumph') else 3.5))
  return sum(math.sin(2*math.pi*f*t)*(.12/(j+1)) for j,f in enumerate(freqs))*env
 writewav(raw/('shreya_sfx_'+name+'.wav'),2,fx)
print('Expanded to 15 story beats and generated five original chapter loops plus five cinematic stingers.')
