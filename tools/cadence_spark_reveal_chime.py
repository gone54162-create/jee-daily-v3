from pathlib import Path
import math, struct, wave

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

splash=r'''
    private void showCadenceSplash() {
        android.widget.FrameLayout frame = new android.widget.FrameLayout(this);
        frame.setBackgroundColor(Color.BLACK);
        frame.setAlpha(1f);

        CadenceSparkRevealView spark = new CadenceSparkRevealView(this);
        frame.addView(spark,new android.widget.FrameLayout.LayoutParams(-1,-1));

        LinearLayout center = new LinearLayout(this);
        center.setOrientation(LinearLayout.VERTICAL);
        center.setGravity(Gravity.CENTER);
        center.setAlpha(0f);
        center.setScaleX(.92f); center.setScaleY(.92f);

        android.widget.FrameLayout logoFrame = new android.widget.FrameLayout(this);
        logoFrame.setClipChildren(false); logoFrame.setClipToPadding(false);
        logoFrame.addView(new PenroseProgressView(this,1f),
            new android.widget.FrameLayout.LayoutParams(dp(270),dp(250),Gravity.CENTER));
        center.addView(logoFrame,new LinearLayout.LayoutParams(dp(290),dp(270)));

        TextView name=txt("CADENCE",17,0xffe6d7f5,true);
        name.setGravity(Gravity.CENTER); name.setLetterSpacing(.24f);
        center.addView(name,m(-1,-2,0,dp(10),0,4));
        TextView line=txt("YOUR DAILY RHYTHM",9,0xff9f95aa,true);
        line.setGravity(Gravity.CENTER); line.setLetterSpacing(.18f);
        center.addView(line,m(-1,-2,0,dp(3),0,0));
        frame.addView(center,new android.widget.FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
        setContentView(frame);

        android.animation.ValueAnimator reveal=android.animation.ValueAnimator.ofFloat(0f,1f);
        reveal.setDuration(900L);
        reveal.setInterpolator(new android.view.animation.DecelerateInterpolator());
        reveal.addUpdateListener(a->{
            float f=(Float)a.getAnimatedValue();
            spark.setReveal(f);
            int from=0xff000000,to=0xff0b0811;
            int color=android.graphics.Color.rgb(
                (int)(android.graphics.Color.red(from)+(android.graphics.Color.red(to)-android.graphics.Color.red(from))*f),
                (int)(android.graphics.Color.green(from)+(android.graphics.Color.green(to)-android.graphics.Color.green(from))*f),
                (int)(android.graphics.Color.blue(from)+(android.graphics.Color.blue(to)-android.graphics.Color.blue(from))*f));
            frame.setBackgroundColor(color);
        });
        reveal.start();

        frame.postDelayed(()->{
            if(isFinishing())return;
            center.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(360L)
                .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        },850L);
        // The original two-note Cadence signature lands as the completed loop settles.
        frame.postDelayed(()->{if(!isFinishing())CadenceUiSounds.play(this,"launch");},1260L);
        frame.postDelayed(()->{
            if(!isFinishing() && content==null) show("focus");
        },1800L);
    }

    private final class CadenceSparkRevealView extends View {
        private final android.graphics.Paint glow=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.Path path=new android.graphics.Path();
        private float reveal=0f;
        CadenceSparkRevealView(Context c){super(c);setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
        void setReveal(float f){reveal=Math.max(0f,Math.min(1f,f));invalidate();}
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            float cx=w*.5f,top=h*.5f-dp(132),right=cx+dp(116),left=cx-dp(116),bottom=h*.5f+dp(100);
            path.reset();path.moveTo(cx,top);path.lineTo(right,bottom);path.lineTo(left,bottom);path.close();
            android.graphics.PathMeasure pm=new android.graphics.PathMeasure(path,true);
            float len=pm.getLength(),distance=len*reveal;
            android.graphics.Path trail=new android.graphics.Path();
            pm.getSegment(0f,distance,trail,true);

            // Broad backlight blooms behind the growing trace before the solid logo appears.
            glow.setStyle(android.graphics.Paint.Style.STROKE);
            glow.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            glow.setStrokeJoin(android.graphics.Paint.Join.ROUND);
            glow.setStrokeWidth(dp(25));
            glow.setColor(0x365f20a0);
            glow.setShadowLayer(dp(34),0,dp(5),0xff8d42d0);
            c.drawPath(trail,glow);
            glow.clearShadowLayer();
            glow.setStrokeWidth(dp(7));
            glow.setColor(0xff9a50e5);
            glow.setShadowLayer(dp(19),0,0,0xffa95cff);
            c.drawPath(trail,glow);
            glow.clearShadowLayer();
            glow.setStrokeWidth(dp(2.2f));
            glow.setColor(0xffe9caff);
            c.drawPath(trail,glow);

            if(reveal<.999f){
                float[] pos=new float[2],tan=new float[2];
                if(pm.getPosTan(Math.max(0f,Math.min(len-.1f,distance)),pos,tan)){
                    float radius=dp(5.5f);
                    glow.setStyle(android.graphics.Paint.Style.FILL);
                    glow.setShader(new android.graphics.RadialGradient(pos[0],pos[1],dp(30),
                        new int[]{0xffffffff,0xffe9c7ff,0x997d35c2,0x007d35c2},
                        new float[]{0f,.15f,.48f,1f},android.graphics.Shader.TileMode.CLAMP));
                    glow.setShadowLayer(dp(20),0,0,0xffb66cff);
                    c.drawCircle(pos[0],pos[1],radius,glow);
                    glow.clearShadowLayer();glow.setShader(null);
                }
            }
        }
    }
'''
s=replace_method(s,"    private void showCadenceSplash()",splash)

