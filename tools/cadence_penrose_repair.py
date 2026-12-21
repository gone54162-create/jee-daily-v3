from pathlib import Path
import re

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = activity.read_text()

def replace_method(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise RuntimeError("Missing method: " + signature)
    brace = src.find("{", start)
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[:start] + replacement + src[i+1:]
    raise RuntimeError("Unclosed method: " + signature)

# Restore the Daily / Weekly / Monthly analytics and actual session-history panel.
focus_anchor = 'content.addView(gauge,m(-1,dp(230),0,1,0,8));'
if focus_anchor not in s:
    raise RuntimeError("Focus Penrose gauge anchor missing")
if 'renderFocusStats();' not in s[s.find('private void renderFocus()'):s.find('private void renderFocusStats()')]:
    s = s.replace(focus_anchor, focus_anchor + '\n        renderFocusStats();', 1)

# Replace the flat, corner-patched triangle with a continuous 3D Penrose-style beam.
penrose = r'''    private final class PenroseProgressView extends View {
        private final android.graphics.Paint paint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.Path loop = new android.graphics.Path();
        private final android.graphics.Path partial = new android.graphics.Path();
        private float progress;
        private final float targetProgress;

        PenroseProgressView(Context c, float f) {
            super(c);
            targetProgress = Math.max(0f, Math.min(1f, f));
            progress = 0f;
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
            setBackgroundColor(Color.TRANSPARENT);
            post(() -> {
                android.animation.ValueAnimator animator = android.animation.ValueAnimator.ofFloat(0f, targetProgress);
                animator.setDuration(1100L);
                animator.setInterpolator(new android.view.animation.DecelerateInterpolator());
                animator.addUpdateListener(v -> {
                    progress = (Float) v.getAnimatedValue();
                    invalidate();
                });
                animator.start();
            });
        }

        void setProgress(float value) {
            progress = Math.max(0f, Math.min(1f, value));
            invalidate();
        }

        private void buildLoop(float w, float h) {
            loop.reset();
            float cx = w * .5f;
            float top = dp(24);
            float left = dp(42);
            float right = w - dp(42);
            float bottom = h - dp(31);
            loop.moveTo(cx, top);
            loop.lineTo(right, bottom);
            loop.lineTo(left, bottom);
            loop.close();
        }

        private void drawStroke(android.graphics.Canvas c, android.graphics.Path path, float width,
                                int color, android.graphics.Paint.Join join, android.graphics.Paint.Cap cap) {
            paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(dp(width));
            paint.setStrokeJoin(join);
            paint.setStrokeCap(cap);
            paint.setColor(color);
            paint.clearShadowLayer();
            c.drawPath(path, paint);
        }

        private void drawInterlockSeam(android.graphics.Canvas c, float distance, float length, boolean purple) {
            android.graphics.PathMeasure measure = new android.graphics.PathMeasure(loop, true);
            float[] pos = new float[2], tan = new float[2];
            if (!measure.getPosTan(Math.min(length - 1f, distance), pos, tan)) return;
            float nx = -tan[1], ny = tan[0];
            float half = dp(10.5f);
            float x1 = pos[0] - nx * half, y1 = pos[1] - ny * half;
            float x2 = pos[0] + nx * half, y2 = pos[1] + ny * half;
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeCap(android.graphics.Paint.Cap.SQUARE);
            paint.setStrokeWidth(dp(2.4f));
            paint.setColor(purple ? 0xff43215f : 0xff55515f);
            paint.setShader(null);
            paint.clearShadowLayer();
            c.drawLine(x1, y1, x2, y2, paint);
            paint.setStrokeWidth(dp(0.9f));
            paint.setColor(purple ? 0xffe7c9ff : 0xfff6f3ff);
            c.drawLine(x1 - dp(1), y1 - dp(1), x2 - dp(1), y2 - dp(1), paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);
        }

        @Override protected void onDraw(android.graphics.Canvas c) {
            super.onDraw(c);
            float w = getWidth(), h = getHeight();
            if (w <= 0 || h <= 0) return;
            buildLoop(w, h);

            // Deep extruded underside creates visible thickness instead of a flat outline.
            c.save();
            c.translate(dp(6), dp(8));
            drawStroke(c, loop, 30f, 0xff29123c,
                android.graphics.Paint.Join.MITER, android.graphics.Paint.Cap.BUTT);
            c.restore();

            // Dark bevel/outer edge.
            drawStroke(c, loop, 30f, 0xff37313f,
                android.graphics.Paint.Join.MITER, android.graphics.Paint.Cap.BUTT);

            // Silver metallic base remains visible wherever the goal is incomplete.
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(dp(25f));
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setShader(new android.graphics.LinearGradient(0, dp(10), w, h,
                new int[]{0xfff8f6ff, 0xffc5c2d0, 0xff777481, 0xffaaa6b5},
                new float[]{0f, .34f, .72f, 1f}, android.graphics.Shader.TileMode.CLAMP));
            paint.setShadowLayer(dp(7), dp(1), dp(3), 0x665e4b73);
            c.drawPath(loop, paint);
            paint.clearShadowLayer();
            paint.setShader(null);

            // Bevel highlight on the upper edge of the metal beam.
            c.save();
            c.translate(-dp(1.1f), -dp(1.4f));
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(dp(1.7f));
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setColor(0xbfffffff);
            c.drawPath(loop, paint);
            c.restore();

            // Purple replaces the same continuous beam in proportion to the real goal completion.
            android.graphics.PathMeasure measure = new android.graphics.PathMeasure(loop, true);
            float length = measure.getLength();
            partial.reset();
            if (progress >= .999f) {
                partial.set(loop);
            } else if (progress > 0f && length > 0f) {
                measure.getSegment(0f, length * progress, partial, true);
            }
            if (progress > 0f) {
                paint.setStyle(android.graphics.Paint.Style.STROKE);
                paint.setStrokeWidth(dp(25f));
                paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
                paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
                paint.setShader(new android.graphics.LinearGradient(0, dp(8), w, h,
                    new int[]{0xffffeaff, 0xffd49aff, 0xff9a4cdb, 0xff65269d},
                    new float[]{0f, .28f, .68f, 1f}, android.graphics.Shader.TileMode.CLAMP));
                paint.setShadowLayer(dp(progress >= .999f ? 23f : 13f), 0f, dp(2),
                    progress >= .999f ? 0xffbd78ff : 0xb87935bd);
                c.drawPath(partial, paint);
                paint.clearShadowLayer();
                paint.setShader(null);

                // Fine specular edge makes the purple face read as polished metal.
                c.save();
                c.translate(-dp(1.1f), -dp(1.4f));
                paint.setStrokeWidth(dp(1.7f));
                paint.setColor(0xdfffffff);
                c.drawPath(partial, paint);
                c.restore();
            }

            // Three alternating seam details establish the over/under interlock without breaking the beam.
            if (length > 0f) {
                drawInterlockSeam(c, length * .16f, length, progress >= .16f);
                drawInterlockSeam(c, length * .49f, length, progress >= .49f);
                drawInterlockSeam(c, length * .82f, length, progress >= .82f);
            }
            paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.FILL);
        }
    }'''
s = replace_method(s, "private final class PenroseProgressView extends View", penrose)

# The daily Penrose is the only daily-goal progress visualization.
stats_start = s.find("private void renderFocusStats()")
gauge_start = s.find("        android.widget.FrameLayout gauge=new android.widget.FrameLayout(this);", stats_start)
gauge_end_marker = "        content.addView(gauge,m(-1,dp(226),0,0,0,5));"
gauge_end = s.find(gauge_end_marker, gauge_start)
if stats_start < 0 or gauge_start < 0 or gauge_end < 0:
    raise RuntimeError("Could not locate Focus analytics gauge")
gauge_end += len(gauge_end_marker)
gauge_block = s[gauge_start:gauge_end]
if 'if(!"day".equals(period))' not in s[stats_start:gauge_start]:
    s = s[:gauge_start] + '        if(!"day".equals(period)){\n' + gauge_block + '\n        }\n' + s[gauge_end:]

# Monthly average uses only elapsed dates with recorded focus, and labels its basis.
old_avg = '''            int daysElapsed="week".equals(period)?Math.max(1,((now.get(Calendar.DAY_OF_WEEK)+5)%7)+1):Math.max(1,now.get(Calendar.DAY_OF_MONTH));
            TextView avg=txt("DAILY AVERAGE  ·  "+formatDuration(total/daysElapsed),11,0xffc7a6ef,true);avg.setGravity(Gravity.CENTER);
            content.addView(avg,m(-1,-2,0,0,0,10));'''
new_avg = '''            if("month".equals(period)){
                int recordedDays=0;Calendar scan=(Calendar)start.clone();
                while(scan.getTimeInMillis()<=now.getTimeInMillis()){
                    if(CadenceStore.focusTotalForDate(this,scan.getTimeInMillis())>0)recordedDays++;
                    scan.add(Calendar.DAY_OF_YEAR,1);
                }
                TextView avg=txt("DAILY AVERAGE  ·  "+formatDuration(total/Math.max(1,recordedDays))+"  ·  "+recordedDays+" RECORDED DAYS",10,0xffc7a6ef,true);
                avg.setGravity(Gravity.CENTER);content.addView(avg,m(-1,-2,0,0,0,10));
            }else{
                int elapsedDays=Math.max(1,((now.get(Calendar.DAY_OF_WEEK)+5)%7)+1);
                TextView avg=txt("DAILY AVERAGE  ·  "+formatDuration(total/elapsedDays)+"  ·  "+elapsedDays+" ELAPSED DAYS",10,0xffc7a6ef,true);
                avg.setGravity(Gravity.CENTER);content.addView(avg,m(-1,-2,0,0,0,10));
            }'''
if old_avg in s and new_avg not in s:
    s = s.replace(old_avg, new_avg, 1)
elif new_avg not in s:
    raise RuntimeError("Could not locate monthly average calculation")
# Replace the launcher mark with a dimensional metallic-purple Penrose loop.
icon = Path("app/src/main/res/drawable/ic_jee_mark.xml")
icon.write_text(r'''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#090611" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#160D24" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#2B1242" android:pathData="M56,14 L100,91 L20,91 Z"/>
    <path android:fillColor="#090611" android:pathData="M56,38 L39,68 L73,68 Z"/>
    <path android:fillColor="#391957" android:pathData="M52,10 L65,12 L101,78 L91,88 Z"/>
    <path android:fillColor="#35144F" android:pathData="M91,79 L101,88 L13,88 L13,76 Z"/>
    <path android:fillColor="#35144F" android:pathData="M13,78 L49,12 L62,17 L25,89 Z"/>
    <path android:fillColor="#090611" android:pathData="M47,16 L55,20 L46,37 L38,33 Z"/>
    <path android:fillColor="#090611" android:pathData="M79,69 L91,76 L78,83 L73,74 Z"/>
    <path android:fillColor="#090611" android:pathData="M16,75 L28,69 L35,77 L24,85 Z"/>
    <path android:fillColor="#8A42C7" android:pathData="M51,9 L63,11 L96,76 L83,82 Z"/>
    <path android:fillColor="#B875F1" android:pathData="M54,14 L59,14 L90,76 L84,78 Z"/>
    <path android:fillColor="#A65BE8" android:pathData="M83,70 L96,76 L24,76 L24,63 Z"/>
    <path android:fillColor="#E6C9FF" android:pathData="M85,72 L91,75 L29,75 L29,70 Z"/>
    <path android:fillColor="#7433B2" android:pathData="M12,76 L49,9 L62,15 L25,83 Z"/>
    <path android:fillColor="#D4A5FF" android:pathData="M18,73 L50,15 L55,18 L24,78 Z"/>
    <path android:fillColor="#F4E6FF" android:pathData="M53,10 L57,10 L91,74 L87,75 Z"/>
    <path android:fillColor="#F0DFFF" android:pathData="M28,71 L33,70 L29,77 L24,78 Z"/>
</vector>''')

# Use the actual approved glossy-purple Penrose artwork as the launcher bitmap.
import base64
launcher = Path("app/src/main/res/mipmap-xxxhdpi/cadence_launcher.jpg")
launcher.parent.mkdir(parents=True, exist_ok=True)
launcher_bytes = base64.b64decode(Path("tools/cadence_penrose_icon.jpg.b64").read_text().strip())
if not launcher_bytes.startswith(bytes([0xff, 0xd8, 0xff])):
    raise RuntimeError("Launcher artwork is not a valid JPEG")
launcher.write_bytes(launcher_bytes)

manifest = Path("app/src/main/AndroidManifest.xml")
m = manifest.read_text()
m = m.replace('android:icon="@drawable/ic_jee_mark"', 'android:icon="@mipmap/cadence_launcher"')
m = m.replace('android:roundIcon="@drawable/ic_jee_mark"', 'android:roundIcon="@mipmap/cadence_launcher"')
manifest.write_text(m)

# Ensure this repair is an installable update, not the previous 1.15 package.
gradle = Path("app/build.gradle")
g = gradle.read_text()
g, n1 = re.subn(r'versionCode\s+\d+', 'versionCode 18', g, count=1)
g, n2 = re.subn(r"versionName\s+'[^']+'", "versionName '1.16'", g, count=1)
if n1 != 1 or n2 != 1:
    raise RuntimeError("Could not update Cadence version")
gradle.write_text(g)

if "renderFocusStats();" not in s or "PathMeasure" not in s or "Three alternating seam details" not in s:
    raise RuntimeError("Penrose / focus analytics repair verification failed")
activity.write_text(s)

# This repair is intentionally executed after the legacy Penrose patch in the build workflow.
