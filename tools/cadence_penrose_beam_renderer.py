from pathlib import Path
import re

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
source = activity.read_text()
start = source.index("private final class PenroseProgressView extends View")
brace = source.index("{", start)
depth = 0
end = None
for i in range(brace, len(source)):
    if source[i] == "{":
        depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end is None:
    raise SystemExit("PenroseProgressView braces are unbalanced")

new_class = r'''private final class PenroseProgressView extends View {
        private final android.graphics.Paint paint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG | android.graphics.Paint.DITHER_FLAG);
        private float progress;
        private final float targetProgress;
        private float lightPhase;
        private android.animation.ValueAnimator lightMotion;

        PenroseProgressView(Context c, float value) {
            super(c);
            targetProgress = Math.max(0f, Math.min(1f, value));
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
            setBackgroundColor(Color.TRANSPARENT);
            post(() -> {
                android.animation.ValueAnimator a = android.animation.ValueAnimator.ofFloat(0f, targetProgress);
                a.setDuration(1150L);
                a.setInterpolator(new android.view.animation.DecelerateInterpolator());
                a.addUpdateListener(v -> { progress = (Float) v.getAnimatedValue(); invalidate(); });
                a.start();
            });
        }

        @Override protected void onAttachedToWindow() {
            super.onAttachedToWindow();
            if (lightMotion == null) {
                lightMotion = android.animation.ValueAnimator.ofFloat(0f, 1f);
                lightMotion.setDuration(4300L);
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

        private android.graphics.Path polygon(float ox, float oy, float scale, float... xy) {
            android.graphics.Path path = new android.graphics.Path();
            path.moveTo(ox + xy[0] * scale, oy + xy[1] * scale);
            for (int i = 2; i < xy.length; i += 2) path.lineTo(ox + xy[i] * scale, oy + xy[i + 1] * scale);
            path.close();
            return path;
        }

        private void drawFace(android.graphics.Canvas c, android.graphics.Path path, int[] colors, float[] stops, float top, float bottom, float strokeWidth) {
            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setShader(new android.graphics.LinearGradient(0, top, 0, bottom, colors, stops, android.graphics.Shader.TileMode.CLAMP));
            paint.clearShadowLayer();
            c.drawPath(path, paint);
            paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeWidth(strokeWidth);
            paint.setColor(0xff241033);
            c.drawPath(path, paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);
        }

        @Override protected void onDraw(android.graphics.Canvas canvas) {
            super.onDraw(canvas);
            float w = getWidth(), h = getHeight();
            if (w <= 0 || h <= 0) return;

            // Three separately constructed L/chevron beams, not a hollow triangle ring.
            final float scale = Math.min((w - dp(14)) / 498f, (h - dp(14)) / 433f);
            final float ox = (w - 498f * scale) * .5f;
            final float oy = (h - 433f * scale) * .5f;
            final float outline = 7f * scale;
            final float depth = 7f * scale;

            android.graphics.Path lower = polygon(ox, oy, scale, 154,365, 496,365, 458,431, 40,431);
            android.graphics.Path left = polygon(ox, oy, scale, 211,2, 2,365, 40,431, 211,134, 306,299, 382,299);
            android.graphics.Path right = polygon(ox, oy, scale, 496,365, 287,2, 211,2, 382,299, 192,299);

            android.graphics.Path all = new android.graphics.Path(lower);
            if (!all.op(left, android.graphics.Path.Op.UNION) || !all.op(right, android.graphics.Path.Op.UNION))
                throw new IllegalStateException("Penrose beam mask union failed");

            canvas.save();
            // Offset underside creates real thickness below the three front faces.
            canvas.save();
            canvas.translate(0, depth);
            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setShader(null);
            paint.setColor(0xff21102f);
            paint.setShadowLayer(dp(10), dp(1), dp(4), 0x995b2b88);
            canvas.drawPath(lower, paint);
            canvas.drawPath(left, paint);
            canvas.drawPath(right, paint);
            paint.clearShadowLayer();
            canvas.restore();

            // Back-to-front order creates the alternating impossible junctions.
            drawFace(canvas, lower,
                new int[]{0xff76449a,0xff4b2869,0xff2d173f,0xff1c0d29},
                new float[]{0f,.28f,.72f,1f}, oy + 365f*scale, oy + 431f*scale, outline);
            drawFace(canvas, left,
                new int[]{0xffe0baff,0xffa85ce8,0xff7833bd,0xff42145e},
                new float[]{0f,.22f,.58f,1f}, oy, oy + 431f*scale, outline);
            drawFace(canvas, right,
                new int[]{0xfff0dcff,0xffbd8bea,0xff7135a9,0xff2c1044},
                new float[]{0f,.28f,.68f,1f}, oy, oy + 431f*scale, outline);

            // Silver base gradually becomes purple, clipped to the union of the three beams.
            if (progress > 0f) {
                canvas.save();
                canvas.clipPath(all);
                canvas.clipRect(0, 0, w * progress, h);
                paint.setStyle(android.graphics.Paint.Style.FILL);
                paint.setShader(new android.graphics.LinearGradient(0, oy, 0, oy + 431f*scale,
                    new int[]{0xfff2dcff,0xffc17af3,0xff8a43c8,0xff4c206f},
                    new float[]{0f,.32f,.72f,1f}, android.graphics.Shader.TileMode.CLAMP));
                canvas.drawPath(all, paint);
                paint.setShader(null);
                canvas.restore();
                // Restore the dark machined arrises over the progress fill.
                paint.setStyle(android.graphics.Paint.Style.STROKE);
                paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
                paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
                paint.setStrokeWidth(outline);
                paint.setColor(0xff241033);
                canvas.drawPath(lower, paint);
                canvas.drawPath(left, paint);
                canvas.drawPath(right, paint);
                paint.setStyle(android.graphics.Paint.Style.FILL);
            }

            // Machined bevel glints follow the beam edges, never a triangular spine.
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeWidth(Math.max(1f, 2f * scale));
            paint.setColor(0xffead2ff);
            canvas.drawLine(211*scale+ox, 10*scale+oy, 12*scale+ox, 365*scale+oy, paint);
            canvas.drawLine(296*scale+ox, 10*scale+oy, 489*scale+ox, 353*scale+oy, paint);
            paint.setStrokeWidth(Math.max(.8f, 1.4f * scale));
            paint.setColor(0xffc08ce8);
            canvas.drawLine(160*scale+ox, 369*scale+oy, 488*scale+ox, 369*scale+oy, paint);

            android.graphics.Path route = new android.graphics.Path();
            route.moveTo(249*scale+ox, 35*scale+oy);
            route.lineTo(458*scale+ox, 365*scale+oy);
            route.lineTo(80*scale+ox, 398*scale+oy);
            route.close();
            android.graphics.PathMeasure measure = new android.graphics.PathMeasure(route, true);
            float length = measure.getLength();
            if (length > 0f) {
                float head = lightPhase * length;
                float span = Math.min(dp(25), length * .09f);
                android.graphics.Path glint = new android.graphics.Path();
                if (head + span <= length) measure.getSegment(head, head + span, glint, true);
                else {
                    measure.getSegment(head, length, glint, true);
                    measure.getSegment(0, head + span - length, glint, true);
                }
                paint.setStrokeWidth(Math.max(1f, 2f * scale));
                paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                paint.setColor(0xfffdfaff);
                paint.setShadowLayer(dp(6), 0, 0, 0x99d8b4ff);
                canvas.drawPath(glint, paint);
                paint.clearShadowLayer();
            }
            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setShader(null);
            canvas.restore();
        }
    }'''

