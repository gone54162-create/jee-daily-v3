from pathlib import Path
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
activity = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
s = activity.read_text()

marker = "    private void renderShreyaStory(){"
if marker not in s:
    raise SystemExit("renderShreyaStory method not found")

actor_method = r'''    private android.widget.FrameLayout shreyaChapterOneActorFrame(int widthDp,int heightDp){
        final android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        final int[] poses={R.drawable.shreya_pose_1,R.drawable.shreya_pose_0,R.drawable.shreya_pose_7,
            R.drawable.shreya_pose_2,R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,
            R.drawable.shreya_pose_5,R.drawable.shreya_pose_6,R.drawable.shreya_pose_8};
        final int[] holds={650,1050,720,850,900,820,1000,900,1250};

        final View aura=new View(this);
        android.graphics.drawable.GradientDrawable auraShape=new android.graphics.drawable.GradientDrawable();
        auraShape.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        auraShape.setGradientType(android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT);
        auraShape.setGradientRadius(dp(Math.max(widthDp,heightDp))*.54f);
        auraShape.setColors(new int[]{0x775e318c,0x335e318c,0x005e318c});
        aura.setBackground(auraShape);aura.setAlpha(.32f);
        frame.addView(aura,new android.widget.FrameLayout.LayoutParams(dp(Math.round(widthDp*1.02f)),dp(Math.round(heightDp*.92f)),Gravity.CENTER));

        final ImageView actor=new ImageView(this);
        actor.setScaleType(ImageView.ScaleType.FIT_CENTER);actor.setAdjustViewBounds(true);
        actor.setContentDescription("Shreya performing the Chapter One cinematic sequence");
        final android.graphics.drawable.AnimationDrawable acting=new android.graphics.drawable.AnimationDrawable();
        acting.setOneShot(false);acting.setEnterFadeDuration(160);acting.setExitFadeDuration(160);
        for(int i=0;i<poses.length;i++)acting.addFrame(getResources().getDrawable(poses[i],getTheme()),holds[i]);
        actor.setImageDrawable(acting);
        android.widget.FrameLayout.LayoutParams actorLp=new android.widget.FrameLayout.LayoutParams(-1,-1,Gravity.CENTER);
        actorLp.setMargins(dp(2),dp(1),dp(2),dp(1));frame.addView(actor,actorLp);

        final View motes=new View(this){
            private final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            private float phase;
            private android.animation.ValueAnimator animator;
            @Override protected void onAttachedToWindow(){super.onAttachedToWindow();if(animator==null){animator=android.animation.ValueAnimator.ofFloat(0f,1f);animator.setDuration(6200);animator.setRepeatCount(android.animation.ValueAnimator.INFINITE);animator.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidate();});}animator.start();}
            @Override protected void onDetachedFromWindow(){if(animator!=null)animator.cancel();super.onDetachedFromWindow();}
            @Override protected void onDraw(android.graphics.Canvas c){
                super.onDraw(c);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
                for(int i=0;i<7;i++){
                    float t=(phase+i/7f)%1f;float x=w*(.12f+.76f*t);
                    float y=h*(.74f-.48f*t)+(float)Math.sin((t*2.2f+i)*Math.PI)*dp(5);
                    int alpha=(int)(70+95*(.5f+.5f*(float)Math.sin((phase*6+i)*Math.PI)));
                    p.setColor((alpha<<24)|0x00e2c4ff);p.setStyle(android.graphics.Paint.Style.FILL);
                    p.setShadowLayer(dp(8),0,0,0x887c43c1);c.drawCircle(x,y,dp(1.5f+(i%3)*.65f),p);p.clearShadowLayer();
                }
            }
        };
        frame.addView(motes,new android.widget.FrameLayout.LayoutParams(-1,-1));

        final android.animation.ObjectAnimator travel=android.animation.ObjectAnimator.ofFloat(frame,"translationX",-dp(44),-dp(18),dp(28),dp(4),-dp(12),0f);
        final android.animation.ObjectAnimator lean=android.animation.ObjectAnimator.ofFloat(frame,"translationY",dp(30),dp(-7),dp(12),dp(-13),dp(4),0f);
        final android.animation.ObjectAnimator turn=android.animation.ObjectAnimator.ofFloat(actor,"rotation",-5.5f,2.5f,-3.5f,4.2f,-1f,0f);
        final android.animation.ObjectAnimator squash=android.animation.ObjectAnimator.ofFloat(actor,"scaleX",.88f,1.025f,.965f,1.035f,.98f,1f);
        final android.animation.ObjectAnimator stretch=android.animation.ObjectAnimator.ofFloat(actor,"scaleY",.88f,.97f,1.045f,.96f,1.02f,1f);
        android.animation.AnimatorSet choreography=new android.animation.AnimatorSet();
        choreography.playTogether(travel,lean,turn,squash,stretch);
        choreography.setDuration(9200L);choreography.setStartDelay(950L);
        choreography.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());

        final boolean[] started={false};
        frame.addOnAttachStateChangeListener(new android.view.View.OnAttachStateChangeListener(){
            @Override public void onViewAttachedToWindow(View v){
                if(started[0])return;started[0]=true;acting.start();choreography.start();
                aura.animate().alpha(.58f).setDuration(1500).start();
            }
            @Override public void onViewDetachedFromWindow(View v){
                acting.stop();choreography.cancel();frame.animate().cancel();aura.animate().cancel();started[0]=false;
            }
        });
        return frame;
    }

'''

