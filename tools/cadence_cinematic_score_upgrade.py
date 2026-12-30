from pathlib import Path
import math, struct, wave, re, sys

root=Path(sys.argv[1])
raw=root/"app/src/main/res/raw"
raw.mkdir(parents=True,exist_ok=True)
java=root/"app/src/main/java/com/jeedaily/v3"
java.mkdir(parents=True,exist_ok=True)
rate=22050
duration=24
total=rate*duration
tau=2*math.pi

def fade(t):
    return max(0.0,min(1.0,t/2.2,(duration-t)/2.5))
def tri(f,t):
    x=(f*t)%1.0
    return 2.0*abs(2.0*x-1.0)-1.0
def saw(f,t):
    return 2.0*((f*t)%1.0)-1.0
def pad(freqs,t,level):
    out=0.0
    for f in freqs:
        vib=1.0+0.0025*math.sin(tau*5.1*t)
        out += .42*math.sin(tau*f*vib*t)+.19*math.sin(tau*f*2.003*t+.3)+.10*tri(f*.5,t)
    return level*out/len(freqs)
def drum(t,offset):
    pos=(t-offset)%2.0
    if pos>.42:return 0.0
    pitch=58+34*math.exp(-pos*13)
    return .62*math.sin(tau*pitch*pos)*math.exp(-pos*8)+.36*math.sin(tau*43*pos)*math.exp(-pos*14)+.08*math.sin(tau*1733*pos)*math.exp(-pos*38)
def score(kind,t):
    f=fade(t)
    if kind=="calm":
        chords=[[130.81,164.81,196,261.63],[110,146.83,174.61,220],[87.31,130.81,164.81,196],[98,146.83,174.61,233.08]]
        c=chords[int(t/6)%4]
        return f*(pad(c,t,.20)+.12*math.sin(tau*c[0]*.5*t)+.035*(math.sin(tau*523.25*t)+.6*math.sin(tau*659.25*t))+.018*math.sin(tau*2*t)*math.sin(tau*392*t))
    if kind=="playful":
        beat=.5;pos=t%beat;step=int(t/beat)%16
        notes=[523.25,659.25,783.99,659.25,587.33,698.46,880,698.46,493.88,587.33,739.99,587.33,523.25,659.25,783.99,987.77]
        n=notes[step]
        return f*(.23*(math.sin(tau*n*pos)+.28*math.sin(tau*n*2.01*pos))*math.exp(-pos*5.5)+.11*math.sin(tau*130.81*pos)*math.exp(-pos*7)+pad([261.63,329.63,392],t,.055)+.025*math.sin(tau*n*2*t)*math.exp(-pos*1.8))
    beat=.5;pos=t%beat;step=int(t/beat)%8
    ost=[73.42,73.42,110,82.41,73.42,98,110,82.41]
    n=ost[step];pulse=.5+.5*math.cos(tau*pos/beat)
    chords=[[146.83,220,293.66],[130.81,196,261.63],[110,164.81,220],[123.47,185,246.94]]
    return f*(.18*(.68*saw(n,t)+.32*saw(n*1.505,t))*pulse+.075*(math.sin(tau*n*4*t)+.42*math.sin(tau*n*6*t))*pulse+.12*pad(chords[int(t/6)%4],t,.85)*(.25+.75*(.5+.5*math.sin(tau*t/8)))+.055*(saw(55,t)+.45*saw(82.41,t))*min(1,(t%6)/1.7)+.20*drum(t,0)+.10*drum(t,1)+.10*math.sin(tau*41.2*t)*math.exp(-((t%2)/.28)*4))

for mood in ("calm","playful","intense"):
    with wave.open(str(raw/f"cadence_score_{mood}.wav"),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate)
        buf=bytearray()
        for i in range(total):
            t=i/rate;v=score(mood,t)
            l=max(-.94,min(.94,v*(.94+.035*math.sin(tau*.13*t))))
            r=max(-.94,min(.94,v*(.94-.035*math.sin(tau*.13*t))))
            buf.extend(struct.pack("<hh",int(l*32767),int(r*32767)))
        w.writeframes(buf)

