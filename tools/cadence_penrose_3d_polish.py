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
        private void corner(android.graphics.Canvas c,float vx,float vy,float ux,float uy,float wx,float wy,float trim,float width,boolean violet){
            float un=(float)Math.hypot(ux,uy),wn=(float)Math.hypot(wx,wy);if(un<1||wn<1)return;
            ux/=un;uy/=un;wx/=wn;wy/=wn;
            float uh=width*.5f,wh=width*.5f;
            float anx=-uy*uh,any=ux*uh,wnx=-wy*wh,wny=wx*wh;
            float ax=vx+ux*trim,ay=vy+uy*trim,bx=vx+wx*trim,by=vy+wy*trim;
            android.graphics.Path front=poly(ax+anx,ay+any,ax-anx,ay-any,bx-wnx,by-wny,bx+wnx,by+wny);
            android.graphics.Path side=poly(ax-anx,ay-any,bx-wnx,by-wny,bx-wnx+dp(5),by-wny+dp(7),ax-anx+dp(5),ay-any+dp(7));
            paint.setStyle(android.graphics.Paint.Style.FILL);paint.setShader(null);paint.clearShadowLayer();
            paint.setColor(violet?0xff542078:0xff302c39);c.drawPath(side,paint);
            paint.setShader(new android.graphics.LinearGradient(vx-width,vy-width,vx+width,vy+width,
                violet?new int[]{0xfff4e4ff,0xffbd78f2,0xff7131b1}:new int[]{0xfff6f3fb,0xffb9b7c4,0xff747280},null,android.graphics.Shader.TileMode.CLAMP));
            if(violet)paint.setShadowLayer(dp(12),0,0,0xb58f43df);
            c.drawPath(front,paint);paint.clearShadowLayer();paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1.5f));paint.setColor(violet?0xfff4e4ff:0xfffaf8ff);
            c.drawLine(ax+anx*.7f,ay+any*.7f,bx+wnx*.7f,by+wny*.7f,paint);paint.setStyle(android.graphics.Paint.Style.FILL);
        }
        private void edge(android.graphics.Canvas c,float x1,float y1,float x2,float y2,float trim,float width,boolean violet,float fraction){
            float dx=x2-x1,dy=y2-y1,len=(float)Math.hypot(dx,dy);if(len<=trim+1)return;
            float sx=x1+dx*trim/len,sy=y1+dy*trim/len;
            face(c,sx,sy,x2,y2,width,false);
            float available=len-trim,covered=Math.max(0,Math.min(available,available*fraction));
            if(violet&&covered>0)face(c,sx,sy,sx+dx*covered/len,sy+dy*covered/len,width,true);
        }
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float w=getWidth(),h=getHeight(),cx=w*.5f,top=dp(18),bottom=h-dp(22),left=dp(28),right=w-dp(28),thick=dp(22),trim=dp(17);
            float ax=cx,ay=top,bx=right,by=bottom,dx=left,dy=bottom;
            float l0=(float)Math.hypot(bx-ax,by-ay)-trim,l1=bx-dx-trim,l2=(float)Math.hypot(ax-dx,ay-dy)-trim;
            float total=l0+l1+l2,done=total*progress;
            float p0=l0<=0?0:Math.min(1f,done/l0);done-=l0;
            float p1=l1<=0?0:Math.min(1f,Math.max(0,done)/l1);done-=l1;
            float p2=l2<=0?0:Math.min(1f,Math.max(0,done)/l2);
            // Each beam is continuous at its overpass and recessed at its underpass.
            // The cyclic over/under order creates the impossible Penrose-loop illusion.
            edge(c,ax,ay,bx,by,trim,thick,false,0);
            edge(c,bx,by,dx,dy,trim,thick,false,0);
            edge(c,dx,dy,ax,ay,trim,thick,false,0);
            // Three corner bridges alternate their occlusion order.
            corner(c,ax,ay,dx-ax,dy-ay,bx-ax,by-ay,trim,thick,false);
            corner(c,bx,by,ax-bx,ay-by,dx-bx,dy-by,trim,thick,false);
            corner(c,dx,dy,bx-dx,by-dy,ax-dx,ay-dy,trim,thick,false);
            // Purple replaces silver along the same loop in direct proportion to completion.
            edge(c,ax,ay,bx,by,trim,thick,true,p0);
            edge(c,bx,by,dx,dy,trim,thick,true,p1);
            edge(c,dx,dy,ax,ay,trim,thick,true,p2);
            if(progress>=l0/total)corner(c,bx,by,ax-bx,ay-by,dx-bx,dy-by,trim,thick,true);
            if(progress>=(l0+l1)/total)corner(c,dx,dy,bx-dx,by-dy,ax-dx,ay-dy,trim,thick,true);
            if(progress>=.999f)corner(c,ax,ay,dx-ax,dy-ay,bx-ax,by-ay,trim,thick,true);
            paint.setShader(null);paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1));
            paint.setColor(0x44ffffff);paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            c.drawLine(ax+dp(2),ay+dp(2),bx-dp(2),by-dp(2),paint);
            c.drawLine(bx-dp(2),by-dp(2),dx+dp(2),dy-dp(2),paint);
            c.drawLine(dx+dp(2),dy-dp(2),ax+dp(2),ay+dp(2),paint);
            paint.setColor(0x338f45d7);paint.setStrokeWidth(dp(2));paint.setShadowLayer(dp(15),0,0,0x448f45d7);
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
t,nc=re.subn(r'versionCode\s+\d+','versionCode 16',t,count=1)
t,nv=re.subn(r"versionName\s+'[^']+'","versionName '1.15'",t,count=1)
if nc!=1 or nv!=1: raise SystemExit("Could not bump Cadence version")
g.write_text(t)
if "private final class PenroseProgressView" not in s or "corner bridges alternate their occlusion order" not in s:
    raise SystemExit("3D Penrose geometry verification failed")
