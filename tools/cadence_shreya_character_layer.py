from pathlib import Path

java = Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = java.read_text()
if 'private android.widget.FrameLayout shreyaAvatarFrame(' not in s:
    raise SystemExit("Shreya pose renderer is missing")

# Insert the independent character immediately above the dialogue layer.
# This stable renderer statement survives the later identity/scale transforms.
anchor = '// Shreya is composited into the scene artwork at the room\'s floor plane.'
if s.count(anchor) != 1:
    raise SystemExit(f"Expected one Shreya scene-layer insertion point, found {s.count(anchor)}")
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
s = s.replace(anchor, anchor + "\n" + insert, 1)
if 'FrameLayout questionBubble' not in s:
    raise SystemExit("Dialogue layer anchor missing")
java.write_text(s)
print("PASS: Shreya foreground character layer inserted before the dialogue layer.")