# The Penrose object must not spin. Keep only its restrained travelling silver highlight.
s=s.replace('        private float spin=0f,lightPhase=0f;\n        private android.animation.ValueAnimator spinMotion,lightMotion;',
            '        private float lightPhase=0f;\n        private android.animation.ValueAnimator lightMotion;',1)
start=s.find('        @Override protected void onAttachedToWindow(){',s.find('private final class PenroseProgressView'))
end=s.find('        private android.graphics.Path quad(',start)
if start<0 or end<0: raise RuntimeError("Could not locate Penrose motion lifecycle")
s=s[:start]+'''        @Override protected void onAttachedToWindow(){
            super.onAttachedToWindow();
            if(lightMotion==null){
                lightMotion=android.animation.ValueAnimator.ofFloat(0f,1f);
                lightMotion.setDuration(3300L);
                lightMotion.setRepeatCount(android.animation.ValueAnimator.INFINITE);
                lightMotion.setInterpolator(new android.view.animation.LinearInterpolator());
                lightMotion.addUpdateListener(a->{lightPhase=(Float)a.getAnimatedValue();invalidate();});
            }
            if(!lightMotion.isStarted())lightMotion.start();
        }
        @Override protected void onDetachedFromWindow(){
            if(lightMotion!=null)lightMotion.cancel();
            super.onDetachedFromWindow();
        }
''' + s[end:]
# Remove the old camera transform and draw directly in the fixed front-facing pose.
old='''            float centreX=w*.5f,centreY=h*.5f;
            android.graphics.Camera camera=new android.graphics.Camera();
            camera.rotateY(spin);camera.rotateX(3.5f);
            android.graphics.Matrix perspective=new android.graphics.Matrix();
            camera.getMatrix(perspective);perspective.preTranslate(-centreX,-centreY);perspective.postTranslate(centreX,centreY);
            c.save();c.concat(perspective);
'''
if old not in s: raise RuntimeError("Old Penrose camera transform not found")
s=s.replace(old,"",1)
s=s.replace('paint.setStyle(android.graphics.Paint.Style.FILL);c.restore();','paint.setStyle(android.graphics.Paint.Style.FILL);',1)

# Remove the transparent cut-outs that caused the black circular holes at the three joints.
# The overpass faces/caps are retained and painted over the continuous beam underneath.
clear_block = '''            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            paint.setStrokeWidth(half*2f+dp(3));paint.setXfermode(new android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.CLEAR));
            c.drawLine(bx,by,bx+bcx*dp(24),by+bcy*dp(24),paint);
            c.drawLine(cx,cy,cx+cax*dp(24),cy+cay*dp(24),paint);
            c.drawLine(ax,ay,ax+abx*dp(24),ay+aby*dp(24),paint);
            paint.setXfermode(null);paint.setStyle(android.graphics.Paint.Style.FILL);'''
if clear_block not in s:
    raise RuntimeError("Penrose transparent joint-cut block not found")
s=s.replace(clear_block,'''            // Keep the beam continuous beneath each overpass; no CLEAR/Xfermode cut-outs.
            paint.setXfermode(null);paint.setStyle(android.graphics.Paint.Style.FILL);''',1)

