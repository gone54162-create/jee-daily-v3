from pathlib import Path
p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
old='''FrameLayout actor=shreyaAvatarFrame(moods[scene[0]],196,218);
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(196),dp(218),Gravity.CENTER_HORIZONTAL|Gravity.CENTER_VERTICAL);
        actorLp.topMargin=dp(-28);actorLp.bottomMargin=dp(54);stage.addView(actor,actorLp);
        actor.setAlpha(0f);actor.setScaleX(.72f);actor.setScaleY(.72f);actor.setTranslationY(dp(42));
        actor.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(dp(4)).setStartDelay(180).setDuration(950).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        float[] actorX={-dp(36),dp(38),-dp(12),dp(34),0};
        float[] actorTilt={-2.5f,2.2f,-1.4f,2.8f,0f};
        ObjectAnimator actorDrift=ObjectAnimator.ofFloat(actor,"translationX",actorX[scene[0]],-actorX[scene[0]]*.42f,actorX[scene[0]]*.18f);
        actorDrift.setDuration(7600);actorDrift.setRepeatCount(-1);actorDrift.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorDrift.setInterpolator(new AccelerateDecelerateInterpolator());actorDrift.start();
        ObjectAnimator actorTurn=ObjectAnimator.ofFloat(actor,"rotation",actorTilt[scene[0]],-actorTilt[scene[0]],actorTilt[scene[0]]*.35f);
        actorTurn.setDuration(5400);actorTurn.setRepeatCount(-1);actorTurn.setRepeatMode(android.animation.ValueAnimator.REVERSE);actorTurn.setInterpolator(new AccelerateDecelerateInterpolator());actorTurn.start();'''
new='''FrameLayout actor=shreyaAvatarFrame(moods[scene[0]],300,360);
        FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(300),dp(360),Gravity.CENTER_HORIZONTAL|Gravity.CENTER_VERTICAL);
        actorLp.topMargin=dp(-70);actorLp.bottomMargin=dp(38);stage.addView(actor,actorLp);
        actor.setAlpha(0f);actor.setScaleX(.92f);actor.setScaleY(.92f);
        actor.animate().alpha(1f).scaleX(1f).scaleY(1f).setStartDelay(180).setDuration(700).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();'''
if old not in s: raise SystemExit("Expected undersized/drifting actor block not found; refusing a partial patch")
s=s.replace(old,new,1)
p.write_text(s)
print("Cadenza scene actor enlarged from 196x218dp to 300x360dp; idle drift and rotation removed.")
