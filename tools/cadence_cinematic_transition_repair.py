from pathlib import Path
import sys

root = Path(sys.argv[1])
java = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
source = java.read_text()

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, found {count}")
    source = source.replace(old, new, 1)

# Capture the outgoing onboarding frame before rebuilding the next question.
replace_once(
'''        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);''',
'''        android.graphics.Bitmap previousScene = null;
        try {
            if (content.getWidth() > 0 && content.getHeight() > 0) {
                previousScene = android.graphics.Bitmap.createBitmap(
                    content.getWidth(), content.getHeight(), android.graphics.Bitmap.Config.ARGB_8888);
                content.draw(new android.graphics.Canvas(previousScene));
            }
        } catch (Throwable ignored) {
            if (previousScene != null) { previousScene.recycle(); previousScene = null; }
        }
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);''',
"outgoing scene capture")

# Replace the single generic question bubble with a layered dialogue card.
replace_once(
'''        line.setBackground(dialogue);line.setShadowLayer(dp(14),0f,dp(5),0xb8000000);line.setElevation(dp(8));
        FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.setMargins(dp(24),dp(112),dp(24),0);
        stage.addView(line,questionLp);
        line.setAlpha(0f);line.setTranslationY(dp(14));line.setScaleX(.965f);line.setScaleY(.965f);
        line.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(90).setDuration(540).setInterpolator(new android.view.animation.OvershootInterpolator(1.18f)).start();''',
'''        line.setBackgroundColor(0x00000000);
        line.setPadding(dp(5),dp(3),dp(5),dp(3));
        line.setGravity(Gravity.CENTER_VERTICAL);
        line.setTextAlignment(View.TEXT_ALIGNMENT_VIEW_START);
        line.setLetterSpacing(.012f);
        FrameLayout dialogueShell = new FrameLayout(this);
        dialogueShell.setBackground(dialogue);
        dialogueShell.setElevation(dp(12));
        dialogueShell.setClipToPadding(false);
        LinearLayout dialogueColumn = new LinearLayout(this);
        dialogueColumn.setOrientation(LinearLayout.VERTICAL);
        dialogueColumn.setPadding(dp(15),dp(10),dp(15),dp(10));
        TextView speakerTag = txt("CADENZA   /   "+chapterNames[chapter],8,0xffc9a8ee,true);
        speakerTag.setLetterSpacing(.16f);
        dialogueColumn.addView(speakerTag,m(-1,-2,0,0,0,3));
        dialogueColumn.addView(line,m(-1,-2,0,0,0,0));
        dialogueShell.addView(dialogueColumn,new FrameLayout.LayoutParams(-1,-2));
        View violetEdge = new View(this);
        violetEdge.setBackground(bg(0xffb68ae8,4));
        FrameLayout.LayoutParams edgeLp = new FrameLayout.LayoutParams(dp(3),-1,Gravity.LEFT|Gravity.CENTER_VERTICAL);
        edgeLp.setMargins(dp(1),dp(9),0,dp(9));
        dialogueShell.addView(violetEdge,edgeLp);
        FrameLayout.LayoutParams questionLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
        questionLp.setMargins(dp(20),dp(112),dp(20),0);
        stage.addView(dialogueShell,questionLp);
        dialogueShell.setAlpha(0f);dialogueShell.setTranslationY(dp(12));dialogueShell.setScaleX(.985f);dialogueShell.setScaleY(.985f);
        dialogueShell.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f).setStartDelay(100).setDuration(460).setInterpolator(new android.view.animation.DecelerateInterpolator(1.25f)).start();''',
"layered dialogue card")

# Crossfade the previous question over the new scene, so the transition is continuous.
replace_once(
'''        content.addView(root,m(-1,getResources().getDisplayMetrics().heightPixels,0,0,0,0));
        speakShreya(''',
'''        content.addView(root,m(-1,getResources().getDisplayMetrics().heightPixels,0,0,0,0));
        if (previousScene != null) {
            final android.graphics.Bitmap outgoingFrame = previousScene;
            ImageView transitionCover = new ImageView(this);
            transitionCover.setScaleType(ImageView.ScaleType.FIT_XY);
            transitionCover.setImageBitmap(outgoingFrame);
            transitionCover.setAlpha(1f);
            root.addView(transitionCover,new FrameLayout.LayoutParams(-1,-1));
            transitionCover.animate().alpha(0f).setDuration(480)
                .setInterpolator(new android.view.animation.DecelerateInterpolator())
                .withEndAction(() -> {
                    root.removeView(transitionCover);
                    if (!outgoingFrame.isRecycled()) outgoingFrame.recycle();
                }).start();
        }
        speakShreya(''',
"scene crossfade")

if "dialogueShell.animate()" not in source or "outgoingFrame.recycle()" not in source:
    raise SystemExit("Cinematic onboarding verification failed")

java.write_text(source)
print("Applied layered Cadenza dialogue and outgoing-to-incoming scene crossfade.")
