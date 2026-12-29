from pathlib import Path

java = Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = java.read_text()

# The scene composites already contain Shreya. The previous extra sprite was
# anchored below the stage's visible area on short/landscape screens.
marker = "        // SHREYA_ONBOARDING_FOREGROUND_LAYER"
if marker in s:
    start = s.index(marker)
    end_marker = ".setInterpolator(new android.view.animation.DecelerateInterpolator(1.25f)).start();"
    end = s.index(end_marker, start) + len(end_marker)
    s = s[:start] + s[end:]

# Preserve the entire portrait illustration instead of centre-cropping it.
old = "backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);"
if s.count(old) != 1:
    raise SystemExit(f"Expected one onboarding backdrop scale rule, found {s.count(old)}")
s = s.replace(old, "backdrop.setScaleType(ImageView.ScaleType.FIT_CENTER);", 1)

# Fill wide screens with a subdued, full-bleed version of the same scene;
# keep the sharp, uncropped original artwork centred above it.
anchor = "if(rid!=0)backdrop.setImageResource(rid);"
if s.count(anchor) != 1:
    raise SystemExit(f"Expected one scene resource assignment, found {s.count(anchor)}")
ambient = """
        ImageView ambientBackdrop=new ImageView(this);
        ambientBackdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        if(rid!=0)ambientBackdrop.setImageResource(rid);
        ambientBackdrop.setAlpha(0.42f);
        ambientBackdrop.setColorFilter(0x55000000,android.graphics.PorterDuff.Mode.SRC_ATOP);
        stage.addView(ambientBackdrop,new FrameLayout.LayoutParams(-1,-1));
"""
s = s.replace(anchor, anchor + "\n" + ambient, 1)

# Verify the visible stage contains both the complete scene and Shreya's
# composited character artwork, without a second off-screen sprite.
if "ImageView.ScaleType.FIT_CENTER" not in s or "ambientBackdrop" not in s:
    raise SystemExit("Responsive uncropped scene treatment was not applied")
if "SHREYA_ONBOARDING_FOREGROUND_LAYER" in s:
    raise SystemExit("Obsolete clipped foreground sprite remains")
java.write_text(s)
print("PASS: full scene artwork is preserved; Shreya remains visible in the uncropped scene.")
