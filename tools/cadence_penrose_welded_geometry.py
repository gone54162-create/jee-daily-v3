from pathlib import Path

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
source = activity.read_text()
class_start = source.find("private final class PenroseProgressView extends View")
signature = "        @Override protected void onDraw(android.graphics.Canvas c){"
start = source.find(signature, class_start)
if class_start < 0 or start < 0:
    raise SystemExit("PenroseProgressView renderer not found")
brace = source.find("{", start)
depth = 0
end = -1
for i in range(brace, len(source)):
    if source[i] == "{": depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end < 0:
    raise SystemExit("Unbalanced onDraw")

draw = r'''        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            final float w=getWidth(), h=getHeight();
            if(w<=0 || h<=0) return;

            // One continuous, welded front-face silhouette. Each edge rectangle
            // deliberately reaches the exact same vertex; Path.Op.UNION removes
            // internal seams and prevents three independently capped cuboids.
            final float ax=w*.5f, ay=dp(24), bx=w-dp(42), by=h-dp(30),
                        cx=dp(42), cy=h-dp(30), half=dp(17);
            final float[][] pts={{ax,ay,bx,by},{bx,by,cx,cy},{cx,cy,ax,ay}};

            android.graphics.Path whole=new android.graphics.Path();
            boolean first=true;
            for(float[] p:pts){
                float dx=p[2]-p[0],dy=p[3]-p[1],len=(float)Math.hypot(dx,dy);
                if(len<1) continue;
                float nx=-dy/len*half,ny=dx/len*half;
                android.graphics.Path r=quad(new float[]{p[0]+nx,p[1]+ny,p[2]+nx,p[3]+ny,
                    p[2]-nx,p[3]-ny,p[0]-nx,p[1]-ny});
                if(first){whole=r;first=false;}
                else if(!whole.op(r,android.graphics.Path.Op.UNION))
                    throw new IllegalStateException("Unable to weld Penrose beam faces");
            }

            c.save();
            // Extrusion is a single offset copy of the welded silhouette, not
            // three separate side strips. This gives every corner one shared edge.
            c.save();
            c.translate(dp(7),dp(8));
            paint.setShader(null); paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setColor(0xff241333); paint.setShadowLayer(dp(11),0,dp(4),0x995b2b88);
            c.drawPath(whole,paint);
            paint.clearShadowLayer();
            c.restore();

            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setShader(new android.graphics.LinearGradient(0,ay,0,by,
                new int[]{0xfff5efff,0xffc9c3d5,0xff8a8498},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawPath(whole,paint); paint.setShader(null);

            // A single continuous mitered arris reinforces the connected loop.
            android.graphics.Path spine=new android.graphics.Path();
            spine.moveTo(ax,ay); spine.lineTo(bx,by); spine.lineTo(cx,cy); spine.close();
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeWidth(dp(1.35f)); paint.setColor(0xfffaf7ff);
            c.drawPath(spine,paint);
            paint.setStrokeWidth(dp(1)); paint.setColor(0xff62566f);
            c.drawPath(spine,paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);

            // Progress is another welded union, clipped to the same beam width.
            float lens0=(float)Math.hypot(bx-ax,by-ay);
            float lens1=(float)Math.hypot(cx-bx,cy-by);
            float lens2=(float)Math.hypot(ax-cx,ay-cy);
            float total=lens0+lens1+lens2;
            float remain=total*Math.max(0f,Math.min(1f,progress));
            android.graphics.Path active=new android.graphics.Path();
            boolean activeFirst=true;
            for(int i=0;i<3;i++){
                float[] p=pts[i]; float dx=p[2]-p[0],dy=p[3]-p[1];
                float len=(float)Math.hypot(dx,dy);
                float used=Math.max(0f,Math.min(len,remain));
                remain-=used;
                if(used<=.01f) continue;
                float ux=dx/len,uy=dy/len,nx=-uy*half,ny=ux*half;
                android.graphics.Path r=quad(new float[]{p[0]+nx,p[1]+ny,p[0]+ux*used+nx,p[1]+uy*used+ny,
                    p[0]+ux*used-nx,p[1]+uy*used-ny,p[0]-nx,p[1]-ny});
                if(activeFirst){active=r;activeFirst=false;}
                else active.op(r,android.graphics.Path.Op.UNION);
            }
            if(!activeFirst){
                paint.setStyle(android.graphics.Paint.Style.FILL);
                paint.setShader(new android.graphics.LinearGradient(0,ay,0,by,
                    new int[]{0xfff0d9ff,0xffa75de4,0xff642c9d},null,android.graphics.Shader.TileMode.CLAMP));
                paint.setShadowLayer(dp(9),0,0,0x776f35ad);
                c.drawPath(active,paint); paint.clearShadowLayer(); paint.setShader(null);
            }

            // A moving silver glint follows the centerline around the entire loop.
            if(total>0){
                android.graphics.PathMeasure pm=new android.graphics.PathMeasure(spine,false);
                float head=lightPhase*total, span=Math.min(dp(42),total*.11f);
                paint.setStyle(android.graphics.Paint.Style.STROKE);
                paint.setStrokeWidth(dp(2.0f)); paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                paint.setColor(0xfffbfaff); paint.setShadowLayer(dp(7),0,0,0x99e5d0ff);
                android.graphics.Path streak=new android.graphics.Path();
                if(head+span<=total) pm.getSegment(head,head+span,streak,true);
                else {
                    pm.getSegment(head,total,streak,true);
                    pm.getSegment(0,head+span-total,streak,true);
                }
                c.drawPath(streak,paint); paint.clearShadowLayer();
            }
            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setShader(null);
            c.restore();
        }'''
source = source[:start] + draw + source[end:]
activity.write_text(source)

# Advance the Android install version so this repair can be installed over prior builds.
import re
gradle = Path("app/build.gradle")
g = gradle.read_text()
g, c = re.subn(r'versionCode\\s+\\d+', 'versionCode 17', g, count=1)
g, v = re.subn(r"versionName\\s+'[^']+'", "versionName '1.16'", g, count=1)
if c != 1 or v != 1:
    raise SystemExit("Could not advance Cadence install version")
gradle.write_text(g)
print("Replaced independent beam/cap rendering with a welded Path.Op.UNION silhouette, shared extrusion and matching progress geometry.")
