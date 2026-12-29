from pathlib import Path

p=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

anchor="content.addView(stage,stageLp);"
if s.count(anchor) != 1:
    candidates=[line.strip() for line in s.splitlines() if "addView(stage" in line]
    raise SystemExit("Expected exactly one generated stage attachment; found %d. Candidates: %r" % (s.count(anchor),candidates))

actor="""        android.content.SharedPreferences shreyaPrefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        int shreyaStep=Math.max(0,Math.min(15,shreyaPrefs.getInt("step",0)));
        String[] shreyaMoods={"welcome","wave","curious","thinking","explain","thinking","guide","curious","point","listen","thinking","guide","explain","celebrate","curious","explain"};
        FrameLayout shreyaActor=shreyaAvatarFrame(shreyaMoods[shreyaStep],260,300);
        shreyaActor.setVisibility(View.VISIBLE);
        FrameLayout.LayoutParams shreyaActorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        shreyaActorLp.bottomMargin=dp(8);
        stage.addView(shreyaActor,shreyaActorLp);
        // At the opening of each four-question chapter, Shreya runs into the room.
        // A two-beat horizontal entrance with a small hop gives the sprite a clear arrival.
        boolean chapterEntrance=(shreyaStep%4)==0;
        if(chapterEntrance){
            float runIn=-getResources().getDisplayMetrics().widthPixels-dp(270);
            shreyaActor.setAlpha(0f);shreyaActor.setTranslationX(runIn);
            shreyaActor.setTranslationY(dp(8));shreyaActor.setRotation(-3f);
            android.animation.ObjectAnimator runX=android.animation.ObjectAnimator.ofFloat(
                shreyaActor,"translationX",runIn,runIn*0.72f,runIn*0.34f,0f);
            runX.setDuration(1050);runX.setInterpolator(new android.view.animation.DecelerateInterpolator(1.15f));
            android.animation.ObjectAnimator runY=android.animation.ObjectAnimator.ofFloat(
                shreyaActor,"translationY",dp(8),dp(-17),dp(5),dp(-10),0f);
            runY.setDuration(1050);runY.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
            shreyaActor.animate().alpha(1f).rotation(0f).setDuration(450).start();
            runX.start();runY.start();
        }else{
            shreyaActor.setAlpha(0f);shreyaActor.setTranslationY(dp(8));
            shreyaActor.animate().alpha(1f).translationY(0f).setDuration(420)
                .setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        }
"""
s=s.replace(anchor,actor+"\n        "+anchor,1)
s=s.replace("ImageView.ScaleType.CENTER_CROP","ImageView.ScaleType.FIT_CENTER",1)
if "shreyaAvatarFrame(shreyaMoods[shreyaStep],260,300)" not in s:
    raise SystemExit("Separate Shreya PNG actor layer missing after patch")
if "chapterEntrance=(shreyaStep%4)==0" not in s:
    raise SystemExit("Chapter run-in animation missing")
p.write_text(s)
print("PASS: full-size Shreya actor runs into each chapter scene; separate sprite layer retained.")
