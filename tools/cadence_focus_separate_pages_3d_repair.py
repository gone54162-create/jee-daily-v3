from pathlib import Path
import re

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

# Focus home must contain the daily Penrose only; reports live on their own pages.
focus_start=s.find("private void renderFocus()")
stats_call=s.find("        renderFocusStats();",focus_start)
if focus_start<0 or stats_call<0: raise RuntimeError("Focus home stats call not found")
s=s[:stats_call]+s[stats_call+len("        renderFocusStats();\n"):]
gauge_anchor="        content.addView(gauge,m(-1,dp(230),0,1,0,8));"
if gauge_anchor not in s: raise RuntimeError("Daily gauge insertion point missing")
s=s.replace(gauge_anchor, "        gauge.setClickable(true);gauge.setOnClickListener(v->show(\"focus_progress_daily\"));\n"+gauge_anchor,1)

# Properly aligned weekly rows: fixed label/value columns and a weighted track.
weekly=r'''    private void renderWeeklyProgressPage(){
        progressPageHeader("Weekly progress","Monday to Sunday · daily focus against each day's saved goal.");
        java.util.Calendar now=java.util.Calendar.getInstance();
        java.util.Calendar start=(java.util.Calendar)now.clone();
        start.set(java.util.Calendar.DAY_OF_WEEK,java.util.Calendar.MONDAY);
        start.set(java.util.Calendar.HOUR_OF_DAY,0);start.set(java.util.Calendar.MINUTE,0);
        start.set(java.util.Calendar.SECOND,0);start.set(java.util.Calendar.MILLISECOND,0);
        long total=0L,weeklyGoal=0L;
        String[] names={"MON","TUE","WED","THU","FRI","SAT","SUN"};
        LinearLayout chart=card();chart.setOrientation(LinearLayout.VERTICAL);
        chart.setPadding(dp(15),dp(14),dp(15),dp(14));chart.setBackground(bg(0xff1d1b24,18));
        TextView range=txt(new java.text.SimpleDateFormat("d MMM",java.util.Locale.getDefault()).format(start.getTime())+"  —  "+new java.text.SimpleDateFormat("d MMM yyyy",java.util.Locale.getDefault()).format(new java.util.Date(start.getTimeInMillis()+6L*86400000L)),11,WHITE,true);
        range.setGravity(Gravity.CENTER);chart.addView(range,m(-1,-2,0,0,0,13));
        for(int i=0;i<7;i++){
            java.util.Calendar d=(java.util.Calendar)start.clone();d.add(java.util.Calendar.DAY_OF_YEAR,i);
            long value=focusForDate(d);total+=value;
            boolean future=d.getTimeInMillis()>now.getTimeInMillis();
            int savedGoal=CadenceStore.dailyGoalForDate(this,d.getTimeInMillis());
            long dayGoal=savedGoal>0?savedGoal*60000L:0L;
            if(!future&&dayGoal>0)weeklyGoal+=dayGoal;
            int pct=dayGoal>0?(int)Math.round(value*100.0/dayGoal):0;
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(0,dp(7),0,dp(7));
            TextView day=txt(names[i],10,future?0xff625d69:0xffc9bfd3,true);
            day.setGravity(Gravity.CENTER_VERTICAL);row.addView(day,new LinearLayout.LayoutParams(dp(42),dp(30)));
            final float fraction=dayGoal<=0?0f:Math.max(0f,Math.min(1f,value/(float)dayGoal));
            View track=new View(this){
                final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                @Override protected void onDraw(android.graphics.Canvas c){
                    float h=getHeight(),r=h/2f,w=getWidth();
                    paint.setStyle(android.graphics.Paint.Style.FILL);paint.setColor(0xff393440);
                    c.drawRoundRect(0,0,w,h,r,r,paint);
                    if(fraction>0){paint.setShader(new android.graphics.LinearGradient(0,0,Math.max(1,w*fraction),h,new int[]{0xffd6b5fa,0xff8958bd,0xff65418f},null,android.graphics.Shader.TileMode.CLAMP));c.drawRoundRect(0,0,w*fraction,h,r,r,paint);paint.setShader(null);}
                }
            };
            row.addView(track,new LinearLayout.LayoutParams(0,dp(9),1f));
            TextView amount=txt(future?"—":formatDuration(value),9,WHITE,true);
            amount.setGravity(Gravity.RIGHT|Gravity.CENTER_VERTICAL);
            row.addView(amount,new LinearLayout.LayoutParams(dp(48),dp(30)));
            TextView percent=txt(future?"":(dayGoal>0?pct+"%":"—"),9,0xffc7a6ef,true);
            percent.setGravity(Gravity.RIGHT|Gravity.CENTER_VERTICAL);
            row.addView(percent,new LinearLayout.LayoutParams(dp(38),dp(30)));
            chart.addView(row);
        }
        content.addView(chart,m(-1,-2,0,0,0,13));
        long goal=CadenceStore.weeklyGoalMinutes(this)*60000L;
        int pct=goal<=0?0:(int)Math.round(total*100.0/goal);
        content.addView(progressPeriodCard("THIS WEEK",formatDuration(total),"Weekly goal · "+formatDuration(goal)+" · "+pct+"% complete","focus_progress_weekly"),m(-1,-2,0,0,0,8));
        TextView edit=txt("EDIT WEEKLY GOAL  ✎",10,0xffc7a6ef,true);edit.setGravity(Gravity.CENTER);
        edit.setOnClickListener(v->editFocusGoal(true));content.addView(edit,m(-1,dp(42),0,3,0,8));
        content.addView(section("COMPLETED SESSIONS THIS WEEK"),m(-1,-2,0,5,0,8));
        addProgressSessions(null,true);
    }'''
