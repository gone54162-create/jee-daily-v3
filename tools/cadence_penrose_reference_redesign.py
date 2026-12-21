from pathlib import Path

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
source = activity.read_text()
class_start = source.find("private final class PenroseProgressView extends View")
if class_start < 0:
    raise SystemExit("PenroseProgressView class not found")
brace = source.find("{", class_start)
depth = 0
end = -1
for i in range(brace, len(source)):
    if source[i] == "{":
        depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end < 0:
    raise SystemExit("PenroseProgressView braces are unbalanced")

replacement = r'''private final class PenroseProgressView extends View {
        private final android.graphics.Paint p = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG | android.graphics.Paint.DITHER_FLAG);
        private float progress;
        private final float targetProgress;
        private float lightPhase;
        private android.animation.ValueAnimator lightMotion;

        PenroseProgressView(Context c, float value) {
            super(c);
            targetProgress = Math.max(0f, Math.min(1f, value));
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
            post(() -> {
                android.animation.ValueAnimator a = android.animation.ValueAnimator.ofFloat(0f, targetProgress);
                a.setDuration(1250L);
                a.setInterpolator(new android.view.animation.DecelerateInterpolator());
                a.addUpdateListener(v -> { progress = (Float) v.getAnimatedValue(); invalidate(); });
                a.start();
            });
        }

        @Override protected void onAttachedToWindow() {
            super.onAttachedToWindow();
            if (lightMotion == null) {
                lightMotion = android.animation.ValueAnimator.ofFloat(0f, 1f);
                lightMotion.setDuration(4200L);
                lightMotion.setRepeatCount(android.animation.ValueAnimator.INFINITE);
                lightMotion.setInterpolator(new android.view.animation.LinearInterpolator());
                lightMotion.addUpdateListener(a -> { lightPhase = (Float) a.getAnimatedValue(); invalidate(); });
            }
            if (!lightMotion.isStarted()) lightMotion.start();
        }

        @Override protected void onDetachedFromWindow() {
            if (lightMotion != null) lightMotion.cancel();
            super.onDetachedFromWindow();
        }

        private android.graphics.Path polygon(float... xy) {
            android.graphics.Path path = new android.graphics.Path();
            path.moveTo(xy[0], xy[1]);
            for (int i = 2; i < xy.length; i += 2) path.lineTo(xy[i], xy[i + 1]);
            path.close();
            return path;
        }

        @Override protected void onDraw(android.graphics.Canvas canvas) {
            super.onDraw(canvas);
            float w = getWidth(), h = getHeight();
            if (w <= 0 || h <= 0) return;

            // One closed, continuous Penrose band. The inner cut-out is part of
            // the same even-odd path: no independent cuboids, caps or corner gaps.
            float cx = w * .5f, top = h * .105f, bottom = h * .885f;
            float left = w * .075f, right = w * .925f;
            android.graphics.Path outer = polygon(cx, top, right, bottom, left, bottom);
            android.graphics.Path inner = polygon(cx, h * .385f, w * .665f, h * .755f, w * .335f, h * .755f);
            android.graphics.Path band = new android.graphics.Path();
            band.setFillType(android.graphics.Path.FillType.EVEN_ODD);
            band.addPath(outer);
            band.addPath(inner);

            canvas.save();
            // Deep extruded underside and contact shadow.
            android.graphics.Path extrusion = new android.graphics.Path(band);
            android.graphics.Matrix offset = new android.graphics.Matrix();
            offset.setTranslate(dp(7), dp(9));
            extrusion.transform(offset);
            p.setStyle(android.graphics.Paint.Style.FILL);
            p.setShader(null);
            p.setColor(0xff21102f);
            p.setShadowLayer(dp(13), dp(1), dp(5), 0xaa6b32a1);
            canvas.drawPath(extrusion, p);
            p.clearShadowLayer();

            // Silver metal is the zero-progress state.
            p.setStyle(android.graphics.Paint.Style.FILL);
            p.setShader(new android.graphics.LinearGradient(0, top, 0, bottom,
                new int[]{0xfff8f5ff, 0xffd7d2e0, 0xff8e899b, 0xffd8d3e1},
                new float[]{0f, .36f, .76f, 1f}, android.graphics.Shader.TileMode.CLAMP));
            canvas.drawPath(band, p);
            p.setShader(null);

            // Purple fills the exact same connected band as the daily goal advances.
            if (progress > 0f) {
                canvas.save();
                canvas.clipRect(0, 0, w * progress, h);
                p.setStyle(android.graphics.Paint.Style.FILL);
                p.setShader(new android.graphics.LinearGradient(0, top, 0, bottom,
                    new int[]{0xfff4dcff, 0xffc17af3, 0xff873cc4, 0xff4a1d70},
                    new float[]{0f, .34f, .72f, 1f}, android.graphics.Shader.TileMode.CLAMP));
                p.setShadowLayer(dp(8), 0, dp(1), 0x775d2a94);
                canvas.drawPath(band, p);
                p.clearShadowLayer();
                p.setShader(null);
                canvas.restore();
            }

            // Polished bevels: bright outer arris, darker inner arris and a
            // narrow moving silver reflection. The silhouette stays unbroken.
            p.setStyle(android.graphics.Paint.Style.STROKE);
            p.setStrokeJoin(android.graphics.Paint.Join.MITER);
            p.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            p.setStrokeWidth(dp(1.7f));
            p.setColor(0xfff7efff);
            canvas.drawPath(outer, p);
            p.setStrokeWidth(dp(1.15f));
            p.setColor(0xff4a315f);
            canvas.drawPath(inner, p);

            android.graphics.PathMeasure measure = new android.graphics.PathMeasure(outer, true);
            float length = measure.getLength();
            if (length > 0f) {
                float head = lightPhase * length;
                float span = Math.min(dp(58), length * .12f);
                android.graphics.Path glint = new android.graphics.Path();
                if (head + span <= length) measure.getSegment(head, head + span, glint, true);
                else {
                    measure.getSegment(head, length, glint, true);
                    measure.getSegment(0, head + span - length, glint, true);
                }
                p.setStrokeWidth(dp(2.1f));
                p.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                p.setColor(0xfffdfaff);
                p.setShadowLayer(dp(8), 0, 0, 0x99d8b4ff);
                canvas.drawPath(glint, p);
                p.clearShadowLayer();
            }
            p.setStyle(android.graphics.Paint.Style.FILL);
            p.setShader(null);
            canvas.restore();
        }
    }'''

source = source[:class_start] + replacement + source[end:]
activity.write_text(source)

# Keep the logo and progress indicator on the same single connected geometry.
# This also ensures no legacy beam()/cap() renderer remains active.
if source.count("private final class PenroseProgressView extends View") != 1:
    raise SystemExit("Penrose renderer replacement count is invalid")
if "android.graphics.Path.FillType.EVEN_ODD" not in source or "canvas.clipRect(0, 0, w * progress, h)" not in source:
    raise SystemExit("Connected Penrose/progress verification failed")

gradle = Path("app/build.gradle")
import re
g = gradle.read_text()
g, nc = re.subn(r'versionCode\s+\d+', 'versionCode 18', g, count=1)
g, nv = re.subn(r"versionName\s+'[^']+'", "versionName '1.17'", g, count=1)
if nc != 1 or nv != 1:
    raise SystemExit("Could not advance Cadence install version")
gradle.write_text(g)
print("Installed continuous beveled Penrose band with silver-to-purple progress fill.")
