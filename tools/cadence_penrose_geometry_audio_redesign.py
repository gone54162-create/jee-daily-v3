from pathlib import Path
import math, struct, wave, random

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
source = activity.read_text()
class_start = source.find("private final class PenroseProgressView extends View")
signature = "        @Override protected void onDraw(android.graphics.Canvas c){"
start = source.find(signature, class_start)
if class_start < 0 or start < 0:
    raise SystemExit("Active Penrose renderer not found")
brace = source.find("{", start)
depth = 0
end = -1
for i in range(brace, len(source)):
    if source[i] == "{": depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end < 0:
    raise SystemExit("Unbalanced Penrose renderer")

draw = r'''        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float w=getWidth(),h=getHeight();
            if(w<=0||h<=0)return;
            float ax=w*.5f,ay=dp(25),bx=w-dp(40),by=h-dp(30),cx=dp(40),cy=h-dp(30);
            float half=dp(17);
            float[] lens={
                (float)Math.hypot(bx-ax,by-ay)-dp(25),
                (float)Math.hypot(cx-bx,cy-by)-dp(25),
                (float)Math.hypot(ax-cx,ay-cy)-dp(25)
            };
            float total=lens[0]+lens[1]+lens[2];
            float remain=total*Math.max(0f,Math.min(1f,progress));
            float[] amounts=new float[3];
            for(int i=0;i<3;i++){
                amounts[i]=lens[i]<=0?0f:Math.max(0f,Math.min(1f,remain/lens[i]));
                remain-=lens[i];
            }

            // Pass 1: draw all three long beam bodies first. Their starts are
            // recessed behind the next corner, but their end caps are withheld.
            // This prevents each side from becoming an isolated capped cuboid.
            beam(c,ax,ay,bx,by,half,1f,false,false);
            beam(c,bx,by,cx,cy,half,1f,false,false);
            beam(c,cx,cy,ax,ay,half,1f,false,false);

            // Pass 2: the three machined end faces are one shared junction layer.
            // Each end face covers the recessed start of the following beam,
            // producing the alternating over/under T-junction instead of gaps.
            cap(c,bx,by,(bx-ax)/(float)Math.hypot(bx-ax,by-ay),(by-ay)/(float)Math.hypot(bx-ax,by-ay),half,false);
            cap(c,cx,cy,(cx-bx)/(float)Math.hypot(cx-bx,cy-by),(cy-by)/(float)Math.hypot(cx-bx,cy-by),half,false);
            cap(c,ax,ay,(ax-cx)/(float)Math.hypot(ax-cx,ay-cy),(ay-cy)/(float)Math.hypot(ax-cx,ay-cy),half,false);

            // Progress is painted as a second pass over the same solid geometry.
            // Completed sections receive their own cap only when the goal reaches
            // that junction; incomplete sections retain the metallic base below.
            beam(c,ax,ay,bx,by,half,amounts[0],true,false);
            beam(c,bx,by,cx,cy,half,amounts[1],true,false);
            beam(c,cx,cy,ax,ay,half,amounts[2],true,false);
            if(amounts[0]>=.999f)cap(c,bx,by,(bx-ax)/(float)Math.hypot(bx-ax,by-ay),(by-ay)/(float)Math.hypot(bx-ax,by-ay),half,true);
            if(amounts[1]>=.999f)cap(c,cx,cy,(cx-bx)/(float)Math.hypot(cx-bx,cy-by),(cy-by)/(float)Math.hypot(cx-bx,cy-by),half,true);
            if(amounts[2]>=.999f)cap(c,ax,ay,(ax-cx)/(float)Math.hypot(ax-cx,ay-cy),(ay-cy)/(float)Math.hypot(ax-cx,ay-cy),half,true);

            // Fine travelling silver glint, clipped to the visible beam run.
            android.graphics.Path[] paths=new android.graphics.Path[3];
            float[][] pts={{ax,ay,bx,by},{bx,by,cx,cy},{cx,cy,ax,ay}};
            float[] lengths=lens;
            for(int i=0;i<3;i++){
                float dx=pts[i][2]-pts[i][0],dy=pts[i][3]-pts[i][1],len=(float)Math.hypot(dx,dy);
                float ux=dx/Math.max(1f,len),uy=dy/Math.max(1f,len);
                paths[i]=new android.graphics.Path();
                paths[i].moveTo(pts[i][0]+ux*dp(25),pts[i][1]+uy*dp(25));
                paths[i].lineTo(pts[i][2],pts[i][3]);
            }
            if(total>0f){
                float head=lightPhase*total,span=Math.min(dp(38),total*.10f);
                paint.setStyle(android.graphics.Paint.Style.STROKE);
                paint.setStrokeWidth(dp(1.8f));
                paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                paint.setColor(0xfffbfaff);
                paint.setShadowLayer(dp(8),0,0,0x99e5d0ff);
                for(int pass=0;pass<2;pass++){
                    float from=pass==0?head:0f,to=pass==0?Math.min(total,head+span):Math.max(0f,head+span-total);
                    if(to<=from)continue;
                    float cursor=0f;
                    for(int i=0;i<3;i++){
                        float a=Math.max(from,cursor),b=Math.min(to,cursor+lengths[i]);
                        if(b>a){
                            android.graphics.PathMeasure pm=new android.graphics.PathMeasure(paths[i],false);
                            android.graphics.Path streak=new android.graphics.Path();
                            pm.getSegment(a-cursor,b-cursor,streak,true);
                            c.drawPath(streak,paint);
                        }
                        cursor+=lengths[i];
                    }
                }
                paint.clearShadowLayer();
                paint.setStyle(android.graphics.Paint.Style.FILL);
            }
        }'''