source = source[:start] + new_class + source[end:]
if source.count("private final class PenroseProgressView extends View") != 1:
    raise SystemExit("Expected exactly one PenroseProgressView")
activity.write_text(source)

icon = Path("app/src/main/res/drawable/ic_jee_mark.xml")
if icon.exists():
    icon.write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="94dp"
    android:viewportWidth="498" android:viewportHeight="433">
    <path android:fillColor="#100817" android:pathData="M0,0h498v433h-498z"/>
    <path android:fillColor="#21102f" android:pathData="M154,372h342l-38,66h-418z"/>
    <path android:fillColor="#4b2869" android:pathData="M154,365h342l-38,66h-418z" android:strokeColor="#241033" android:strokeWidth="7"/>
    <path android:fillColor="#7833bd" android:pathData="M211,2L2,365l38,66 171,-297 95,165h76z" android:strokeColor="#241033" android:strokeWidth="7"/>
    <path android:fillColor="#bd8bea" android:pathData="M496,365L287,2h-76l171,297h-190z" android:strokeColor="#241033" android:strokeWidth="7"/>
</vector>''')

gradle = Path("app/build.gradle")
g = gradle.read_text()
g, nc = re.subn(r'versionCode\s+\d+', 'versionCode 20', g, count=1)
g, nv = re.subn(r"versionName\s+'[^']+'", "versionName '1.19'", g, count=1)
if nc != 1 or nv != 1:
    raise SystemExit("Could not advance Cadence install version")
gradle.write_text(g)
print("Applied separate Penrose beams, over-under stacking, 3D extrusion and progress mask.")
