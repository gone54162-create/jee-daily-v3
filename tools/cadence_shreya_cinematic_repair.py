from pathlib import Path
import re

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# The cinematic onboarding patch replaces the premium screen after the premium redesign.
old='''CadenceUiSounds.play(this,step==16?"complete":"select");if(step==16){p.edit().putBoolean("completed",true).putInt("step",17).apply();stopCinematicScore();show("focus");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}'''
new='''CadenceUiSounds.play(this,step==16?"complete":"select");if(step==16){p.edit().putInt("step",17).putInt("story_step",0).apply();show("shreya_story");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}'''
if old not in s: raise SystemExit("Cinematic onboarding completion route anchor missing")
s=s.replace(old,new,1)

# Restore five visible chapter labels in the 17-question journey.
old='''words.addView(txt(step==0?"CHAPTER 01  ·  THE BEGINNING":step<9?"CHAPTER 02  ·  YOUR RHYTHM":step<15?"CHAPTER 03  ·  YOUR DIRECTION":"CHAPTER 04  ·  THE FIRST STEP",9,0xffd4bce9,true),m(-1,-2,0,0,0,9));'''
new='''words.addView(txt(step<=3?"CHAPTER 01  ·  THE BEGINNING":step<=7?"CHAPTER 02  ·  YOUR RHYTHM":step<=10?"CHAPTER 03  ·  THE PATTERN":step<=13?"CHAPTER 04  ·  THE PLAN":"CHAPTER 05  ·  THE FIRST STEP",9,0xffd4bce9,true),m(-1,-2,0,0,0,9));'''
if old not in s: raise SystemExit("Four-chapter label anchor missing")
s=s.replace(old,new,1)
old='''Button next=button(step==0?"Enter the story":step==16?"Begin with Cadence":"Continue");'''
new='''Button next=button(step==0?"Enter the story":step==16?"Begin your story":"Continue");'''
if old not in s: raise SystemExit("Final onboarding CTA anchor missing")
s=s.replace(old,new,1)

# Make the final action accurately describe the cinematic chapter sequence.
old='''Button next=button(step==0?"Begin":step==16?"Start Cadence":"Continue");'''
new='''Button next=button(step==0?"Begin":step==16?"Begin your story":"Continue");'''
if old not in s: raise SystemExit("Final onboarding CTA anchor missing")
s=s.replace(old,new,1)

# Restore a visible five-chapter structure across all 17 onboarding questions.
old='''android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);bar.setMax(total);bar.setProgress(step+1);bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffb69acb));box.addView(bar,m(-1,dp(3),0,0,0,14));'''
new='''android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);bar.setMax(total);bar.setProgress(step+1);bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffb69acb));box.addView(bar,m(-1,dp(3),0,0,0,9));
        String[] chapterNames={"THE BEGINNING","YOUR RHYTHM","THE PATTERN","THE PLAN","THE FIRST STEP"};
        int chapterIndex=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;
        LinearLayout chapterRail=new LinearLayout(this);chapterRail.setOrientation(LinearLayout.VERTICAL);chapterRail.setPadding(dp(12),dp(9),dp(12),dp(9));chapterRail.setBackground(bg(0xff17141e,13));
        LinearLayout chapterBars=new LinearLayout(this);chapterBars.setGravity(Gravity.CENTER_VERTICAL);
        for(int i=0;i<5;i++){View segment=new View(this);segment.setBackground(bg(i<=chapterIndex?0xffb58cdb:0xff393340,8));LinearLayout.LayoutParams sp=new LinearLayout.LayoutParams(0,dp(3),1f);sp.setMargins(dp(2),0,dp(2),0);chapterBars.addView(segment,sp);}
        chapterRail.addView(chapterBars,m(-1,dp(4),0,0,0,6));
        chapterRail.addView(txt("CHAPTER 0"+(chapterIndex+1)+"  /  "+chapterNames[chapterIndex],9,0xffd4c0eb,true));
        box.addView(chapterRail,m(-1,-2,0,0,0,14));'''
if old not in s: raise SystemExit("Onboarding progress rail anchor missing")
s=s.replace(old,new,1)

# Put a continuously animated, scene-specific foreground layer above the photographic plate.
old='''stage.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));
        View shade=new View(this);'''
new='''stage.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));
        ShreyaCinematicSceneView cinematicScene=new ShreyaCinematicSceneView(this,scene[0]);
        stage.addView(cinematicScene,new FrameLayout.LayoutParams(-1,-1));
        View shade=new View(this);'''
if old not in s: raise SystemExit("Story cinematic scene insertion anchor missing")
s=s.replace(old,new,1)

