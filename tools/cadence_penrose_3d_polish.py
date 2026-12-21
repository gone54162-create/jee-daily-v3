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
        TextView heading=txt("DAILY FOCUS",10,0xffcfc1df,true);
        heading.setLetterSpacing(.16f);
        heading.setGravity(Gravity.CENTER);
        section.addView(heading,m(-1,-2,0,0,0,0));
        android.widget.FrameLayout emblem=new android.widget.FrameLayout(this);
        emblem.setClipChildren(false);emblem.setClipToPadding(false);
        emblem.addView(new PenroseProgressView(this,fraction),new android.widget.FrameLayout.LayoutParams(-1,-1));
        LinearLayout inside=new LinearLayout(this);
        inside.setOrientation(LinearLayout.VERTICAL);
        inside.setGravity(Gravity.CENTER);
        TextView amount=txt(formatDuration(done),18,WHITE,true);amount.setGravity(Gravity.CENTER);
        TextView target=txt("of "+formatDuration(goal),10,0xffc9bfd3,false);target.setGravity(Gravity.CENTER);
        TextView percent=txt(Math.round(done*100.0/Math.max(1L,goal))+"%",12,0xffdfc3ff,true);percent.setGravity(Gravity.CENTER);
        inside.addView(amount);inside.addView(target,m(-1,-2,0,2,0,0));inside.addView(percent,m(-1,-2,0,4,0,0));
        emblem.addView(inside,new android.widget.FrameLayout.LayoutParams(dp(112),dp(76),Gravity.CENTER));
        section.addView(emblem,new LinearLayout.LayoutParams(dp(246),dp(204)));
        TextView hint=txt("Tap the Penrose for your daily report",9,MUTED,false);
        hint.setGravity(Gravity.CENTER);
        section.addView(hint,m(-1,-2,0,0,0,0));
        section.setOnClickListener(v->show("focus_progress_daily"));
        content.addView(section,m(-1,-2,0,0,0,14));
    }

    private final class PenroseProgressView extends View {
        private final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.Path whole=new android.graphics.Path();
        private final android.graphics.Path lit=new android.graphics.Path();
        private final float progress;
        PenroseProgressView(Context c,float f){super(c);progress=Math.max(0f,Math.min(1f,f));setLayerType(View.LAYER_TYPE_SOFTWARE,null);setBackgroundColor(Color.TRANSPARENT);}
        private void line(android.graphics.Canvas c,float x1,float y1,float x2,float y2,int color,float width){
            p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeCap(android.graphics.Paint.Cap.ROUND);p.setStrokeJoin(android.graphics.Paint.Join.ROUND);
            p.setColor(color);p.setStrokeWidth(width);p.clearShadowLayer();c.drawLine(x1,y1,x2,y2,p);
        }
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float w=getWidth(),h=getHeight(),cx=w*.5f,top=dp(15),bottom=h-dp(15),left=dp(27),right=w-dp(27),beam=dp(19);
            float ax=cx,ay=top,bx=right,by=bottom,dx=left,dy=bottom;
            whole.reset();whole.moveTo(ax,ay);whole.lineTo(bx,by);whole.lineTo(dx,dy);whole.close();
            // Dark extrusion and metallic sidewall.
            line(c,ax,ay,bx,by,0xff100b19,beam+dp(9));
            line(c,bx,by,dx,dy,0xff100b19,beam+dp(9));
            line(c,dx,dy,ax,ay,0xff100b19,beam+dp(9));
            line(c,ax,ay,bx,by,0xff514b5d,beam+dp(5));
            line(c,bx,by,dx,dy,0xff514b5d,beam+dp(5));
            line(c,dx,dy,ax,ay,0xff514b5d,beam+dp(5));
            // Brushed silver front faces with a cool reflective edge.
            p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeCap(android.graphics.Paint.Cap.BUTT);p.setStrokeJoin(android.graphics.Paint.Join.BEVEL);p.setStrokeWidth(beam);
            p.setShader(new android.graphics.LinearGradient(0,top,0,bottom,new int[]{0xfff2f0f7,0xffaeb0bd,0xff777987},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawPath(whole,p);p.setShader(null);
            line(c,ax,ay,bx,by,0x99ffffff,dp(2));
            line(c,bx,by,dx,dy,0x55ffffff,dp(2));
            line(c,dx,dy,ax,ay,0x99ffffff,dp(2));
            // The alternating dark seams create the Penrose over/under junction illusion.
            p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeCap(android.graphics.Paint.Cap.BUTT);p.setStrokeWidth(dp(3));p.setColor(0xff17121f);
            c.drawLine(ax+dp(5),ay+dp(9),ax-dp(5),ay-dp(9),p);
            c.drawLine(bx-dp(10),by-dp(2),bx+dp(10),by+dp(2),p);
            c.drawLine(dx+dp(5),dy-dp(9),dx-dp(5),dy+dp(9),p);
            // Progress replaces the silver face along the beam, with violet glow and a polished highlight.
            android.graphics.PathMeasure measure=new android.graphics.PathMeasure(whole,false);
            measure.getSegment(0,measure.getLength()*progress,lit,true);
            if(progress>0f){
                p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeCap(android.graphics.Paint.Cap.BUTT);p.setStrokeJoin(android.graphics.Paint.Join.BEVEL);p.setStrokeWidth(beam-dp(2));
                p.setColor(0xff8c43d8);p.setShadowLayer(dp(13),0,0,0xcc9b50ff);c.drawPath(lit,p);p.clearShadowLayer();
                p.setShader(new android.graphics.LinearGradient(0,top,0,bottom,new int[]{0xfff0d9ff,0xffc17cff,0xff8735d0},null,android.graphics.Shader.TileMode.CLAMP));
                p.setStrokeWidth(beam-dp(5));c.drawPath(lit,p);p.setShader(null);
                p.setColor(0x99ffffff);p.setStrokeWidth(dp(1.5f));c.drawPath(lit,p);
            }
            // Small bevel glints at the three machined corners.
            p.setStyle(android.graphics.Paint.Style.FILL);p.setShader(new android.graphics.RadialGradient(ax,ay,dp(13),new int[]{0xfff8efff,0xffb77af2,0x008b42d8},null,android.graphics.Shader.TileMode.CLAMP));c.drawCircle(ax,ay,dp(7),p);
            p.setShader(new android.graphics.RadialGradient(bx,by,dp(13),new int[]{0xffe7d6ff,0xff9860d8,0x008b42d8},null,android.graphics.Shader.TileMode.CLAMP));c.drawCircle(bx,by,dp(7),p);
            p.setShader(new android.graphics.RadialGradient(dx,dy,dp(13),new int[]{0xffe7d6ff,0xff9860d8,0x008b42d8},null,android.graphics.Shader.TileMode.CLAMP));c.drawCircle(dx,dy,dp(7),p);p.setShader(null);
        }
    }
'''
s=s[:start]+new+s[end:]
p.write_text(s)

# Transparent launcher mark: metallic bevels and violet reflective faces; no square backing.
icon=Path("app/src/main/res/drawable/ic_jee_mark.xml")
icon.write_text(r'''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#00000000" android:strokeColor="#21172E" android:strokeWidth="15"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M54,12 L91,82 L17,82 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#777181" android:strokeWidth="12"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M54,12 L91,82 L17,82 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#C7C4D0" android:strokeWidth="8"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M54,12 L91,82 L17,82 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#8E43D5" android:strokeWidth="8"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M54,12 L91,82"/>
    <path android:fillColor="#00000000" android:strokeColor="#C18AFF" android:strokeWidth="3"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M54,12 L91,82"/>
    <path android:fillColor="#00000000" android:strokeColor="#9C5BE0" android:strokeWidth="8"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M91,82 L17,82"/>
    <path android:fillColor="#00000000" android:strokeColor="#D2A9FF" android:strokeWidth="3"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M91,82 L17,82"/>
    <path android:fillColor="#00000000" android:strokeColor="#8E43D5" android:strokeWidth="8"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M17,82 L54,12"/>
    <path android:fillColor="#00000000" android:strokeColor="#C18AFF" android:strokeWidth="3"
        android:strokeLineCap="butt" android:strokeLineJoin="bevel"
        android:pathData="M17,82 L54,12"/>
</vector>''')

# Ensure the new source is the installed release.
g=Path("app/build.gradle")
t=g.read_text()
t,n=re.subn(r'versionCode\s+\d+','versionCode 14',t,count=1)
t2,m=re.subn(r"versionName\s+'[^']+'","versionName '1.13'",t,count=1)
if n!=1 or m!=1: raise SystemExit("Could not bump Cadence version to 1.13")
g.write_text(t2)
if "private final class PenroseProgressView" not in s or "Tap the Penrose for your daily report" not in s:
    raise SystemExit("3D Penrose UI verification failed")
''