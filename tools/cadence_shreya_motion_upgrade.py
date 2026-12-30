from pathlib import Path

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# Replace the subtle, scratch-like eyebrow strokes with clear expression states.
start=s.index("    private View shreyaExpressionOverlay(String mood){")
# The expression/voice patch appends this method near the end of CadenceActivity.
# Find the matching method brace instead of assuming another method follows it.
brace=s.index("{", start)
depth=0
end=None
for i in range(brace, len(s)):
    if s[i]=="{":
        depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0:
            end=i+1
            break
if end is None: raise SystemExit("expression overlay method closing brace missing")
method=r'''
    private View shreyaExpressionOverlay(String mood){
        return new View(this){
            final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            final android.graphics.Path path=new android.graphics.Path();
            final android.graphics.RectF oval=new android.graphics.RectF();
            @Override protected void onDraw(android.graphics.Canvas c){
                super.onDraw(c);
                float sc=Math.min(getWidth()/185f,getHeight()/192f);
                c.save();c.translate((getWidth()-185f*sc)/2f,(getHeight()-192f*sc)/2f);c.scale(sc,sc);
                p.setStyle(android.graphics.Paint.Style.STROKE);
                p.setStrokeCap(android.graphics.Paint.Cap.ROUND);p.setStrokeJoin(android.graphics.Paint.Join.ROUND);
                p.setColor(0xff54236f);p.setStrokeWidth(2.8f);
                if("celebrate".equals(mood)||"welcome".equals(mood)){
                    // Closed, smiling eyes.
                    path.reset();path.moveTo(66,66);path.cubicTo(73,55,83,55,90,65);c.drawPath(path,p);
                    path.reset();path.moveTo(101,58);path.cubicTo(108,48,119,49,126,58);c.drawPath(path,p);
                    p.setStrokeWidth(2.2f);p.setColor(0xffa84dbd);
                    path.reset();path.moveTo(77,84);path.quadTo(94,97,111,82);c.drawPath(path,p);
                }else if("thinking".equals(mood)){
                    // Asymmetric brows and a small curious mouth.
                    path.reset();path.moveTo(65,52);path.quadTo(77,43,89,52);c.drawPath(path,p);
                    path.reset();path.moveTo(103,49);path.quadTo(115,54,126,48);c.drawPath(path,p);
                    p.setStyle(android.graphics.Paint.Style.FILL);p.setColor(0xff6b2d86);
                    c.drawCircle(94,83,3.2f,p);
                }else if("listen".equals(mood)){
                    // Alert, attentive brows; small listening glint.
                    path.reset();path.moveTo(66,53);path.quadTo(78,46,90,53);c.drawPath(path,p);
                    path.reset();path.moveTo(101,47);path.quadTo(114,42,126,49);c.drawPath(path,p);
                    p.setStyle(android.graphics.Paint.Style.FILL);p.setColor(0xffffe7ff);
                    c.drawCircle(86,64,1.8f,p);c.drawCircle(120,57,1.8f,p);
                }else if("guide".equals(mood)){
                    path.reset();path.moveTo(66,54);path.quadTo(78,49,90,54);c.drawPath(path,p);
                    path.reset();path.moveTo(102,50);path.quadTo(114,44,126,51);c.drawPath(path,p);
                    p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeWidth(2.1f);p.setColor(0xffa84dbd);
                    path.reset();path.moveTo(80,85);path.quadTo(94,94,108,84);c.drawPath(path,p);
                }else{
                    path.reset();path.moveTo(66,53);path.quadTo(78,46,90,53);c.drawPath(path,p);
                    path.reset();path.moveTo(101,49);path.quadTo(114,43,126,50);c.drawPath(path,p);
                }
                c.restore();
            }
        };
    }

'''
s=s[:start]+method+s[end:]

# Replace the one-loop bob with distinct full-body motion choreography per mood.
old='''        float tilt="thinking".equals(mood)?-3.2f:"listen".equals(mood)?2.0f:1.6f;
        float lift="celebrate".equals(mood)?-dp(8):"thinking".equals(mood)?-dp(3):-dp(5);
        long duration="celebrate".equals(mood)?760L:"listen".equals(mood)?2100L:1650L;
        android.animation.ObjectAnimator bob=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,lift,0f);
        bob.setDuration(duration);bob.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.ObjectAnimator sway=android.animation.ObjectAnimator.ofFloat(character,"rotation",-tilt,tilt,-tilt);
        sway.setDuration(duration*2);sway.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.ObjectAnimator pulse=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.025f,1f);
        pulse.setDuration(duration*2);pulse.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.ObjectAnimator pulseY=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.025f,1f);
        pulseY.setDuration(duration*2);pulseY.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        android.animation.AnimatorSet motion=new android.animation.AnimatorSet();
        motion.playTogether(bob,sway,pulse,pulseY);motion.start();
'''
new='''        android.animation.AnimatorSet motion=new android.animation.AnimatorSet();
        android.animation.ObjectAnimator bodyY,bodyTilt,squash,stretch;
        if("celebrate".equals(mood)){
            bodyY=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(13),0f,-dp(8),0f);
            bodyTilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",0f,-5f,0f,5f,0f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.05f,.98f,1.035f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.94f,1.04f,.96f,1f);
        }else if("thinking".equals(mood)){
            bodyY=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(3),-dp(1),0f);
            bodyTilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-4f,-1f,-4f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,.99f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.015f,1f);
        }else if("listen".equals(mood)){
            bodyY=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(2),0f);
            bodyTilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-2.5f,2.5f,-2.5f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.012f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.018f,1f);
        }else{
            bodyY=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(6),0f,-dp(2),0f);
            bodyTilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-2.8f,2.8f,-2.8f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.025f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.985f,1f);
        }
        long duration="celebrate".equals(mood)?1050L:"thinking".equals(mood)?2800L:"listen".equals(mood)?2400L:1900L;
        for(android.animation.Animator a:new android.animation.Animator[]{bodyY,bodyTilt,squash,stretch}){
            ((android.animation.ValueAnimator)a).setDuration(duration);
            ((android.animation.ValueAnimator)a).setRepeatCount(android.animation.ValueAnimator.INFINITE);
            ((android.animation.ValueAnimator)a).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        }
        motion.playTogether(bodyY,bodyTilt,squash,stretch);motion.start();
'''
if old not in s: raise SystemExit("motion block anchor missing")
s=s.replace(old,new,1)

