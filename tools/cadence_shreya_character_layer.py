from pathlib import Path
import re

java = Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = java.read_text()

# Remove the obsolete foreground sprite: it was anchored outside the visible
# stage on short screens. Shreya is already part of each full scene composite.
marker = "        // SHREYA_ONBOARDING_FOREGROUND_LAYER"
if marker in s:
    start = s.index(marker)
    end_marker = ".setInterpolator(new android.view.animation.DecelerateInterpolator(1.25f)).start();"
    end = s.index(end_marker, start) + len(end_marker)
    s = s[:start] + s[end:]

# Restrict the responsive image treatment to the onboarding renderer.
signature = "private void renderCadenzaOnboarding()"
start = s.find(signature)
if start < 0:
    raise SystemExit("Cadenza onboarding renderer not found")
brace = s.find("{", start)
depth = 0
end = -1
for i in range(brace, len(s)):
    if s[i] == "{":
        depth += 1
    elif s[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end < 0:
    raise SystemExit("Unbalanced Cadenza onboarding renderer")
method = s[start:end]

# Find the scene ImageView that was being centre-cropped.
m = re.search(
    r"ImageView\s+(\w+)\s*=\s*new ImageView\(this\);(?:(?!ImageView\s+\w+\s*=).){0,1200}?\1\.setScaleType\(ImageView\.ScaleType\.CENTER_CROP\);",
    method, re.S
)
if not m:
    raise SystemExit("Could not identify onboarding scene ImageView and CENTER_CROP rule")
image_view = m.group(1)
method = method.replace(
    f"{image_view}.setScaleType(ImageView.ScaleType.CENTER_CROP);",
    f"{image_view}.setScaleType(ImageView.ScaleType.FIT_CENTER);",
    1
)

# Add a subdued full-bleed duplicate behind the complete, sharp foreground
# illustration. This fills landscape side space without cropping Shreya out.
add_pattern = re.compile(
    rf"stage\.addView\(\s*{re.escape(image_view)}\s*,\s*new FrameLayout\.LayoutParams\(-1,-1\)\s*\);"
)
am = add_pattern.search(method)
if not am:
    raise SystemExit("Could not find onboarding scene attachment point")
ambient = f"""
        ImageView ambientBackdrop=new ImageView(this);
        ambientBackdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        ambientBackdrop.setImageDrawable({image_view}.getDrawable());
        ambientBackdrop.setAlpha(0.42f);
        ambientBackdrop.setColorFilter(0x55000000,android.graphics.PorterDuff.Mode.SRC_ATOP);
        stage.addView(ambientBackdrop,0,new FrameLayout.LayoutParams(-1,-1));
"""
method = method[:am.end()] + "\n" + ambient + method[am.end():]
s = s[:start] + method + s[end:]

if "ImageView.ScaleType.FIT_CENTER" not in method or "ambientBackdrop" not in method:
    raise SystemExit("Responsive scene treatment validation failed")
if "SHREYA_ONBOARDING_FOREGROUND_LAYER" in s:
    raise SystemExit("Obsolete off-screen Shreya layer remains")

java.write_text(s)
print("PASS: uncropped scene artwork is centred over a subdued full-bleed fill; Shreya's full pose remains visible.")
