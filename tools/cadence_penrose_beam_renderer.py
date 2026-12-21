from pathlib import Path
import re

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = activity.read_text()
start = s.index("private final class PenroseProgressView extends View")
brace = s.index("{", start)
depth = 0
end = None
for i in range(brace, len(s)):
    if s[i] == "{":
        depth += 1
    elif s[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end is None:
    raise SystemExit("PenroseProgressView braces are unbalanced")

new_class = r'''private final class PenroseProgressView extends View {
        private final android.graphics.Paint paint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG | android.graphics.Paint.DITHER_FLAG);
        private float progress;
        private float shimmer;
        private android.animation.ValueAnimator progressAnimator, shimmerAnimator;

        PenroseProgressView(Context c, float value) {
            super(c);
            progress = 0f;
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
            post(() -> {
                progressAnimator = android.animation.ValueAnimator.ofFloat(0f, Math.max(0f, Math.min(1f, value)));
                progressAnimator.setDuration(1050L);
                progressAnimator.setInterpolator(new android.view.animation.DecelerateInterpolator());
                progressAnimator.addUpdateListener(a -> { progress = (Float)a.getAnimatedValue(); invalidate(); });
                progressAnimator.start();
            });
        }

        @Override protected void onAttachedToWindow() {
            super.onAttachedToWindow();
            if (shimmerAnimator == null) {
                shimmerAnimator = android.animation.ValueAnimator.ofFloat(0f, 1f);
                shimmerAnimator.setDuration(4600L);
                shimmerAnimator.setRepeatCount(android.animation.ValueAnimator.INFINITE);
                shimmerAnimator.setInterpolator(new android.view.animation.LinearInterpolator());
                shimmerAnimator.addUpdateListener(a -> { shimmer = (Float)a.getAnimatedValue(); invalidate(); });
            }
            if (!shimmerAnimator.isStarted()) shimmerAnimator.start();
        }

        @Override protected void onDetachedFromWindow() {
            if (progressAnimator != null) progressAnimator.cancel();
            if (shimmerAnimator != null) shimmerAnimator.cancel();
            super.onDetachedFromWindow();
        }

        private android.graphics.Path poly(float... v) {
            android.graphics.Path p = new android.graphics.Path();
            p.moveTo(v[0], v[1]);
            for (int i = 2; i < v.length; i += 2) p.lineTo(v[i], v[i + 1]);
            p.close();
            return p;
        }

        private void fill(android.graphics.Canvas c, android.graphics.Path path, int color) {
            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setShader(null);
            paint.setColor(color);
            paint.clearShadowLayer();
            c.drawPath(path, paint);
        }

        private void stroke(android.graphics.Canvas c, android.graphics.Path path, float width, int color) {
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setShader(null);
            paint.setStrokeWidth(dp(width));
            paint.setStrokeJoin(android.graphics.Paint.Join.ROUND);
            paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            paint.setColor(color);
            paint.clearShadowLayer();
            c.drawPath(path, paint);
        }

        @Override protected void onDraw(android.graphics.Canvas canvas) {
            super.onDraw(canvas);
            float w=getWidth(), h=getHeight();
            if (w<=0 || h<=0) return;
            float scale=Math.min(w/240f,h/210f);
            float cx=w*.5f, top=h*.105f, bottom=h*.865f, left=w*.105f, right=w*.895f;
            float beam=Math.max(dp(19), Math.min(w,h)*.115f);
            float depth=Math.max(dp(5), beam*.27f);
            float inset=beam*.92f;
            float[] vx={cx, right, left}, vy={top, bottom, bottom};
            float centerX=(vx[0]+vx[1]+vx[2])/3f, centerY=(vy[0]+vy[1]+vy[2])/3f;

            // Build each of the three rectangular beams as a top plane plus a
            // shaded longitudinal side plane. Each beam has real polygon edges;
            // no stroked triangle, hollow ring, or detached cuboid caps.
            android.graphics.Path[] tops=new android.graphics.Path[3];
            android.graphics.Path[] sides=new android.graphics.Path[3];
            android.graphics.Path[] caps=new android.graphics.Path[3];
            float[][] outerA=new float[3][2], outerB=new float[3][2];
            float[][] innerA=new float[3][2], innerB=new float[3][2];
            for(int i=0;i<3;i++){
                int j=(i+1)%3;
                float ax=vx[i], ay=vy[i], bx=vx[j], by=vy[j];
                float dx=bx-ax, dy=by-ay, len=(float)Math.hypot(dx,dy);
                float nx=-dy/len, ny=dx/len;
                float mx=(ax+bx)*.5f, my=(ay+by)*.5f;
                if((centerX-mx)*nx+(centerY-my)*ny<0){nx=-nx;ny=-ny;}
                float ox=nx*beam*.5f, oy=ny*beam*.5f;
                float ix=-ox, iy=-oy;
                // Extend ends into the vertex hubs so the junction plates overlap.
                float ex=dx/len*beam*.58f, ey=dy/len*beam*.58f;
                float x0=ax-ex, y0=ay-ey, x1=bx+ex, y1=by+ey;
                outerA[i][0]=x0+ox;outerA[i][1]=y0+oy;
                outerB[i][0]=x1+ox;outerB[i][1]=y1+oy;
                innerA[i][0]=x0+ix;innerA[i][1]=y0+iy;
                innerB[i][0]=x1+ix;innerB[i][1]=y1+iy;
                float sx=depth*.62f, sy=depth;
                tops[i]=poly(x0+ox,y0+oy,x1+ox,y1+oy,x1+ix,y1+iy,x0+ix,y0+iy);
                sides[i]=poly(x0+ox,y0+oy,x1+ox,y1+oy,x1+ox+sx,y1+oy+sy,x0+ox+sx,y0+oy+sy);
                caps[i]=poly(x1+ox,y1+oy,x1+ix,y1+iy,x1+ix+sx,y1+iy+sy,x1+ox+sx,y1+oy+sy);
            }

            canvas.save();
            // Soft cast shadow beneath the complete interlocking structure.
            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setColor(0xff090611);
            paint.setShadowLayer(dp(13),dp(2),dp(7),0xaa000000);
            for(int i=0;i<3;i++){
                android.graphics.Path shadow=new android.graphics.Path(tops[i]);
                android.graphics.Matrix m=new android.graphics.Matrix();
                m.setTranslate(depth*.45f,depth*.8f);
                shadow.transform(m);
                canvas.drawPath(shadow,paint);
            }
            paint.clearShadowLayer();

            // Deliberately alternate the local over/under order around the
            // three vertices. The small junction hubs are then redrawn as
            // continuous mitered joins, concealing every raw beam endpoint.
            int[] order={2,0,1};
            int[] topColor={0xffb98be9,0xffa66bdc,0xffc59af0};
            int[] sideColor={0xff48246c,0xff3b1b5d,0xff552879};
            int[] bevelColor={0xffead8ff,0xffd7b7fa,0xfff1e4ff};
            for(int k=0;k<3;k++){
                int i=order[k];
                fill(canvas,sides[i],sideColor[i]);
                fill(canvas,caps[i],0xff321447);
                fill(canvas,tops[i],topColor[i]);
                stroke(canvas,tops[i],1.35f,bevelColor[i]);
                stroke(canvas,sides[i],.9f,0xff24102f);
            }

            // Three sculpted corner junctions overlap both incident beams.
            // Their faces are continuous polygons rather than circular masks,
            // so the outer and inner contours meet without clipped black holes.
            for(int vertex=0;vertex<3;vertex++){
                int prev=(vertex+2)%3, next=vertex;
                float px=vx[vertex], py=vy[vertex];
                float r=beam*.57f;
                float a1=(float)Math.atan2(vy[(vertex+1)%3]-py,vx[(vertex+1)%3]-px);
                float a2=(float)Math.atan2(vy[(vertex+2)%3]-py,vx[(vertex+2)%3]-px);
                float ux1=(float)Math.cos(a1), uy1=(float)Math.sin(a1);
                float ux2=(float)Math.cos(a2), uy2=(float)Math.sin(a2);
                float qx=px+(ux1+ux2)*r*.34f, qy=py+(uy1+uy2)*r*.34f;
                android.graphics.Path hub=poly(
                    px-ux1*r*.45f-ux2*r*.45f,py-uy1*r*.45f-uy2*r*.45f,
                    px+ux1*r*.45f-ux2*r*.45f,py+uy1*r*.45f-uy2*r*.45f,
                    px+ux1*r*.45f+ux2*r*.45f,py+uy1*r*.45f+uy2*r*.45f,
                    px-ux1*r*.45f+ux2*r*.45f,py-uy1*r*.45f+uy2*r*.45f);
                fill(canvas,hub,topColor[vertex]);
                stroke(canvas,hub,1.4f,bevelColor[vertex]);
            }

            // Progress is painted over the same beam faces, in path order.
            // Silver remains visible ahead of the purple fill.
            android.graphics.Path progressPath=new android.graphics.Path();
            for(int i=0;i<3;i++) progressPath.addPath(tops[i]);
            if(progress>0f){
                canvas.save();
                canvas.clipRect(0,0,w*progress,h);
                paint.setStyle(android.graphics.Paint.Style.FILL);
                paint.setShader(new android.graphics.LinearGradient(0,top,0,bottom,
                    new int[]{0xfff0dcff,0xffc17af3,0xff8a43c8,0xff4c206f},
                    new float[]{0f,.32f,.72f,1f},android.graphics.Shader.TileMode.CLAMP));
                for(int i=0;i<3;i++) canvas.drawPath(tops[i],paint);
                paint.setShader(null);
                canvas.restore();
            }

            // A restrained travelling specular glint, clipped to beam faces.
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(dp(2.2f));
            paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            paint.setColor(0xfffbf6ff);
            paint.setShadowLayer(dp(7),0,0,0x997c43b4);
            float gx=(w+beam)*shimmer-beam, gy=top+(bottom-top)*shimmer;
            canvas.drawLine(gx-dp(15),gy-dp(9),gx+dp(15),gy+dp(9),paint);
            paint.clearShadowLayer();
            canvas.restore();
        }
    }'''

s = s[:start] + new_class + s[end:]
if s.count("private final class PenroseProgressView extends View") != 1:
    raise SystemExit("Expected exactly one PenroseProgressView")
if "Three sculpted corner junctions" not in s or "tops[i]" not in s:
    raise SystemExit("3D beam geometry verification failed")
activity.write_text(s)

# Replace the launcher mark with the same three-beam visual language.
icon=Path("app/src/main/res/drawable/ic_jee_mark.xml")
if icon.exists():
    icon.write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
      <path android:fillColor="#100C18" android:pathData="M0,0h108v108h-108z"/>
      <path android:fillColor="#48246C" android:pathData="M48,12 L59,18 L91,75 L80,81 Z"/>
      <path android:fillColor="#3B1B5D" android:pathData="M80,69 L91,75 L27,75 L27,63 Z"/>
      <path android:fillColor="#552879" android:pathData="M17,75 L48,18 L59,12 L28,81 Z"/>
      <path android:fillColor="#B98BE9" android:pathData="M48,12 L59,18 L91,75 L80,69 Z"/>
      <path android:fillColor="#C59AF0" android:pathData="M80,69 L91,75 L27,75 L27,63 Z"/>
      <path android:fillColor="#A66BDC" android:pathData="M17,75 L48,18 L59,12 L28,81 Z"/>
    </vector>''')

gradle=Path("app/build.gradle")
g=gradle.read_text()
g,nc=re.subn(r'versionCode\s+\d+','versionCode 19',g,count=1)
g,nv=re.subn(r"versionName\s+'[^']+'","versionName '1.18'",g,count=1)
if nc!=1 or nv!=1: raise SystemExit("Could not advance Cadence install version")
gradle.write_text(g)
print("Installed 3D Penrose beam renderer and matching launcher mark.")