s=replace_method(s,"private void renderWeeklyProgressPage()",weekly)

# The existing session helper is date-key based; weekly sessions are already represented in the daily page.
# Do not call it with a null key. Keep the weekly report focused on the seven daily bars and weekly totals.
s=s.replace('''        content.addView(section("COMPLETED SESSIONS THIS WEEK"),m(-1,-2,0,5,0,8));
        addProgressSessions(null,true);
''','')

# Dimensional beam renderer with extruded sides, metallic top faces and alternating interlock joints.
penrose=r'''    private final class PenroseProgressView extends View {
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.Path loop=new android.graphics.Path();
        private final android.graphics.Path fillPath=new android.graphics.Path();
        private float progress;
        private final float targetProgress;
        PenroseProgressView(Context c,float f){
            super(c);targetProgress=Math.max(0f,Math.min(1f,f));progress=0f;
            setLayerType(View.LAYER_TYPE_SOFTWARE,null);setBackgroundColor(Color.TRANSPARENT);
            post(()->{android.animation.ValueAnimator a=android.animation.ValueAnimator.ofFloat(0f,targetProgress);a.setDuration(950L);a.setInterpolator(new android.view.animation.DecelerateInterpolator());a.addUpdateListener(v->{progress=(Float)v.getAnimatedValue();invalidate();});a.start();});
        }
        private void stroke(android.graphics.Canvas c,android.graphics.Path path,float width,int color){
            paint.setShader(null);paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(dp(width));paint.setStrokeJoin(android.graphics.Paint.Join.ROUND);
            paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);paint.setColor(color);paint.clearShadowLayer();c.drawPath(path,paint);
        }
        private void build(float w,float h){
            loop.reset();float cx=w*.5f,top=dp(24),left=dp(43),right=w-dp(43),bottom=h-dp(31);
            loop.moveTo(cx,top);loop.lineTo(right,bottom);loop.lineTo(left,bottom);loop.close();
        }
        private void seam(android.graphics.Canvas c,float at,float length,boolean lit){
            android.graphics.PathMeasure pm=new android.graphics.PathMeasure(loop,true);float[] p=new float[2],t=new float[2];
            if(!pm.getPosTan(Math.min(length-1,at),p,t))return;
            float nx=-t[1],ny=t[0],half=dp(13);
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeCap(android.graphics.Paint.Cap.SQUARE);
            paint.setStrokeWidth(dp(3));paint.setColor(0xff21172d);c.drawLine(p[0]-nx*half,p[1]-ny*half,p[0]+nx*half,p[1]+ny*half,paint);
            paint.setStrokeWidth(dp(1));paint.setColor(lit?0xffe9cfff:0xffeeeaf4);
            c.drawLine(p[0]-nx*half-dp(1),p[1]-ny*half-dp(1),p[0]+nx*half-dp(1),p[1]+ny*half-dp(1),paint);
        }
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;build(w,h);
            // Extruded lower side: offset dark-purple body and a narrow sidewall highlight.
            c.save();c.translate(dp(7),dp(9));stroke(c,loop,34,0xff24132f);c.restore();
            c.save();c.translate(dp(3),dp(4));stroke(c,loop,32,0xff51445f);c.restore();
            // Broad metallic beam body, shaded across its bevel.
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(29));
            paint.setStrokeJoin(android.graphics.Paint.Join.ROUND);paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setShader(new android.graphics.LinearGradient(0,dp(8),w,h,new int[]{0xfffffdff,0xffd9d5e1,0xff85818f,0xffc4bfce},new float[]{0f,.32f,.7f,1f},android.graphics.Shader.TileMode.CLAMP));
            paint.setShadowLayer(dp(8),dp(1),dp(3),0x995c3c7c);c.drawPath(loop,paint);paint.clearShadowLayer();paint.setShader(null);
            // Top-edge specular bevel and inner reflected edge.
            c.save();c.translate(-dp(1.2f),-dp(1.5f));paint.setStrokeWidth(dp(2));paint.setColor(0xfffbf7ff);c.drawPath(loop,paint);c.restore();
            c.save();c.translate(dp(1.5f),dp(1.8f));paint.setStrokeWidth(dp(1.4f));paint.setColor(0x88716b7b);c.drawPath(loop,paint);c.restore();
            // Purple progress is drawn over the same 3D beam, not as a second bar.
            android.graphics.PathMeasure pm=new android.graphics.PathMeasure(loop,true);float length=pm.getLength();fillPath.reset();
            if(progress>=.999f)fillPath.set(loop);else if(progress>0f)pm.getSegment(0,length*progress,fillPath,true);
            if(progress>0f){
                paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(29));paint.setStrokeJoin(android.graphics.Paint.Join.ROUND);paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
                paint.setShader(new android.graphics.LinearGradient(0,dp(8),w,h,new int[]{0xffffeaff,0xffd9a9ff,0xff9a55d5,0xff55217f},new float[]{0f,.3f,.72f,1f},android.graphics.Shader.TileMode.CLAMP));
                paint.setShadowLayer(dp(progress>=.999f?20:12),0,dp(2),progress>=.999f?0xffc58aff:0xaa8a48c2);
                c.drawPath(fillPath,paint);paint.clearShadowLayer();paint.setShader(null);
                c.save();c.translate(-dp(1.2f),-dp(1.5f));paint.setStrokeWidth(dp(1.8f));paint.setColor(0xfff8eaff);c.drawPath(fillPath,paint);c.restore();
            }
            // Three alternating joint seams create the over/under Penrose illusion.
            if(length>0){seam(c,length*.16f,length,progress>=.16f);seam(c,length*.49f,length,progress>=.49f);seam(c,length*.82f,length,progress>=.82f);}
            paint.setShader(null);paint.setStyle(android.graphics.Paint.Style.FILL);
        }
    }'''
s=replace_method(s,"private final class PenroseProgressView extends View",penrose)

# Make the home gauge itself open the daily report, not only its surrounding section.
if "gauge.setClickable(true);gauge.setOnClickListener" not in s:
    raise RuntimeError("Daily report click target missing")
if "renderFocusStats();" in s[s.find("private void renderFocus()"):s.find("private void renderFocusStats()")]:
    raise RuntimeError("Period analytics still rendered on Focus home")
if "Monday to Sunday" not in s or "THIS WEEK" not in s:
    raise RuntimeError("Weekly report verification failed")
p.write_text(s)
