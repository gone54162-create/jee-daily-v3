from pathlib import Path
import math, struct, wave, re, sys

root=Path(sys.argv[1])
raw=root/"app/src/main/res/raw"
raw.mkdir(parents=True,exist_ok=True)
java=root/"app/src/main/java/com/jeedaily/v3"
java.mkdir(parents=True,exist_ok=True)
rate=22050
duration=30
total=rate*duration
tau=2*math.pi

def envelope(t):
    return max(0.0,min(1.0,t/4.0,(duration-t)/4.0))
def sine(freq,t,phase=0.0):
    return math.sin(tau*freq*t+phase)
def warm_strings(freqs,t,level,brightness=.22):
    # Smooth, rounded harmonics; deliberately avoid bright sawtooth and noisy transients.
    out=0.0
    for f in freqs:
        vibrato=1.0+0.0015*math.sin(tau*4.4*t)
        out += .72*sine(f*vibrato,t)+brightness*.20*sine(2*f*vibrato,t+.03)+.06*sine(3*f,t)
    return level*out/len(freqs)
def slow_bloom(t,period=8.0):
    return .38+.62*(.5-.5*math.cos(tau*(t%period)/period))
def score(kind,t):
    env=envelope(t)
    if kind=="calm":
        chords=[[130.81,164.81,196.00,261.63],
                [110.00,146.83,174.61,220.00],
                [98.00,130.81,164.81,196.00],
                [116.54,146.83,174.61,233.08]]
        idx=int(t/7.5)%4
        c=chords[idx]
        pad=warm_strings(c,t,.19,.18)
        low=.075*sine(c[0]/2,t)
        airy=.035*(sine(c[2]*2,t)+.55*sine(c[3]*2,t))
        slow_note=.025*sine(c[1],t*.5)
        return env*(pad+low+airy+slow_note)
    if kind=="playful":
        chords=[[261.63,329.63,392.00],[293.66,349.23,440.00],
                [246.94,329.63,392.00],[261.63,311.13,392.00]]
        idx=int(t/6)%4
        c=chords[idx]
        # Rounded marimba-like notes with long, soft decays and no click attack.
        beat=1.0
        pos=t%beat
        step=int(t/beat)%4
        note=[c[2],c[1],c[0]*2,c[1]][step]
        pluck=.10*sine(note,t)*(.35+.65*math.exp(-pos*1.7))
        cushion=warm_strings(c,t,.105,.12)
        bell=.018*sine(note*2,t)*(.25+.75*math.exp(-pos*1.2))
        return env*(pluck+cushion+bell)
    # Emotionally intense, but gentle: low cello-like bed, legato upper strings,
    # slow harmonic rise and a soft repeating pulse. No drums, impacts or harsh attacks.
    chords=[[73.42,110.00,146.83,220.00],
            [65.41,98.00,130.81,196.00],
            [58.27,87.31,116.54,174.61],
            [69.30,103.83,138.59,207.65]]
    idx=int(t/7.5)%4
    c=chords[idx]
    bed=warm_strings(c,t,.22,.16)
    cello=.13*sine(c[0],t)+.055*sine(c[0]*1.5,t)
    high=warm_strings([c[2]*2,c[3]*1.5],t,.065,.10)*slow_bloom(t,10)
    pulse=.022*sine(c[1]/2,t)*(.5+.5*math.sin(tau*t/3.2))
    swell=.045*warm_strings([c[1],c[2],c[3]],t,.8,.08)*slow_bloom(t,12)
    return env*(bed+cello+high+pulse+swell)

# Export at a deliberately restrained peak. All three moods share the same soft timbre.
for mood in ("calm","playful","intense"):
    with wave.open(str(raw/f"cadence_score_{mood}.wav"),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate)
        buf=bytearray()
        for i in range(total):
            t=i/rate
            v=score(mood,t)*.72
            spread=.012*math.sin(tau*.09*t)
            left=max(-.75,min(.75,v*(.99+spread)))
            right=max(-.75,min(.75,v*(.99-spread)))
            buf.extend(struct.pack("<hh",int(left*32767),int(right*32767)))
        w.writeframes(buf)

# Very soft rounded felt-like cue: slow attack, sine-only tone, no click/noise.
with wave.open(str(raw/"cadence_word_reveal.wav"),"wb") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
    buf=bytearray()
    length=int(rate*.16)
    for i in range(length):
        t=i/rate
        attack=min(1.0,t/.045)
        release=math.exp(-max(0.0,t-.045)*24.0)
        tone=math.sin(tau*493.88*t)+.18*math.sin(tau*739.99*t)
        v=.105*attack*release*tone
        buf.extend(struct.pack("<h",int(max(-.3,min(.3,v))*32767)))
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
        wordPool=new SoundPool.Builder().setMaxStreams(2).setAudioAttributes(attrs).build();
        wordPool.setOnLoadCompleteListener((pool,id,status)->{if(status==0&&id==wordSample)wordReady=true;});
        wordSample=wordPool.load(context.getApplicationContext(),R.raw.cadence_word_reveal,1);
    }
    public static synchronized void playWordTick(Context context,int index){
        prepareWordTick(context);
        long now=android.os.SystemClock.elapsedRealtime();
        if(!wordReady||now-lastWordTick<115)return;
        lastWordTick=now;
        try{wordPool.play(wordSample,.14f,.14f,1,0,1.0f+(index%3)*.012f);}catch(Exception ignored){}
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
        transition.setDuration(1800);transition.setInterpolator(new DecelerateInterpolator());
        transition.addUpdateListener(a->{float v=(Float)a.getAnimatedValue();try{next.setVolume(.42f*v,.42f*v);}catch(Exception ignored){}if(previous!=null)try{previous.setVolume(.42f*(1f-v),.42f*(1f-v));}catch(Exception ignored){}});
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
v=re.sub(r"versionCode\s+\d+","versionCode 104",v,count=1)
v=re.sub(r"versionName\s+['\"][^'\"]+['\"]","versionName '2.04'",v,count=1)
g.write_text(v)
print("PASS: warm legato cinematic soundtrack, softened word cue, no harsh percussion.")