# Make the Cadence splash feel like a deliberate reveal, not a static logo fade.
splash_anchor='''        logoFrame.setClipChildren(false); logoFrame.setClipToPadding(false);
        logoFrame.addView(new PenroseProgressView(this,1f),'''
splash_repl='''        logoFrame.setClipChildren(false); logoFrame.setClipToPadding(false);
        View halo=new View(this);
        android.graphics.drawable.GradientDrawable haloBg=new android.graphics.drawable.GradientDrawable();
        haloBg.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        haloBg.setColor(0x263d1c59);haloBg.setStroke(dp(1),0x665f3290);halo.setBackground(haloBg);
        android.widget.FrameLayout.LayoutParams haloLp=new android.widget.FrameLayout.LayoutParams(dp(222),dp(222),Gravity.CENTER);
        logoFrame.addView(halo,haloLp);
        android.animation.ObjectAnimator haloScale=android.animation.ObjectAnimator.ofPropertyValuesHolder(halo,
            android.animation.PropertyValuesHolder.ofFloat("scaleX",.72f,1.12f),
            android.animation.PropertyValuesHolder.ofFloat("scaleY",.72f,1.12f),
            android.animation.PropertyValuesHolder.ofFloat("alpha",.52f,.08f));
        haloScale.setDuration(1700);haloScale.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        haloScale.setRepeatMode(android.animation.ValueAnimator.REVERSE);haloScale.start();
        logoFrame.addView(new PenroseProgressView(this,1f),'''
if splash_anchor not in s: raise SystemExit("splash halo insertion anchor missing")
s=s.replace(splash_anchor,splash_repl,1)
s=s.replace('center.setScaleX(.92f); center.setScaleY(.92f);','center.setScaleX(.88f); center.setScaleY(.88f); center.setTranslationY(dp(15));',1)
s=s.replace('reveal.setDuration(900L);','reveal.setDuration(1350L);',1)
s=s.replace('center.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(360L)','center.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setDuration(520L)',1)
s=s.replace('},850L);','},1180L);',1)
s=s.replace('},1800L);','},2450L);',1)

# Give the first-run mascot a staged entrance rather than a plain fade/scale.
old='''        mascot.setScaleX(.88f);mascot.setScaleY(.88f);mascot.setAlpha(0f);mascot.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(550).start();'''
new='''        mascot.setScaleX(.72f);mascot.setScaleY(.72f);mascot.setAlpha(0f);mascot.setTranslationY(dp(34));mascot.setRotation(-7f);
        mascot.animate().alpha(1f).translationY(-dp(5)).rotation(3f).scaleX(1.06f).scaleY(.94f).setDuration(430).setInterpolator(new android.view.animation.OvershootInterpolator(1.25f)).withEndAction(()->mascot.animate().translationY(0f).rotation(0f).scaleX(1f).scaleY(1f).setDuration(260).setInterpolator(new android.view.animation.DecelerateInterpolator()).start()).start();'''
if old not in s: raise SystemExit("onboarding entrance anchor missing")
s=s.replace(old,new,1)

# Animate the onboarding copy in a staggered, readable sequence.
old='''        TextView speech=txt(lines[step],14,0xffe1d9e9,false);speech.setGravity(Gravity.CENTER);speech.setLineSpacing(dp(3),1f);box.addView(speech,m(-1,-2,0,0,0,13));'''
new='''        TextView speech=txt(lines[step],14,0xffe1d9e9,false);speech.setGravity(Gravity.CENTER);speech.setLineSpacing(dp(3),1f);speech.setAlpha(0f);speech.setTranslationY(dp(12));box.addView(speech,m(-1,-2,0,0,0,13));speech.animate().alpha(1f).translationY(0f).setStartDelay(260).setDuration(420).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();'''
if old not in s: raise SystemExit("onboarding copy anchor missing")
s=s.replace(old,new,1)

# The assistant already calls speakShreya; keep the voice state explicit and avoid claiming it is installed.
# Do not add a fake local voice fallback. The secure neural service remains an external deployment dependency.
p.write_text(s)
print("Shreya expression states, varied motion choreography and staged onboarding entrance applied.")