# Give each chapter its own environment rather than recycling the same night-city plates.
old='''final int[] backgrounds={0,1,3,4,5};'''
new='''final String[] backgrounds={"desk","night","forest","mountain","aurora"};'''
if old not in s: raise SystemExit("Five-scene environment array anchor missing")
s=s.replace(old,new,1)
old='''int rid=getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());'''
new='''int rid=getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());'''
if old not in s: raise SystemExit("Five-scene environment lookup anchor missing")
s=s.replace(old,new,1)

# Add a lightweight native animation renderer: separate choreography for each chapter,
# with moving particles, layered parallax, light paths, and distinct scene motifs.
marker='''    private final class ShreyaMascotView extends View{'''
renderer=r'''    private final class ShreyaCinematicSceneView extends View{
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.Path path=new android.graphics.Path();
        private final android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper());
        private final int scene;
        private float phase=0f;
        private android.animation.ValueAnimator motion;
        ShreyaCinematicSceneView(Context c,int scene){super(c);this.scene=scene;setLayerType(View.LAYER_TYPE_HARDWARE,null);setContentDescription("Animated cinematic chapter scene");}
        @Override protected void onAttachedToWindow(){super.onAttachedToWindow();if(motion==null){motion=android.animation.ValueAnimator.ofFloat(0f,1f);motion.setDuration(9200L);motion.setRepeatCount(android.animation.ValueAnimator.INFINITE);motion.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidate();});}motion.start();}
        @Override protected void onDetachedFromWindow(){if(motion!=null)motion.cancel();super.onDetachedFromWindow();}
        private void color(int c){paint.setShader(null);paint.clearShadowLayer();paint.setStyle(android.graphics.Paint.Style.FILL);paint.setColor(c);}
        private void glow(int c,float radius){paint.setShadowLayer(radius,0,0,c);}
        private void line(android.graphics.Canvas c,float x1,float y1,float x2,float y2,int color,float width){color(color);paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(width);paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);c.drawLine(x1,y1,x2,y2,paint);paint.setStyle(android.graphics.Paint.Style.FILL);}
        @Override protected void onDraw(android.graphics.Canvas canvas){
            super.onDraw(canvas);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
            canvas.save();canvas.clipRect(0,0,w,h);
            float drift=(float)Math.sin(phase*Math.PI*2),pulse=.5f+.5f*(float)Math.sin(phase*Math.PI*2);
            // Fine atmospheric particles drift at three different apparent depths.
            for(int i=0;i<42;i++){
                float depth=0.35f+(i%5)*.19f;
                float x=(i*73.17f+phase*w*depth*0.19f)%w;
                float y=(i*47.31f+phase*h*(.025f+(i%4)*.009f))%h;
                int alpha=24+(int)(42*(.5f+.5f*(float)Math.sin(phase*6+i)));
                color((alpha<<24)|0x00d9b5ff);glow(0x667d45ad,dp(5));canvas.drawCircle(x,y,dp(1+(i%3)*.35f),paint);paint.clearShadowLayer();
            }
            if(scene==0){
                // Quiet night: distant stars, window-light drift, and a rising trail from the desk.
                for(int i=0;i<18;i++){float x=(i*97f+drift*dp(14)+w*.04f)%w,y=h*.12f+(i*53f%(int)Math.max(1,h*.42f));color(0x997bd4ff);canvas.drawCircle(x,y,dp(1+(i%3)),paint);}
                path.reset();path.moveTo(w*.08f,h*.79f);path.cubicTo(w*.28f,h*(.75f-drift*.025f),w*.42f,h*.62f,w*.62f,h*.56f);path.cubicTo(w*.78f,h*.50f,w*.82f,h*.40f,w*.96f,h*.34f);
                color(0x775f9ee8);paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(2));canvas.drawPath(path,paint);paint.setStyle(android.graphics.Paint.Style.FILL);
                color(0x88c7a6ff);canvas.drawCircle(w*(.18f+.62f*phase),h*(.76f-.28f*phase),dp(3+4*pulse),paint);
            }else if(scene==1){
                // Friction: notification fragments orbit, then disperse away from the centre.
                for(int i=0;i<7;i++){float a=(float)(i*Math.PI*2/7+phase*2.5),r=dp(32+54*phase);float x=w*.5f+(float)Math.cos(a)*r,y=h*.46f+(float)Math.sin(a)*r;
                    color(0x664b315e);android.graphics.RectF tile=new android.graphics.RectF(x-dp(12),y-dp(17),x+dp(12),y+dp(17));canvas.save();canvas.rotate((float)Math.sin(phase*5+i)*8,x,y);canvas.drawRoundRect(tile,dp(5),dp(5),paint);color(0x99d9b5ff);canvas.drawCircle(x,y-dp(6),dp(3),paint);line(canvas,x-dp(6),y+dp(3),x+dp(6),y+dp(3),0x88d9b5ff,dp(1));canvas.restore();}
                for(int i=0;i<12;i++){float a=i*6.283f/12+phase*2;float r=dp(24+phase*75);color(0x99c99aff);canvas.drawCircle(w*.5f+(float)Math.cos(a)*r,h*.46f+(float)Math.sin(a)*r,dp(1.4f),paint);}
            }else if(scene==2){
                // Interpretation: five constellation nodes connect into one readable pattern.
                float[] xs={.16f,.34f,.51f,.69f,.86f};float[] ys={.50f,.34f,.47f,.29f,.42f};
                for(int i=0;i<4;i++)line(canvas,w*xs[i],h*ys[i],w*xs[i+1],h*ys[i+1],0x668f6cc2,dp(1.4f));
                for(int i=0;i<5;i++){float r=dp(3+4*pulse);color(0xffd9baff);glow(0x887b45bd,dp(9));canvas.drawCircle(w*xs[i],h*ys[i]+drift*dp(5),r,paint);paint.clearShadowLayer();}
                color(0x22d7b4ff);paint.setShader(new android.graphics.RadialGradient(w*.5f,h*.4f,Math.min(w,h)*.38f,new int[]{0x447f50ad,0x007f50ad},null,android.graphics.Shader.TileMode.CLAMP));canvas.drawRect(0,0,w,h,paint);paint.setShader(null);
            }else if(scene==3){
                // Intervention: a light path draws forward through layered terrain.
                float reveal=Math.min(1f,phase*1.55f);path.reset();path.moveTo(w*.04f,h*.79f);path.cubicTo(w*.22f,h*.72f,w*.24f,h*.58f,w*.43f,h*.61f);path.cubicTo(w*.61f,h*.65f,w*.65f,h*.43f,w*.96f,h*.32f);
                android.graphics.PathMeasure measure=new android.graphics.PathMeasure(path,false);android.graphics.Path partial=new android.graphics.Path();measure.getSegment(0,measure.getLength()*reveal,partial,true);
                color(0xffb98be8);glow(0x997f49bd,dp(13));paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(3));paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);canvas.drawPath(partial,paint);paint.setStyle(android.graphics.Paint.Style.FILL);paint.clearShadowLayer();
                for(int i=0;i<9;i++){float x=(i*113f+phase*w*.24f)%w;float y=h*.74f+(float)Math.sin(phase*6+i)*dp(8);color(0x669f80ca);canvas.drawCircle(x,y,dp(2),paint);}
            }else{
                // Beginning: dawn rays expand from the horizon as a soft particle bloom.
                float cx=w*.5f,cy=h*.48f;
                for(int i=0;i<18;i++){float a=(float)(i*Math.PI/9+phase*.22f);float inner=dp(25),outer=dp(100+70*pulse);line(canvas,cx+(float)Math.cos(a)*inner,cy+(float)Math.sin(a)*inner,cx+(float)Math.cos(a)*outer,cy+(float)Math.sin(a)*outer,0x338f72c8,dp(1.5f));}
                color(0x227e4eaa);paint.setShader(new android.graphics.RadialGradient(cx,cy,Math.min(w,h)*.48f,new int[]{0x557e4eaa,0x007e4eaa},null,android.graphics.Shader.TileMode.CLAMP));canvas.drawRect(0,0,w,h,paint);paint.setShader(null);
                for(int i=0;i<24;i++){float a=i*6.283f/24+phase*1.8f;float r=dp(28+phase*86);color(0x99e1c4ff);canvas.drawCircle(cx+(float)Math.cos(a)*r,cy+(float)Math.sin(a)*r,dp(1.2f+(i%3)),paint);}
            }
            // A restrained moving foreground haze gives the background a second parallax plane.
            color(0x14c8a6ef);paint.setShader(new android.graphics.LinearGradient(0,h*.58f,w,h,0x00c8a6ef,0x44c8a6ef,android.graphics.Shader.TileMode.CLAMP));canvas.drawRect(0,h*.55f,w,h,paint);paint.setShader(null);
            canvas.restore();
        }
    }

'''
if marker not in s: raise SystemExit("Mascot class insertion point missing")
s=s.replace(marker,renderer+marker,1)

# Version bump for a traceable test build.
g=Path("app/build.gradle");v=g.read_text()
v,n1=re.subn(r"versionCode\s+\d+","versionCode 42",v,count=1)
v,n2=re.subn(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.41'",v,count=1)
if n1!=1 or n2!=1: raise SystemExit("Version bump failed")
p.write_text(s);g.write_text(v)
print("Five-chapter routing, chapter progress rail, animated five-scene renderer, and test version 1.41 applied.")