if "private android.widget.FrameLayout shreyaChapterOneActorFrame(" not in s:
    s = s.replace(marker, actor_method + marker, 1)

old = "        FrameLayout actor=shreyaAvatarFrame(moods[scene[0]],196,218);"
new = "        FrameLayout actor=scene[0]==0?shreyaChapterOneActorFrame(196,218):shreyaAvatarFrame(moods[scene[0]],196,218);"
if old not in s:
    raise SystemExit("cinematic actor creation line not found")
s = s.replace(old,new,1)

old_motion = """        float[] actorX={-dp(36),dp(38),-dp(12),dp(34),0};
        float[] actorTilt={-2.5f,2.2f,-1.4f,2.8f,0f};
        ObjectAnimator actorDrift=ObjectAnimator.ofFloat(actor,"translationX",actorX[scene[0]],-actorX[scene[0]]*.42f,actorX[scene[0]]*.18f);
        actorDrift.setDuration(7600);actorDrift.setRepeatCount(-1);actorDrift.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorDrift.setInterpolator(new AccelerateDecelerateInterpolator());actorDrift.start();
        ObjectAnimator actorTurn=ObjectAnimator.ofFloat(actor,"rotation",actorTilt[scene[0]],-actorTilt[scene[0]],actorTilt[scene[0]]*.35f);
        actorTurn.setDuration(5400);actorTurn.setRepeatCount(-1);actorTurn.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorTurn.setInterpolator(new AccelerateDecelerateInterpolator());actorTurn.start();"""
new_motion = """        if(scene[0]!=0){
            float[] actorX={-dp(36),dp(38),-dp(12),dp(34),0};
            float[] actorTilt={-2.5f,2.2f,-1.4f,2.8f,0f};
            ObjectAnimator actorDrift=ObjectAnimator.ofFloat(actor,"translationX",actorX[scene[0]],-actorX[scene[0]]*.42f,actorX[scene[0]]*.18f);
            actorDrift.setDuration(7600);actorDrift.setRepeatCount(-1);actorDrift.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorDrift.setInterpolator(new AccelerateDecelerateInterpolator());actorDrift.start();
            ObjectAnimator actorTurn=ObjectAnimator.ofFloat(actor,"rotation",actorTilt[scene[0]],-actorTilt[scene[0]],actorTilt[scene[0]]*.35f);
            actorTurn.setDuration(5400);actorTurn.setRepeatCount(-1);actorTurn.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorTurn.setInterpolator(new AccelerateDecelerateInterpolator());actorTurn.start();
        }"""
if old_motion not in s:
    raise SystemExit("existing cinematic actor drift block not found")
s = s.replace(old_motion,new_motion,1)

old_path = """                path.reset();path.moveTo(w*.08f,h*.79f);path.cubicTo(w*.28f,h*(.75f-drift*.025f),w*.42f,h*.62f,w*.62f,h*.56f);path.cubicTo(w*.78f,h*.50f,w*.82f,h*.40f,w*.96f,h*.34f);
                color(0x775f9ee8);paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(2));canvas.drawPath(path,paint);paint.setStyle(android.graphics.Paint.Style.FILL);
                color(0x88c7a6ff);canvas.drawCircle(w*(.18f+.62f*phase),h*(.76f-.28f*phase),dp(3+4*pulse),paint);"""
new_path = """                path.reset();path.moveTo(w*.08f,h*.79f);path.cubicTo(w*.28f,h*(.75f-drift*.025f),w*.42f,h*.62f,w*.62f,h*.56f);path.cubicTo(w*.78f,h*.50f,w*.82f,h*.40f,w*.96f,h*.34f);
                android.graphics.PathMeasure measure=new android.graphics.PathMeasure(path,false);android.graphics.Path revealed=new android.graphics.Path();
                measure.getSegment(0,measure.getLength()*(.32f+.68f*phase),revealed,true);
                color(0x775f9ee8);glow(0x557f54c5,dp(8));paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(2));paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);canvas.drawPath(revealed,paint);paint.setStyle(android.graphics.Paint.Style.FILL);paint.clearShadowLayer();
                color(0x88c7a6ff);canvas.drawCircle(w*(.18f+.62f*phase),h*(.76f-.28f*phase),dp(3+4*pulse),paint);
                for(int i=0;i<4;i++){float t=Math.min(1f,phase+i*.18f);float x=w*(.12f+.78f*t);float y=h*(.78f-.43f*t);color(0x99d9c1ff);glow(0x887f54c5,dp(5));canvas.drawCircle(x,y,dp(1.5f+(i%2)),paint);paint.clearShadowLayer();}"""
if old_path not in s:
    raise SystemExit("Chapter One star-trail block not found")
s = s.replace(old_path,new_path,1)

activity.write_text(s)
print("Phase 3 Chapter One cinematic actor and progressive star-trail choreography applied.")
