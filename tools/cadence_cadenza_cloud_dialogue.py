from pathlib import Path

java = Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = java.read_text()

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected 1 match, found {n}")
    s = s.replace(old, new, 1)

# Turn the question into a small cloud-shaped speech bubble, visually distinct
# from the answer tray. Keep the existing prompt text and speech call unchanged.
once(
'''        dialogueShell.setClipToPadding(false);
        LinearLayout dialogueColumn = new LinearLayout(this);''',
'''        dialogueShell.setClipToPadding(false);
        dialogueShell.setClipChildren(false);
        // Three soft cloud lobes sit behind the dialogue surface.
        int cloudTint = 0xf51b1725;
        for (int i = 0; i < 3; i++) {
            View puff = new View(this);
            android.graphics.drawable.GradientDrawable oval = new android.graphics.drawable.GradientDrawable();
            oval.setShape(android.graphics.drawable.GradientDrawable.OVAL);
            oval.setColor(cloudTint);
            oval.setStroke(dp(1), 0xff9874bd);
            puff.setBackground(oval);
            int size = dp(i == 1 ? 27 : 21);
            FrameLayout.LayoutParams puffLp = new FrameLayout.LayoutParams(size, size);
            puffLp.leftMargin = dp(i == 0 ? 18 : i == 1 ? 38 : 59);
            puffLp.topMargin = dp(-7 - (i == 1 ? 5 : 0));
            dialogueShell.addView(puff, puffLp);
        }
        LinearLayout dialogueColumn = new LinearLayout(this);''',
"cloud lobes")

once(
'''        FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.setMargins(dp(20),dp(112),dp(20),0);
        stage.addView(dialogueShell,questionLp);
        dialogueShell.setAlpha(0f);dialogueShell.setTranslationY(dp(12));dialogueShell.setScaleX(.985f);dialogueShell.setScaleY(.985f);
        dialogueShell.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(100).setDuration(460).setInterpolator(new android.view.animation.DecelerateInterpolator(1.25f)).start();''',
'''        FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(dp(292),-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.setMargins(dp(18),dp(148),dp(18),0);
        stage.addView(dialogueShell,questionLp);
        dialogueShell.setPivotX(dp(146));dialogueShell.setPivotY(dp(30));
        dialogueShell.setAlpha(0f);dialogueShell.setTranslationY(dp(12));dialogueShell.setScaleX(.94f);dialogueShell.setScaleY(.94f);
        dialogueShell.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(100).setDuration(460).setInterpolator(new android.view.animation.DecelerateInterpolator(1.25f)).start();
        android.animation.ObjectAnimator cloudWobble = android.animation.ObjectAnimator.ofFloat(dialogueShell,"rotation",-1.15f,1.15f);
        cloudWobble.setDuration(2300);cloudWobble.setRepeatCount(-1);cloudWobble.setRepeatMode(android.animation.ValueAnimator.REVERSE);
        cloudWobble.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());cloudWobble.start();
        android.animation.ObjectAnimator cloudFloat = android.animation.ObjectAnimator.ofFloat(dialogueShell,"translationY",dp(-1),dp(2));
        cloudFloat.setDuration(1900);cloudFloat.setRepeatCount(-1);cloudFloat.setRepeatMode(android.animation.ValueAnimator.REVERSE);
        cloudFloat.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());cloudFloat.start();''',
"compact wobbling cloud")

once(
'''        lower.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x00100c18,0x99100c18,0xe6080710}));
        lower.setElevation(dp(2));''',
'''        android.graphics.drawable.GradientDrawable answerWindow = new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xf01c1725,0xf50d0b13});
        answerWindow.setCornerRadius(dp(22));
        answerWindow.setStroke(dp(1),0xff514261);
        lower.setBackground(answerWindow);
        lower.setElevation(dp(9));''',
"answer tray surface")

once(
'''        FrameLayout.LayoutParams lowerLp=new FrameLayout.LayoutParams(-1,(int)(getResources().getDisplayMetrics().heightPixels*0.42f),Gravity.BOTTOM);
        lowerLp.setMargins(dp(8),0,dp(8),dp(8));''',
'''        FrameLayout.LayoutParams lowerLp=new FrameLayout.LayoutParams(-1,(int)(getResources().getDisplayMetrics().heightPixels*0.30f),Gravity.BOTTOM);
        lowerLp.setMargins(dp(10),0,dp(10),dp(8));''',
"answer tray height")

if "cloudWobble" not in s or "heightPixels*0.30f" not in s or "dp(292)" not in s:
    raise SystemExit("Cadenza dialogue layout assertions failed")
java.write_text(s)
print("Applied Cadenza cloud dialogue + compact 30%-height bottom answer tray.")