# Build a distinct, original two-part 'tu-ding' startup signature with soft metallic partials and a gentle tail.
raw=Path("app/src/main/res/raw");raw.mkdir(parents=True,exist_ok=True)
rate=44100;duration=1.62;frames=int(rate*duration)
notes=[(0.00,392.00,0.34,0.34),(0.24,587.33,0.26,0.31),(0.24,783.99,0.12,0.27)]
with wave.open(str(raw/"cadence_ui_launch.wav"),"wb") as out:
    out.setnchannels(1);out.setsampwidth(2);out.setframerate(rate)
    data=bytearray()
    for i in range(frames):
        t=i/rate;value=0.0
        for start,freq,amp,decay in notes:
            x=t-start
            if x<0: continue
            attack=min(1.0,x/0.012)
            env=attack*math.exp(-x/decay)
            fundamental=math.sin(2*math.pi*freq*x)
            metallic=0.19*math.sin(2*math.pi*freq*2.76*x+0.3)
            soft=0.07*math.sin(2*math.pi*freq*3.93*x)
            value+=(fundamental+metallic+soft)*amp*env
        # Very quiet delayed reflections provide a short spacious tail without sounding like an alarm.
        if t>0.06:
            value+=0.075*math.sin(2*math.pi*392*(t-.06))*math.exp(-(t-.06)/0.42)
        sample=max(-1.0,min(1.0,value*0.42))
        data+=struct.pack("<h",int(sample*32767))
    out.writeframes(data)

p.write_text(s)
print("Applied spark-trace Penrose reveal, static dashboard geometry, and original Cadence tu-ding chime.")


# Replace the rounded-stroke approximation with square-section extruded beam geometry.
# This runs after the splash patch so the final source always contains the geometric loop.
src=p.read_text()
def replace_inner_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing Penrose method: "+signature)
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed Penrose method: "+signature)

