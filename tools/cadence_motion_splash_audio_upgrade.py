from pathlib import Path
import math, struct, wave

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = activity.read_text()

# A short, branded splash: use the same animated Penrose renderer as the Focus screen.
old = '        getWindow().setNavigationBarColor(Color.BLACK);\n        show("focus");'
new = '        getWindow().setNavigationBarColor(Color.BLACK);\n        showCadenceSplash();'
if old not in s:
    raise SystemExit("Cadence onCreate anchor missing")
s = s.replace(old, new, 1)

splash = r'''
    private void showCadenceSplash() {
        android.widget.FrameLayout frame = new android.widget.FrameLayout(this);
        frame.setBackgroundColor(0xff0b0811);
        frame.setAlpha(0f);
        LinearLayout center = new LinearLayout(this);
        center.setOrientation(LinearLayout.VERTICAL);
        center.setGravity(Gravity.CENTER);
        android.widget.FrameLayout logoFrame = new android.widget.FrameLayout(this);
        logoFrame.setClipChildren(false);
        logoFrame.setClipToPadding(false);
        logoFrame.addView(new PenroseProgressView(this,0.72f),
            new android.widget.FrameLayout.LayoutParams(dp(258),dp(238),Gravity.CENTER));
        center.addView(logoFrame,new LinearLayout.LayoutParams(dp(280),dp(260)));
        TextView name=txt("CADENCE",17,0xffe6d7f5,true);
        name.setGravity(Gravity.CENTER);
        name.setLetterSpacing(.24f);
        center.addView(name,m(-1,-2,0,dp(10),0,4));
        TextView line=txt("YOUR DAILY RHYTHM",9,0xff9f95aa,true);
        line.setGravity(Gravity.CENTER);
        line.setLetterSpacing(.18f);
        center.addView(line,m(-1,-2,0,dp(3),0,0));
        frame.addView(center,new android.widget.FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
        setContentView(frame);
        CadenceUiSounds.play(this,"launch");
        frame.animate().alpha(1f).setDuration(260).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        frame.postDelayed(()->{
            if(!isFinishing() && content==null) show("focus");
        },1450L);
    }
'''
anchor = '    private void show(String target) {'
if anchor not in s:
    raise SystemExit("show() anchor missing")
if "private void showCadenceSplash()" not in s:
    s = s.replace(anchor, splash + "\n" + anchor, 1)

# Add camera-based perspective motion and a travelling silver highlight to the solid-beam Penrose.
needle = '        private float progress; private final float targetProgress;'
replace = '''        private float progress; private final float targetProgress;
        private float spin=0f,lightPhase=0f;
        private android.animation.ValueAnimator spinMotion,lightMotion;'''
if needle not in s:
    raise SystemExit("Penrose fields anchor missing")
s = s.replace(needle, replace, 1)

needle = '        private android.graphics.Path quad(float[] p){'
replace = '''        @Override protected void onAttachedToWindow(){
            super.onAttachedToWindow();
            if(spinMotion==null){
                spinMotion=android.animation.ValueAnimator.ofFloat(-8f,8f);
                spinMotion.setDuration(5200L);spinMotion.setRepeatCount(android.animation.ValueAnimator.INFINITE);
                spinMotion.setRepeatMode(android.animation.ValueAnimator.REVERSE);
                spinMotion.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
                spinMotion.addUpdateListener(a->{spin=(Float)a.getAnimatedValue();invalidate();});
            }
            if(lightMotion==null){
                lightMotion=android.animation.ValueAnimator.ofFloat(0f,1f);
                lightMotion.setDuration(2100L);lightMotion.setRepeatCount(android.animation.ValueAnimator.INFINITE);
                lightMotion.setInterpolator(new android.view.animation.LinearInterpolator());
                lightMotion.addUpdateListener(a->{lightPhase=(Float)a.getAnimatedValue();invalidate();});
            }
            if(!spinMotion.isStarted())spinMotion.start();
            if(!lightMotion.isStarted())lightMotion.start();
        }
        @Override protected void onDetachedFromWindow(){
            if(spinMotion!=null)spinMotion.cancel();
            if(lightMotion!=null)lightMotion.cancel();
            super.onDetachedFromWindow();
        }
        private android.graphics.Path quad(float[] p){'''
if needle not in s:
    raise SystemExit("Penrose method anchor missing")
s = s.replace(needle, replace, 1)

needle = '''            super.onDraw(c);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            float ax=w*.5f,ay=dp(22),bx=w-dp(34),by=h-dp(25),cx=dp(34),cy=h-dp(25),half=dp(14);'''
replace = '''            super.onDraw(c);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            float centreX=w*.5f,centreY=h*.5f;
            android.graphics.Camera camera=new android.graphics.Camera();
            camera.rotateY(spin);camera.rotateX(3.5f);
            android.graphics.Matrix perspective=new android.graphics.Matrix();
            camera.getMatrix(perspective);perspective.preTranslate(-centreX,-centreY);perspective.postTranslate(centreX,centreY);
            c.save();c.concat(perspective);
            float ax=w*.5f,ay=dp(22),bx=w-dp(34),by=h-dp(25),cx=dp(34),cy=h-dp(25),half=dp(14);'''
if needle not in s:
    raise SystemExit("Penrose onDraw start anchor missing")
s = s.replace(needle, replace, 1)

