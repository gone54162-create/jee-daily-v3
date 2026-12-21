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
        center.setScaleX(.42f); center.setScaleY(.42f);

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
        reveal.setDuration(2750L);
        reveal.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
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
            center.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(760L)
                .setInterpolator(new android.view.animation.OvershootInterpolator(0.72f)).start();
        },2050L);
        // The original two-note Cadence signature lands as the completed loop settles.
        frame.postDelayed(()->{if(!isFinishing())CadenceUiSounds.play(this,"launch");},2860L);
        frame.postDelayed(()->{
            if(!isFinishing() && content==null) show("focus");
        },4050L);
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