# A soft, warm transient for every word as it appears.
with wave.open(str(raw/"cadence_word_reveal.wav"),"wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
    buf=bytearray()
    for i in range(int(rate*.075)):
        t=i/rate;env=math.exp(-t*48)
        v=.42*env*(math.sin(tau*(760+180*math.exp(-t*30))*t)+.28*math.sin(tau*1520*t))+.045*(math.sin(tau*2317*t)+.4*math.sin(tau*3181*t))*math.exp(-t*75)
        buf.extend(struct.pack("<h",int(max(-.92,min(.92,v))*32767)))
    w.writeframes(buf)

activity=java/"CadenceActivity.java"
s=activity.read_text()
anchor='typedQuestion.append(questionWords[wordIndex]);\n                q.setText(typedQuestion.toString());'
replacement=anchor+'\n                CadenceQuestionScore.playWordTick(this,wordIndex);'
if anchor not in s: raise SystemExit("Question word reveal anchor missing")
s=s.replace(anchor,replacement,1)
activity.write_text(s)

helper=r'''package com.jeedaily.v3;
import android.content.Context;
import android.media.MediaPlayer;
import android.media.AudioAttributes;
import android.media.SoundPool;
import android.animation.ValueAnimator;
import android.view.animation.DecelerateInterpolator;
public final class CadenceQuestionScore {
    private static MediaPlayer current;
    private static int currentMood=-1;
    private static ValueAnimator transition;
    private static SoundPool wordPool;
    private static int wordSample;
    private static boolean wordReady;
    private static long lastWordTick;
    private CadenceQuestionScore(){}
    private static void prepareWordTick(Context context){
        if(wordPool!=null)return;
        AudioAttributes attrs=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        wordPool=new SoundPool.Builder().setMaxStreams(3).setAudioAttributes(attrs).build();
        wordPool.setOnLoadCompleteListener((pool,id,status)->{if(status==0&&id==wordSample)wordReady=true;});
        wordSample=wordPool.load(context.getApplicationContext(),R.raw.cadence_word_reveal,1);
    }
    public static synchronized void playWordTick(Context context,int index){
        prepareWordTick(context);
        long now=android.os.SystemClock.elapsedRealtime();
        if(!wordReady||now-lastWordTick<95)return;
        lastWordTick=now;
        try{float rate=.96f+(index%5)*.018f;wordPool.play(wordSample,.48f,.48f,1,0,rate);}catch(Exception ignored){}
    }
    public static synchronized void play(Context context,int mood){
        mood=Math.max(0,Math.min(2,mood));
        if(current!=null&&current.isPlaying()&&currentMood==mood)return;
        int[] ids={R.raw.cadence_score_calm,R.raw.cadence_score_playful,R.raw.cadence_score_intense};
        MediaPlayer next=MediaPlayer.create(context.getApplicationContext(),ids[mood]);
        if(next==null)return;
        next.setLooping(true);next.setVolume(0f,0f);
        try{next.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build());}catch(Exception ignored){}
        next.start();
        MediaPlayer previous=current;
        if(transition!=null){transition.cancel();transition=null;}
        current=next;currentMood=mood;
        transition=ValueAnimator.ofFloat(0f,1f);
        transition.setDuration(1400);transition.setInterpolator(new DecelerateInterpolator());
        transition.addUpdateListener(a->{float v=(Float)a.getAnimatedValue();try{next.setVolume(.58f*v,.58f*v);}catch(Exception ignored){}if(previous!=null)try{previous.setVolume(.58f*(1f-v),.58f*(1f-v));}catch(Exception ignored){}});
        transition.addListener(new android.animation.AnimatorListenerAdapter(){@Override public void onAnimationEnd(android.animation.Animator a){if(previous!=null&&previous!=current)try{previous.stop();previous.release();}catch(Exception ignored){}if(transition==a)transition=null;}});
        transition.start();
    }
    public static synchronized void stop(){
        if(transition!=null){transition.cancel();transition=null;}
        if(current!=null){try{current.stop();current.release();}catch(Exception ignored){}}
        current=null;currentMood=-1;
        if(wordPool!=null){try{wordPool.release();}catch(Exception ignored){}wordPool=null;wordReady=false;wordSample=0;}
    }
}'''
(java/"CadenceQuestionScore.java").write_text(helper)
for mood in ("calm","playful","intense"):
    assert (raw/f"cadence_score_{mood}.wav").stat().st_size>1_000_000
assert (raw/"cadence_word_reveal.wav").stat().st_size>1000
g=root/"app/build.gradle";v=g.read_text()
v=re.sub(r"versionCode\s+\d+","versionCode 103",v,count=1)
v=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '2.03'",v,count=1)
g.write_text(v)
print("PASS: layered 24-second orchestral-style mood scores, higher playback level, and per-word reveal sound.")