# Replace the three equal-priority corner caps with a cyclic over/under weave.
old = '''            cap(c,ax+abx*dp(10),ay+aby*dp(10),abx,aby,half,false);
            cap(c,bx+bcx*dp(10),by+bcy*dp(10),bcx,bcy,half,false);
            cap(c,cx+cax*dp(10),cy+cay*dp(10),cax,cay,half,false);
            // Each overpass bridge is painted last at its own corner; the three overlaps form a cyclic impossible loop.
            face(c,bx-abx*dp(10),by-aby*dp(10),bx,by,half,false);cap(c,bx,by,abx,aby,half,false);
            face(c,cx-bcx*dp(10),cy-bcy*dp(10),cx,cy,half,false);cap(c,cx,cy,bcx,bcy,half,false);
            face(c,ax-cax*dp(10),ay-cay*dp(10),ax,ay,half,false);cap(c,ax,ay,cax,cay,half,false);'''
new = '''            // Cyclic weave: AB passes over BC at B, BC over CA at C, and CA over AB at A.
            // Clear a short underpass first, then redraw the overpassing beam with its bevel and end cap.
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            paint.setStrokeWidth(half*2f+dp(3));paint.setXfermode(new android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.CLEAR));
            c.drawLine(bx,by,bx+bcx*dp(24),by+bcy*dp(24),paint);
            c.drawLine(cx,cy,cx+cax*dp(24),cy+cay*dp(24),paint);
            c.drawLine(ax,ay,ax+abx*dp(24),ay+aby*dp(24),paint);
            paint.setXfermode(null);paint.setStyle(android.graphics.Paint.Style.FILL);
            face(c,bx-abx*dp(24),by-aby*dp(24),bx,by,half,false);cap(c,bx,by,abx,aby,half,false);
            face(c,cx-bcx*dp(24),cy-bcy*dp(24),cx,cy,half,false);cap(c,cx,cy,bcx,bcy,half,false);
            face(c,ax-cax*dp(24),ay-cay*dp(24),ax,ay,half,false);cap(c,ax,ay,cax,cay,half,false);'''
if old not in s:
    raise SystemExit("Penrose junction block missing")
s = s.replace(old, new, 1)

needle = '''            paint.setStyle(android.graphics.Paint.Style.FILL);
        }
    }

    private void progressPageHeader'''
replace = '''            paint.setStyle(android.graphics.Paint.Style.FILL);
            // A narrow silver-white specular streak runs continuously around the loop.
            android.graphics.Path perimeter=new android.graphics.Path();
            perimeter.moveTo(ax,ay);perimeter.lineTo(bx,by);perimeter.lineTo(cx,cy);perimeter.close();
            android.graphics.PathMeasure measure=new android.graphics.PathMeasure(perimeter,true);
            float length=measure.getLength(),head=lightPhase*length,span=length*.105f;
            android.graphics.Path streak=new android.graphics.Path();
            float end=Math.min(length,head+span);
            if(head+span<=length)measure.getSegment(head,end,streak,true);
            else {measure.getSegment(head,length,streak,true);measure.getSegment(0,(head+span)-length,streak,true);}
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            paint.setStrokeJoin(android.graphics.Paint.Join.ROUND);paint.setStrokeWidth(dp(4.2f));
            paint.setColor(0xfff7f3ff);paint.setShadowLayer(dp(13),0,0,0xffd9c5ff);c.drawPath(streak,paint);
            paint.clearShadowLayer();paint.setStrokeWidth(dp(1.35f));paint.setColor(0xffffffff);c.drawPath(streak,paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);c.restore();
        }
    }

    private void progressPageHeader'''
if needle not in s:
    raise SystemExit("Penrose onDraw end anchor missing")
s = s.replace(needle, replace, 1)

activity.write_text(s)

# Generate two original, short UI cues: a restrained launch chime and a distinct focus-start chord.
raw = Path("app/src/main/res/raw")
raw.mkdir(parents=True,exist_ok=True)
def synth(path, notes, duration=1.15, volume=0.19):
    rate=44100
    frames=int(rate*duration)
    with wave.open(str(path),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(rate)
        data=bytearray()
        for i in range(frames):
            t=i/rate
            env=min(1.0,t/0.035)*max(0.0,1.0-t/duration)**2.2
            value=0.0
            for freq,amp in notes:
                value += amp*(math.sin(2*math.pi*freq*t)+0.22*math.sin(2*math.pi*freq*2.01*t))
            sample=max(-1.0,min(1.0,value*volume*env))
            data += struct.pack("<h",int(sample*32767))
        out.writeframes(data)
synth(raw/"cadence_ui_launch.wav",[(523.25,.42),(659.25,.32),(783.99,.24)],1.25,.17)
synth(raw/"cadence_ui_start.wav",[(392.00,.32),(493.88,.28),(587.33,.30),(783.99,.18)],1.05,.17)

sounds = Path("app/src/main/java/com/jeedaily/v3/CadenceUiSounds.java")
q = sounds.read_text()
q = q.replace('private static int tapId,pageId,backId,saveId,selectId,startId,completeId;',
              'private static int tapId,pageId,backId,saveId,selectId,startId,completeId,launchId;')
q = q.replace('completeId=pool.load(app,R.raw.cadence_ui_complete,1);',
              'completeId=pool.load(app,R.raw.cadence_ui_complete,1);\n        launchId=pool.load(app,R.raw.cadence_ui_launch,1);')
q = q.replace('int id="page".equals(event)?pageId:',
              'int id="launch".equals(event)?launchId:"page".equals(event)?pageId:')
sounds.write_text(q)
print("Cadence animated Penrose, splash sequence and original UI chimes applied.")
