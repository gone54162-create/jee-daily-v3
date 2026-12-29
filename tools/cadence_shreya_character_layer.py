from pathlib import Path

java = Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = java.read_text()
if 'private android.widget.FrameLayout shreyaAvatarFrame(' not in s:
    raise SystemExit("Shreya pose renderer is missing")

# Insert immediately before the generated question bubble.
# The dialogue container is part of the actual four-chapter renderer.
anchor = 'FrameLayout questionCard'
if s.count(anchor) != 1:
    raise SystemExit(f"Expected one question-card insertion point, found {s.count(anchor)}")
if 'SHREYA_ONBOARDING_FOREGROUND_LAYER' in s:
    raise SystemExit("Shreya foreground layer already exists")

insert = r"""
        // SHREYA_ONBOARDING_FOREGROUND_LAYER
        // Keep Shreya independent from the scene artwork on every question.
        android.widget.FrameLayout shreyaCharacter = shreyaAvatarFrame(moods[step], 260, 300);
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
s = s.replace(anchor, insert + "\n        " + anchor, 1)
if 'FrameLayout questionCard' not in s:
    raise SystemExit("Question-card dialogue layer anchor missing")
java.write_text(s)
print("PASS: Shreya foreground character layer inserted before the dialogue layer.")
