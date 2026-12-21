from pathlib import Path
import re

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()
start = s.index("    private void renderDailyFocusProgress(){")
end = s.index("\n    private void progressPageHeader(", start)
new = r'''    private void renderDailyFocusProgress(){
        CadenceStore.ensureDailyGoalSnapshot(this);
        long done=CadenceStore.currentFocusMs(this),goal=CadenceStore.dailyGoalMinutes(this)*60000L;
        float fraction=goal<=0?0f:Math.max(0f,Math.min(1f,done/(float)goal));
        LinearLayout section=new LinearLayout(this);
        section.setOrientation(LinearLayout.VERTICAL);
        section.setGravity(Gravity.CENTER_HORIZONTAL);
        section.setPadding(0,dp(8),0,dp(13));
        TextView heading=txt("DAILY FOCUS",10,0xffd9c5f2,true);
        heading.setLetterSpacing(.18f);heading.setGravity(Gravity.CENTER);
        section.addView(heading,m(-1,-2,0,0,0,0));
        android.widget.FrameLayout emblem=new android.widget.FrameLayout(this);
        emblem.setClipChildren(false);emblem.setClipToPadding(false);
        emblem.addView(new PenroseProgressView(this,fraction),new android.widget.FrameLayout.LayoutParams(-1,-1));
        LinearLayout inside=new LinearLayout(this);
        inside.setOrientation(LinearLayout.VERTICAL);inside.setGravity(Gravity.CENTER);
        TextView amount=txt(formatDuration(done),18,WHITE,true);amount.setGravity(Gravity.CENTER);
        TextView target=txt("of "+formatDuration(goal),10,0xffd1c5df,false);target.setGravity(Gravity.CENTER);
        TextView percent=txt(Math.round(done*100.0/Math.max(1L,goal))+"%",12,0xffe0c2ff,true);percent.setGravity(Gravity.CENTER);
        inside.addView(amount);inside.addView(target,m(-1,-2,0,2,0,0));inside.addView(percent,m(-1,-2,0,4,0,0));
        emblem.addView(inside,new android.widget.FrameLayout.LayoutParams(dp(112),dp(76),Gravity.CENTER));
        section.addView(emblem,new LinearLayout.LayoutParams(dp(260),dp(218)));
        TextView hint=txt("Tap the Penrose for your daily report",9,MUTED,false);hint.setGravity(Gravity.CENTER);
        section.addView(hint,m(-1,-2,0,0,0,0));
        section.setOnClickListener(v->show("focus_progress_daily"));
        content.addView(section,m(-1,-2,0,0,0,14));
    }

    private final class PenroseProgressView extends View {
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final float progress;
        PenroseProgressView(Context c,float f){super(c);progress=Math.max(0f,Math.min(1f,f));setLayerType(View.LAYER_TYPE_SOFTWARE,null);setBackgroundColor(Color.TRANSPARENT);}
        private android.graphics.Path poly(float... v){
            android.graphics.Path q=new android.graphics.Path();q.moveTo(v[0],v[1]);
            for(int i=2;i<v.length;i+=2)q.lineTo(v[i],v[i+1]);q.close();return q;
        }
        private void face(android.graphics.Canvas c,float x1,float y1,float x2,float y2,float width,boolean violet){
            float dx=x2-x1,dy=y2-y1,len=(float)Math.hypot(dx,dy);if(len<1)return;
            float nx=-dy/len*width*.5f,ny=dx/len*width*.5f;
            float ex=dp(5),ey=dp(7);
            android.graphics.Path front=poly(x1+nx,y1+ny,x2+nx,y2+ny,x2-nx,y2-ny,x1-nx,y1-ny);
            android.graphics.Path side=poly(x1-nx,y1-ny,x2-nx,y2-ny,x2-nx+ex,y2-ny+ey,x1-nx+ex,y1-ny+ey);
            paint.setStyle(android.graphics.Paint.Style.FILL);paint.setShader(null);paint.setColor(violet?0xff55227f:0xff363341);paint.clearShadowLayer();c.drawPath(side,paint);
            paint.setColor(violet?0xff8d42d4:0xff858391);c.drawPath(front,paint);
            paint.setShader(new android.graphics.LinearGradient(0,Math.min(y1,y2)-width,0,Math.max(y1,y2)+width,
                violet?new int[]{0xfff1d9ff,0xffbd76f3,0xff7130b4}:new int[]{0xfff4f1fa,0xffb8b6c3,0xff777583},null,android.graphics.Shader.TileMode.CLAMP));
            if(violet)paint.setShadowLayer(dp(13),0,0,0xc58e39e8);else paint.clearShadowLayer();
            c.drawPath(front,paint);paint.clearShadowLayer();paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1.5f));paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            paint.setColor(violet?0xfff0d7ff:0xfffaf8ff);c.drawLine(x1+nx*.72f,y1+ny*.72f,x2+nx*.72f,y2+ny*.72f,paint);
            paint.setColor(violet?0xff7130a8:0xff656372);paint.setStrokeWidth(dp(1));c.drawLine(x1-nx*.78f,y1-ny*.78f,x2-nx*.78f,y2-ny*.78f,paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);
        }
        private void partialFace(android.graphics.Canvas c,float x1,float y1,float x2,float y2,float width,float f){
            if(f<=0)return;f=Math.min(1f,f);face(c,x1,y1,x1+(x2-x1)*f,y1+(y2-y1)*f,width,true);
        }
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float w=getWidth(),h=getHeight(),cx=w*.5f,top=dp(18),bottom=h-dp(22),left=dp(28),right=w-dp(28),thick=dp(21);
            float ax=cx,ay=top,bx=right,by=bottom,dx=left,dy=bottom;
            float l1=(float)Math.hypot(bx-ax,by-ay),l2=bx-dx,l3=(float)Math.hypot(ax-dx,ay-dy),total=l1+l2+l3,remaining=total*progress;
            // Three solid rectangular prisms, layered to suggest an impossible continuous loop.
            // Sidewalls are offset first; bright front faces and bevel glints sit above them.
            face(c,ax,ay,bx,by,thick,false);
            face(c,bx,by,dx,dy,thick,false);
            face(c,dx,dy,ax,ay,thick,false);
            // Repaint the three interlocks with alternating occlusion seams and bevelled bridge caps.
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setShader(null);paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);paint.setStrokeWidth(thick+dp(2));paint.setColor(0xff21182d);
            c.drawLine(ax+dp(4),ay+dp(7),ax-dp(4),ay-dp(7),paint);
            c.drawLine(bx-dp(8),by-dp(1),bx+dp(8),by+dp(1),paint);
            c.drawLine(dx+dp(4),dy-dp(7),dx-dp(4),dy+dp(7),paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);
            face(c,ax,ay,bx,by,thick,false);face(c,bx,by,dx,dy,thick,false);face(c,dx,dy,ax,ay,thick,false);
            // Violet replaces silver continuously around the same beam, proportional to the daily goal.
            float r=remaining;
            float f1=l1<=0?0:Math.min(1f,r/l1);partialFace(c,ax,ay,bx,by,thick,f1);r-=l1;
            float f2=l2<=0?0:Math.min(1f,Math.max(0,r)/l2);partialFace(c,bx,by,dx,dy,thick,f2);r-=l2;
            float f3=l3<=0?0:Math.min(1f,Math.max(0,r)/l3);partialFace(c,dx,dy,ax,ay,thick,f3);
            // Polished corner hardware and luminous violet reflections.
            float[] xs={ax,bx,dx},ys={ay,by,dy};
            for(int i=0;i<3;i++){
                paint.setShader(new android.graphics.RadialGradient(xs[i],ys[i],dp(17),new int[]{0xfff7eaff,0xffbd7bfa,0x008e42d8},null,android.graphics.Shader.TileMode.CLAMP));
                paint.setStyle(android.graphics.Paint.Style.FILL);c.drawCircle(xs[i],ys[i],dp(8),paint);
            }
            paint.setShader(null);
            // Subtle ambient violet bloom behind the entire geometry, without a card or square.
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1));paint.setColor(0x228f45d7);paint.setShadowLayer(dp(18),0,0,0x338d42d8);
            c.drawPath(poly(ax,ay,bx,by,dx,dy),paint);paint.clearShadowLayer();paint.setStyle(android.graphics.Paint.Style.FILL);
        }
    }
'''
s=s[:start]+new+s[end:]
p.write_text(s)