face=r'''
        private void face(android.graphics.Canvas c,float x1,float y1,float x2,float y2,float half,boolean purple){
            float dx=x2-x1,dy=y2-y1,len=(float)Math.hypot(dx,dy);if(len<1)return;
            float nx=-dy/len,ny=dx/len,ex=dp(9),ey=dp(8);
            float ax=x1+nx*half,ay=y1+ny*half,bx=x2+nx*half,by=y2+ny*half;
            float cx=x2-nx*half,cy=y2-ny*half,dx0=x1-nx*half,dy0=y1-ny*half;
            android.graphics.Path upper=quad(new float[]{ax,ay,bx,by,bx+ex,by+ey,ax+ex,ay+ey});
            android.graphics.Path lower=quad(new float[]{dx0,dy0,cx,cy,cx+ex,cy+ey,dx0+ex,dy0+ey});
            android.graphics.Path front=quad(new float[]{ax,ay,bx,by,cx,cy,dx0,dy0});
            paint.setStyle(android.graphics.Paint.Style.FILL);paint.setShader(null);paint.setColor(0xff17111f);
            paint.setShadowLayer(dp(7),dp(2),dp(4),0x995b3c78);c.drawPath(front,paint);paint.clearShadowLayer();
            paint.setShader(new android.graphics.LinearGradient(0,Math.min(y1,y2),0,Math.max(y1,y2)+ey,
                purple?new int[]{0xffa96bd4,0xff542477,0xff321443}:new int[]{0xff9a91a8,0xff4c4659,0xff292532},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawPath(upper,paint);
            paint.setShader(new android.graphics.LinearGradient(0,Math.min(y1,y2),0,Math.max(y1,y2)+ey,
                purple?new int[]{0xff6f399c,0xff321643,0xff1d1028}:new int[]{0xff625d70,0xff302b3a,0xff1b1822},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawPath(lower,paint);paint.setShader(null);
            paint.setShader(new android.graphics.LinearGradient(ax,ay,cx,cy,
                purple?new int[]{0xfff4eaff,0xffc98cf5,0xff7d3db2}:new int[]{0xfffffeff,0xffe1dce8,0xffaaa5b3},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawPath(front,paint);paint.setShader(null);paint.clearShadowLayer();
            // Straight, narrow machined arrises: square caps and miter joins, never round tube edges.
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeCap(android.graphics.Paint.Cap.SQUARE);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);paint.setStrokeWidth(dp(1.35f));
            paint.setColor(purple?0xffffeaff:0xffffffff);c.drawLine(ax,ay,bx,by,paint);
            paint.setStrokeWidth(dp(1));paint.setColor(purple?0xff5b287f:0xff716b7c);c.drawLine(dx0,dy0,cx,cy,paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);
        }
'''
cap=r'''
        private void cap(android.graphics.Canvas c,float x,float y,float ux,float uy,float half,boolean purple){
            float nx=-uy,ny=ux,ex=dp(9),ey=dp(8);
            android.graphics.Path p=quad(new float[]{x+nx*half,y+ny*half,x-nx*half,y-ny*half,
                x-nx*half+ex,y-ny*half+ey,x+nx*half+ex,y+ny*half+ey});
            paint.setShader(new android.graphics.LinearGradient(x+nx*half,y+ny*half,x-nx*half,y-ny*half,
                purple?new int[]{0xffffeaff,0xffa75edc,0xff4b1d6b}:new int[]{0xfffffeff,0xffb7b1c1,0xff4d4858},null,android.graphics.Shader.TileMode.CLAMP));
            paint.setStyle(android.graphics.Paint.Style.FILL);paint.setColor(Color.WHITE);paint.setShadowLayer(dp(5),dp(1),dp(3),purple?0x997c3db8:0x66443a58);c.drawPath(p,paint);
            paint.clearShadowLayer();paint.setShader(null);paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeCap(android.graphics.Paint.Cap.SQUARE);paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeWidth(dp(1.2f));paint.setColor(purple?0xfff7eaff:0xfff5f1fb);c.drawPath(p,paint);paint.setStyle(android.graphics.Paint.Style.FILL);
        }
'''
beam=r'''
        private void beam(android.graphics.Canvas c,float sx,float sy,float ex,float ey,float half,float amount,boolean purple,boolean capEnd){
            float dx=ex-sx,dy=ey-sy,len=(float)Math.hypot(dx,dy);if(len<1||amount<=0)return;
            float ux=dx/len,uy=dy/len;
            // The start is the underpass corner. Leave a clean square gap for the crossing beam.
            float inset=dp(25),available=Math.max(0,len-inset),used=available*Math.min(1f,amount);
            float x1=sx+ux*inset,y1=sy+uy*inset,x2=x1+ux*used,y2=y1+uy*used;
            face(c,x1,y1,x2,y2,half,purple);
            if(capEnd&&amount>=.999f)cap(c,x2,y2,ux,uy,half,purple);
        }
'''
onDraw=r'''
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            float ax=w*.5f,ay=dp(22),bx=w-dp(36),by=h-dp(26),cx=dp(36),cy=h-dp(26),half=dp(17);
            float abLen=(float)Math.hypot(bx-ax,by-ay),bcLen=(float)Math.hypot(cx-bx,cy-by),caLen=(float)Math.hypot(ax-cx,ay-cy);
            float abx=(bx-ax)/abLen,aby=(by-ay)/abLen,bcx=(cx-bx)/bcLen,bcy=(cy-by)/bcLen,cax=(ax-cx)/caLen,cay=(ay-cy)/caLen;
            float inset=dp(25),ab=Math.max(1,abLen-inset),bc=Math.max(1,bcLen-inset),ca=Math.max(1,caLen-inset);
            float remain=progress*(ab+bc+ca);
            float fa=Math.max(0f,Math.min(1f,remain/ab));remain-=ab;
            float fb=Math.max(0f,Math.min(1f,remain/bc));remain-=bc;
            float fc=Math.max(0f,Math.min(1f,remain/ca));
            // Three square-section solid beams. Each begins after its underpass corner.
            beam(c,ax,ay,bx,by,half,1f,false,false);
            beam(c,bx,by,cx,cy,half,1f,false,false);
            beam(c,cx,cy,ax,ay,half,1f,false,false);
            // Progress is painted onto the actual front faces, following the loop in sequence.
            beam(c,ax,ay,bx,by,half,fa,true,fa>=.999f);
            beam(c,bx,by,cx,cy,half,fb,true,fb>=.999f);
            beam(c,cx,cy,ax,ay,half,fc,true,fc>=.999f);
            // Rebuild the three overpass noses last. This creates the cyclic A-under/B-over
            // relationship at every corner without circular masks, holes, or exposed pipe ends.
            float over=dp(29);
            boolean abTop=fa>=Math.max(0f,1f-over/Math.max(1f,ab));
            boolean bcTop=fb>=Math.max(0f,1f-over/Math.max(1f,bc));
            boolean caTop=fc>=Math.max(0f,1f-over/Math.max(1f,ca));
            face(c,bx-abx*over,by-aby*over,bx,by,half,abTop);cap(c,bx,by,abx,aby,half,abTop);
            face(c,cx-bcx*over,cy-bcy*over,cx,cy,half,bcTop);cap(c,cx,cy,bcx,bcy,half,bcTop);
            face(c,ax-cax*over,ay-cay*over,ax,ay,half,caTop);cap(c,ax,ay,cax,cay,half,caTop);
            // Thin specular light travels around the fixed loop; the object itself never rotates.
            android.graphics.Path perimeter=new android.graphics.Path();perimeter.moveTo(ax,ay);perimeter.lineTo(bx,by);perimeter.lineTo(cx,cy);perimeter.close();
            android.graphics.PathMeasure measure=new android.graphics.PathMeasure(perimeter,true);
            float length=measure.getLength(),head=lightPhase*length,span=length*.075f;android.graphics.Path streak=new android.graphics.Path();
            if(head+span<=length)measure.getSegment(head,head+span,streak,true);
            else{measure.getSegment(head,length,streak,true);measure.getSegment(0,(head+span)-length,streak,true);}
            paint.setShader(null);paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeCap(android.graphics.Paint.Cap.SQUARE);paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeWidth(dp(2.2f));paint.setColor(0xfff8f5ff);paint.setShadowLayer(dp(8),0,0,0xffd5b5ff);
            c.drawPath(streak,paint);paint.clearShadowLayer();paint.setStyle(android.graphics.Paint.Style.FILL);
        }
'''
src=replace_inner_method(src,'        private void face(',face)
src=replace_inner_method(src,'        private void cap(',cap)
src=replace_inner_method(src,'        private void beam(',beam)
penrose_start=src.find('private final class PenroseProgressView extends View {')
if penrose_start<0: raise RuntimeError('Penrose class anchor missing')
tail=replace_inner_method(src[penrose_start:],'        @Override protected void onDraw(android.graphics.Canvas c){',onDraw)
src=src[:penrose_start]+tail
p.write_text(src)
print('Applied square-section geometric Penrose loop with explicit underpass gaps and overpass noses.')


