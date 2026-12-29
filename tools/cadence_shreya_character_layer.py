from pathlib import Path

java = Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = java.read_text()
if 'private android.widget.FrameLayout shreyaAvatarFrame(' not in s:
    raise SystemExit("Shreya pose renderer is missing")

# Add Shreya to the scene stage after it has been created and attached.
# This scope owns "stage"; it does not depend on question-local variables.
anchor = 'content.addView(stage,stageLp);'
if s.count(anchor) != 1:
    raise SystemExit(f"Expected one stage attachment point, found {s.count(anchor)}")
if 'SHREYA_ONBOARDING_FOREGROUND_LAYER' in s:
    raise SystemExit("Shreya foreground layer already exists")
insert = r"""
        // SHREYA_ONBOARDING_FOREGROUND_LAYER
        android.widget.FrameLayout shreyaCharacter = shreyaAvatarFrame("idle", 260, 300);
        shreyaCharacter.setContentDescription("Shreya, your Cadence guide");
        shreyaCharacter.setElevation(dp(5));
        shreyaCharacter.setAlpha(0f);
        shreyaCharacter.setTranslationY(dp(18));
        android.widget.FrameLayout.LayoutParams shreyaLp =
            new android.widget.FrameLayout.LayoutParams(dp(260), dp(300),
                android.view.Gravity.BOTTOM | android.view.Gravity.CENTER_HORIZONTAL);
        shreyaLp.setMargins(dp(8), 0, dp(8), dp(142));
        stage.addView(shreyaCharacter, shreyaLp);
        shreyaCharacter.animate().alpha(1f).translationY(0f)
            .setStartDelay(80).setDuration(620)
            .setInterpolator(new android.view.animation.DecelerateInterpolator(1.25f)).start();
"""
s = s.replace(anchor, anchor + "\n" + insert, 1)
java.write_text(s)
print("PASS: Shreya foreground character layer inserted before the dialogue layer.")
