from pathlib import Path

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()
signature = "    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){"
start = s.index(signature)
brace = s.index("{", start)
depth = 0
end = None
for i in range(brace, len(s)):
    if s[i] == "{":
        depth += 1
    elif s[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end is None:
    raise SystemExit("Shreya avatar method boundary not found")

method = r'''    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        final android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        frame.setClipChildren(false);frame.setClipToPadding(false);
        final int[] ids={R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,
            R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,
            R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};
        final int[] sequence;
        final int frameMs;
        final long cycleMs;
        if("welcome".equals(mood)){
            sequence=new int[]{0,3,0,2};frameMs=720;cycleMs=3600;
        }else if("wave".equals(mood)){
            sequence=new int[]{3,0,3,0};frameMs=560;cycleMs=2240;
        }else if("listen".equals(mood)){
            sequence=new int[]{2,1,2,2};frameMs=980;cycleMs=3920;
        }else if("thinking".equals(mood)||"curious".equals(mood)){
            sequence=new int[]{1,7,1,2};frameMs=1050;cycleMs=4200;
        }else if("explain".equals(mood)){
            sequence=new int[]{4,5,4,7};frameMs=820;cycleMs=3280;
        }else if("guide".equals(mood)){
            sequence=new int[]{5,6,5,4};frameMs=900;cycleMs=3600;
        }else if("point".equals(mood)){
            sequence=new int[]{6,7,6,5};frameMs=760;cycleMs=3040;
        }else if("celebrate".equals(mood)){
            sequence=new int[]{8,3,8,0};frameMs=430;cycleMs=1720;
        }else{
            sequence=new int[]{0,2,0,3};frameMs=1100;cycleMs=4400;
        }

        final android.view.View aura=new android.view.View(this);
        android.graphics.drawable.GradientDrawable auraShape=new android.graphics.drawable.GradientDrawable();
        auraShape.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        auraShape.setGradientType(android.graphics.drawable.GradientDrawable.RADIAL_GRADIENT);
        auraShape.setGradientRadius(dp(Math.max(widthDp,heightDp))*.48f);
        auraShape.setColors(new int[]{0x665d2a83,0x225d2a83,0x005d2a83});
        aura.setBackground(auraShape);aura.setAlpha(.48f);
        android.widget.FrameLayout.LayoutParams auraLp=new android.widget.FrameLayout.LayoutParams(
            dp(Math.round(widthDp*.88f)),dp(Math.round(heightDp*.84f)),android.view.Gravity.CENTER);
        frame.addView(aura,auraLp);

        final android.widget.ImageView character=new android.widget.ImageView(this);
        character.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        character.setAdjustViewBounds(true);
        character.setContentDescription("Shreya "+mood);
        final android.graphics.drawable.AnimationDrawable expression=new android.graphics.drawable.AnimationDrawable();
        expression.setOneShot(false);expression.setEnterFadeDuration(150);expression.setExitFadeDuration(150);
        for(int pose:sequence)expression.addFrame(getResources().getDrawable(ids[pose],getTheme()),frameMs);
        character.setImageDrawable(expression);
        android.widget.FrameLayout.LayoutParams characterLp=new android.widget.FrameLayout.LayoutParams(-1,-1,android.view.Gravity.CENTER);
        characterLp.setMargins(dp(3),dp(2),dp(3),dp(2));frame.addView(character,characterLp);

        final android.animation.AnimatorSet motion=new android.animation.AnimatorSet();
        android.animation.ObjectAnimator lift,tilt,squash,stretch,glow;
        if("celebrate".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(11),0f,-dp(6),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",0f,-4.5f,0f,4.5f,0f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.045f,.985f,1.025f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.955f,1.035f,.975f,1f);
        }else if("thinking".equals(mood)||"curious".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(2),dp(1),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-3.4f,-1f,-3.4f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,.992f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.012f,1f);
        }else if("listen".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(2),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-1.4f,1.4f,-1.4f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.008f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,1.014f,1f);
        }else if("wave".equals(mood)||"welcome".equals(mood)){
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(5),0f,-dp(2),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-2f,2.8f,-1f,2f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.018f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.988f,1f);
        }else{
            lift=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp(4),0f);
            tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation",-1.8f,1.8f,-1.8f);
            squash=android.animation.ObjectAnimator.ofFloat(character,"scaleX",1f,1.018f,1f);
            stretch=android.animation.ObjectAnimator.ofFloat(character,"scaleY",1f,.99f,1f);
        }
        glow=android.animation.ObjectAnimator.ofFloat(aura,"alpha",.28f,.58f,.28f);
        for(android.animation.ObjectAnimator a:new android.animation.ObjectAnimator[]{lift,tilt,squash,stretch}){
            a.setDuration(cycleMs);a.setRepeatCount(android.animation.ValueAnimator.INFINITE);
            a.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        }
        glow.setDuration(cycleMs);glow.setRepeatCount(android.animation.ValueAnimator.INFINITE);
        glow.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());
        motion.playTogether(lift,tilt,squash,stretch,glow);

        frame.setAlpha(0f);frame.setScaleX(.94f);frame.setScaleY(.94f);frame.setTranslationY(dp(8));
        final boolean[] started={false};
        frame.addOnAttachStateChangeListener(new android.view.View.OnAttachStateChangeListener(){
            @Override public void onViewAttachedToWindow(android.view.View v){
                if(started[0])return;started[0]=true;
                expression.start();motion.start();
                frame.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f)
                    .setDuration(420).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
            }
            @Override public void onViewDetachedFromWindow(android.view.View v){
                expression.stop();motion.cancel();frame.animate().cancel();
                started[0]=false;
            }
        });
        return frame;
    }'''
s = s[:start] + method + s[end:]
required = ["new int[]{0,3,0,2}", "new int[]{8,3,8,0}", "onViewDetachedFromWindow", "motion.cancel()"]
missing = [x for x in required if x not in s]
if missing:
    raise SystemExit("Phase 2 character implementation incomplete: " + ", ".join(missing))
p.write_text(s)
print("Phase 2 Shreya character choreography applied: eight mood profiles, pose animation, breathing/sway/bounce, ambient aura, attach/detach lifecycle.")