source = source[:start] + draw + source[end:]
if "beam(c,ax,ay,bx,by,half,1f,false,false);" not in draw or "cap(c,bx,by" not in draw:
    raise SystemExit("Two-pass Penrose junction renderer verification failed")
activity.write_text(source)

# A richer original startup signature: muted piano-like D chord, glassy fifth,
# high harmonic sparkle and quiet stereo room reflections. No sampled/copyrighted audio.
out_path = Path("app/src/main/res/raw/cadence_ui_launch.wav")
rate = 48000
duration = 1.55
n = int(rate * duration)
left = [0.0] * n
right = [0.0] * n
random.seed(12)

def add_voice(start, freq, amp, decay, attack, pan, partials):
    offset = int(start * rate)
    for i in range(n-offset):
        t = i / rate
        if t > 1.15: break
        a = min(1.0, t/max(0.001,attack))
        env = (a*a*(3-2*a)) * math.exp(-t/decay)
        v = 0.0
        for ratio, level, fall in partials:
            v += level * math.sin(2*math.pi*freq*ratio*t + 0.08*ratio) * math.exp(-t/fall)
        sample = amp * env * v
        # Small stereo spread keeps the cue spacious without sounding like a ping.
        left[offset+i] += sample * (1.0-pan)*0.5
        right[offset+i] += sample * (1.0+pan)*0.5

# Warm, rounded low note; a softly struck piano-like upper partial.
add_voice(0.00, 146.83, 0.43, 0.72, 0.026, -0.18,
          [(1.0,0.72,0.62),(2.01,0.22,0.34),(3.98,0.055,0.18),(5.4,0.018,0.11)])
add_voice(0.055, 293.66, 0.22, 0.48, 0.012, -0.10,
          [(1.0,0.78,0.38),(2.0,0.15,0.22),(3.0,0.035,0.13)])
# Bright resolving fifth, followed by a delicate octave glint.
add_voice(0.255, 440.00, 0.30, 0.70, 0.014, 0.20,
          [(1.0,0.66,0.62),(2.76,0.18,0.28),(4.18,0.075,0.18),(6.1,0.018,0.10)])
add_voice(0.335, 587.33, 0.095, 0.48, 0.010, 0.34,
          [(1.0,0.72,0.40),(2.4,0.15,0.19),(3.9,0.04,0.12)])

# Soft early reflections with alternating pan, then a diffuse quiet tail.
dry_l, dry_r = left[:], right[:]
for delay, gain, pan in ((0.083,0.105,-0.45),(0.137,0.072,0.42),(0.224,0.042,-0.22),(0.319,0.021,0.18)):
    shift = int(delay*rate)
    for i in range(shift,n):
        left[i] += dry_r[i-shift]*gain*(1-pan)*0.5
        right[i] += dry_l[i-shift]*gain*(1+pan)*0.5
peak=max(max(abs(x) for x in left),max(abs(x) for x in right)) or 1.0
scale=min(0.68/peak,1.0)
with wave.open(str(out_path),"wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(rate)
    frames=bytearray()
    for l,r in zip(left,right):
        frames += struct.pack("<hh",int(max(-1,min(1,l*scale))*32767),int(max(-1,min(1,r*scale))*32767))
    f.writeframes(frames)

print("Installed two-pass interlocking Penrose junctions and a layered stereo launch signature.")