# Make UI sound playback deterministic. SoundPool loads asynchronously; queue events
# until their sample is ready instead of silently dropping the first launch/tap.
ui=Path("app/src/main/java/com/jeedaily/v3/CadenceUiSounds.java")
ui.write_text(r'''
package com.jeedaily.v3;
import android.content.Context;
import android.media.AudioAttributes;
import android.media.SoundPool;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

final class CadenceUiSounds {
    private static SoundPool pool;
    private static final Set<Integer> loaded=new HashSet<>();
    private static final Map<String,Integer> ids=new HashMap<>();
    private static final ArrayDeque<String> pending=new ArrayDeque<>();
    private CadenceUiSounds(){}
    private static synchronized void init(Context context){
        if(pool!=null)return;
        AudioAttributes a=new AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_MEDIA)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build();
        pool=new SoundPool.Builder().setMaxStreams(6).setAudioAttributes(a).build();
        pool.setOnLoadCompleteListener((sp,id,status)->{
            synchronized(CadenceUiSounds.class){
                if(status==0)loaded.add(id);
                flushPending();
            }
        });
        Context app=context.getApplicationContext();
        ids.put("tap",pool.load(app,R.raw.cadence_ui_tap,1));
        ids.put("page",pool.load(app,R.raw.cadence_ui_page,1));
        ids.put("back",pool.load(app,R.raw.cadence_ui_back,1));
        ids.put("save",pool.load(app,R.raw.cadence_ui_save,1));
        ids.put("select",pool.load(app,R.raw.cadence_ui_select,1));
        ids.put("start",pool.load(app,R.raw.cadence_ui_start,1));
        ids.put("complete",pool.load(app,R.raw.cadence_ui_complete,1));
        ids.put("launch",pool.load(app,R.raw.cadence_ui_launch,1));
    }
    private static int resolve(String event){
        Integer id=ids.get(event);
        if(id==null)id=ids.get("tap");
        return id==null?0:id;
    }
    private static void playLoaded(String event){
        int id=resolve(event);
        if(pool!=null&&id!=0&&loaded.contains(id))pool.play(id,.62f,.62f,1,0,1f);
    }
    private static void flushPending(){
        while(!pending.isEmpty()){
            String event=pending.peekFirst();
            int id=resolve(event);
            if(id==0||!loaded.contains(id))return;
            pending.removeFirst();
            playLoaded(event);
        }
    }
    static synchronized void play(Context c,String event){
        init(c);
        int id=resolve(event);
        if(id!=0&&loaded.contains(id)){
            playLoaded(event);
            return;
        }
        if(pending.size()>=12)pending.removeFirst();
        pending.addLast(event);
    }
}
''')
print("Replaced CadenceUiSounds with queued asynchronous loading and audible media-stream playback.")