# App mark: dark aubergine atmosphere with three-dimensional purple beam faces and bevels.
icon=Path("app/src/main/res/drawable/ic_jee_mark.xml")
icon.write_text(r'''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#100B19" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#21132F" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#08060D" android:pathData="M0,0h108v108h-108z"/>
    <!-- Extruded side faces -->
    <path android:fillColor="#351B4D" android:pathData="M49,13 L60,13 L94,78 L86,86 Z"/>
    <path android:fillColor="#351B4D" android:pathData="M86,77 L94,85 L15,85 L15,76 Z"/>
    <path android:fillColor="#351B4D" android:pathData="M14,78 L48,13 L58,18 L23,86 Z"/>
    <!-- Broad polished front faces -->
    <path android:fillColor="#8B43C8" android:pathData="M49,9 L60,9 L91,75 L80,81 Z"/>
    <path android:fillColor="#D9B4FF" android:pathData="M52,13 L57,12 L87,74 L82,76 Z"/>
    <path android:fillColor="#A65BE8" android:pathData="M80,70 L91,75 L22,75 L22,64 Z"/>
    <path android:fillColor="#E3C9FF" android:pathData="M82,72 L87,75 L25,75 L25,70 Z"/>
    <path android:fillColor="#7433B2" android:pathData="M13,75 L48,9 L59,15 L24,81 Z"/>
    <path android:fillColor="#C48BFA" android:pathData="M18,72 L49,14 L53,17 L22,75 Z"/>
    <!-- Dark interlock cuts and bright bevel accents -->
    <path android:fillColor="#100B19" android:pathData="M46,16 L52,19 L45,32 L39,29 Z"/>
    <path android:fillColor="#E8D5FF" android:pathData="M52,11 L55,10 L87,73 L84,74 Z"/>
    <path android:fillColor="#F0DFFF" android:pathData="M26,72 L31,72 L29,76 L24,76 Z"/>
</vector>''')

g=Path("app/build.gradle")
t=g.read_text()
t,nc=re.subn(r'versionCode\s+\d+','versionCode 15',t,count=1)
t,nv=re.subn(r"versionName\s+'[^']+'","versionName '1.14'",t,count=1)
if nc!=1 or nv!=1: raise SystemExit("Could not bump Cadence version")
g.write_text(t)
if "private final class PenroseProgressView" not in s or "partialFace(c,bx,by,dx,dy" not in s:
    raise SystemExit("3D Penrose geometry verification failed")
