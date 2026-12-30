from pathlib import Path
import math, struct, wave

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
source = activity.read_text()

# Replace only the active Penrose onDraw method. The helper methods face(), cap(),
# and beam() already construct dimensional beam faces, end caps and inset underpasses.
class_start = source.find("private final class PenroseProgressView extends View")
signature = "        @Override protected void onDraw(android.graphics.Canvas c){"
start = source.find(signature, class_start)
if class_start < 0 or start < 0:
    raise SystemExit("Penrose renderer or onDraw method not found")
brace = source.find("{", start)
depth = 0
end = -1
for i in range(brace, len(source)):
    if source[i] == "{":
        depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end < 0:
    raise SystemExit("Penrose onDraw braces are unbalanced")

draw = r'''        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float w=getWidth(),h=getHeight();
            if(w<=0||h<=0)return;

            float ax=w*.5f,ay=dp(25),bx=w-dp(40),by=h-dp(30);
            float cx=dp(40),cy=h-dp(30),half=dp(17),trim=dp(25);

            // Three solid rectangular beams form the impossible loop. At every
            // junction the incoming beam has a visible end cap (overpass), while
            // the outgoing beam starts inset behind it (underpass). The cyclic
            // order is A->B, B->C, C->A, so all three junctions alternate cleanly.
            beam(c,ax,ay,bx,by,half,1f,false,true);
            beam(c,bx,by,cx,cy,half,1f,false,true);
            beam(c,cx,cy,ax,ay,half,1f,false,true);

            float l0=Math.max(0f,(float)Math.hypot(bx-ax,by-ay)-trim);
            float l1=Math.max(0f,(float)Math.hypot(cx-bx,cy-by)-trim);
            float l2=Math.max(0f,(float)Math.hypot(ax-cx,ay-cy)-trim);
            float total=l0+l1+l2,remaining=total*Math.max(0f,Math.min(1f,progress));
            float p0=l0<=0?0:Math.min(1f,remaining/l0);remaining-=l0;
            float p1=l1<=0?0:Math.min(1f,Math.max(0f,remaining)/l1);remaining-=l1;
            float p2=l2<=0?0:Math.min(1f,Math.max(0f,remaining)/l2);

            // Purple progress follows the same beam geometry and preserves the
            // exact over/under cap order instead of painting a plain triangle.
            beam(c,ax,ay,bx,by,half,p0,true,true);
            beam(c,bx,by,cx,cy,half,p1,true,true);
            beam(c,cx,cy,ax,ay,half,p2,true,true);

            // A restrained travelling silver glint runs along the three exposed
            // beam faces. It never rotates or changes the Penrose construction.
            android.graphics.Path[] paths=new android.graphics.Path[3];
            float[][] points={{ax,ay,bx,by},{bx,by,cx,cy},{cx,cy,ax,ay}};
            float[] lengths={l0,l1,l2};
            for(int i=0;i<3;i++){
                float dx=points[i][2]-points[i][0],dy=points[i][3]-points[i][1];
                float len=(float)Math.hypot(dx,dy);
                float ux=dx/Math.max(1f,len),uy=dy/Math.max(1f,len);
                paths[i]=new android.graphics.Path();
                paths[i].moveTo(points[i][0]+ux*trim,points[i][1]+uy*trim);
                paths[i].lineTo(points[i][2],points[i][3]);
            }
            float pathTotal=l0+l1+l2;
            if(pathTotal>0f){
                float head=lightPhase*pathTotal,span=Math.min(dp(42),pathTotal*.12f);
                paint.setStyle(android.graphics.Paint.Style.STROKE);
                paint.setStrokeWidth(dp(2.1f));
                paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
                paint.setColor(0xfffbfaff);
                paint.setShadowLayer(dp(7),0,0,0x99e5d0ff);
                for(int pass=0;pass<2;pass++){
                    float from=pass==0?head:0f;
                    float to=pass==0?Math.min(pathTotal,head+span):Math.max(0f,head+span-pathTotal);
                    if(to<=from)continue;
                    float cursor=0f;
                    for(int i=0;i<3;i++){
                        float segStart=Math.max(from,cursor),segEnd=Math.min(to,cursor+lengths[i]);
                        if(segEnd>segStart){
                            android.graphics.PathMeasure pm=new android.graphics.PathMeasure(paths[i],false);
                            android.graphics.Path streak=new android.graphics.Path();
                            pm.getSegment(segStart-cursor,segEnd-cursor,streak,true);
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
if "beam(c,ax,ay,bx,by,half,1f,false,true);" not in draw or "beam(c,bx,by,cx,cy,half,1f,false,true);" not in draw or "beam(c,cx,cy,ax,ay,half,1f,false,true);" not in draw:
    raise SystemExit("Three-beam Penrose junction verification failed")
if "front.close();" in draw or "front.close();" in source[start:end]:
    raise SystemExit("Plain closed-triangle renderer remains active")

# The splash sound is an original, soft two-note fifth: warm D4 followed by A4.
# Smooth attacks, gentle exponential decay and quiet early reflections avoid a
# sharp notification-like click or brittle high-frequency metallic ring.
raw = Path("app/src/main/res/raw/cadence_ui_launch.wav")
sample_rate = 44100
duration = 1.18
count = int(sample_rate * duration)
audio = [0.0] * count

def add_note(start_seconds, frequency, amplitude, decay, attack, brightness):
    start_index = int(start_seconds * sample_rate)
    for i in range(count - start_index):
        t = i / sample_rate
        if t > 0.86:
            break
        attack_env = min(1.0, t / attack)
        attack_env = attack_env * attack_env * (3.0 - 2.0 * attack_env)
        envelope = attack_env * math.exp(-t / decay)
        fundamental = math.sin(2.0 * math.pi * frequency * t)
        second = math.sin(2.0 * math.pi * frequency * 2.002 * t + 0.12)
        third = math.sin(2.0 * math.pi * frequency * 3.01 * t + 0.31)
        value = amplitude * envelope * (fundamental + brightness * 0.19 * second + brightness * 0.035 * third)
        audio[start_index + i] += value

add_note(0.00, 293.66, 0.39, 0.47, 0.018, 0.70)  # D4: warm lower note
add_note(0.27, 440.00, 0.31, 0.56, 0.016, 0.82)  # A4: brighter resolving fifth

# Quiet, short room reflections add space without turning the cue into an echo.
dry = audio[:]
for delay, gain in ((0.075, 0.105), (0.142, 0.062), (0.218, 0.032)):
    shift = int(delay * sample_rate)
    for i in range(shift, count):
        audio[i] += dry[i - shift] * gain

peak = max(abs(x) for x in audio) or 1.0
scale = min(0.72 / peak, 1.0)
with wave.open(str(raw), "wb") as out:
    out.setnchannels(1)
    out.setsampwidth(2)
    out.setframerate(sample_rate)
    out.writeframes(b"".join(
        struct.pack("<h", int(max(-1.0, min(1.0, value * scale)) * 32767))
        for value in audio
    ))

# Keep launch playback independent from SoundPool and soften its output slightly.
sounds = Path("app/src/main/java/com/jeedaily/v3/CadenceUiSounds.java")
ui = sounds.read_text()
if "static void playLaunch(Context context)" not in ui:
    raise SystemExit("Dedicated launch playback method missing")
ui = ui.replace("player.setVolume(1f,1f);", "player.setVolume(.82f,.82f);", 1)
sounds.write_text(ui)

if "lightPhase*pathTotal" not in source or "beam(c,ax,ay,bx,by,half,p0,true,true);" not in source:
    raise SystemExit("Penrose progress or travelling highlight verification failed")
activity.write_text(source)
if raw.stat().st_size < 40000:
    raise SystemExit("Generated launch chime is unexpectedly small")
print("Cadence Penrose over/under junctions and softer two-note launch chime repaired.")
