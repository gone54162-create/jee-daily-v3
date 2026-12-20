from pathlib import Path
root=Path('app/src/main/java/com/jeedaily/v3')
(root/'CadenceGlassBackground.java').write_text("""package com.jeedaily.v3;
import android.animation.ValueAnimator;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.graphics.Color;
final class CadenceGlassBackground extends Drawable {
 private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
 private final ValueAnimator motion; private float phase=.18f;
 CadenceGlassBackground(){motion=ValueAnimator.ofFloat(0f,1f);motion.setDuration(18000L);motion.setRepeatCount(ValueAnimator.INFINITE);motion.setRepeatMode(ValueAnimator.REVERSE);motion.addUpdateListener(a->{phase=(Float)a.getAnimatedValue();invalidateSelf();});}
 @Override public void draw(Canvas c){android.graphics.Rect b=getBounds();float w=b.width(),h=b.height();c.drawColor(0xff050509);
 p.setShader(new android.graphics.LinearGradient(0,0,w,h,new int[]{0xff100d18,0xff08080e,0xff050509},null,Shader.TileMode.CLAMP));c.drawRect(b,p);p.setShader(null);
 float d=(float)Math.sin(phase*Math.PI*2);smoke(c,w*(.18f+.10f*d),h*.10f,Math.max(w*.88f,h*.54f),new int[]{0x9b9a55d4,0x668c4cc6,0x326b3a9c,0x00000000});
 smoke(c,w*(.78f-.08f*d),h*.25f,Math.max(w*.72f,h*.48f),new int[]{0x806f4ac0,0x526e43aa,0x285b358d,0x00000000});
 smoke(c,w*(.42f+.12f*d),h*.53f,Math.max(w*.66f,h*.40f),new int[]{0x4e7443a7,0x315b368c,0x00000000});
 p.setShader(new android.graphics.LinearGradient(0,0,w,h*.72f,new int[]{0x24ffffff,0x08ffffff,0x00000000},null,Shader.TileMode.CLAMP));c.drawRect(0,0,w,h*.72f,p);p.setShader(null);
 p.setColor(0x35d9c5f4);p.setStrokeWidth(1.2f);c.drawLine(w*.06f,h*.012f,w*.94f,h*.012f,p);p.setColor(0x18ffffff);c.drawLine(w*.09f,h*.985f,w*.91f,h*.985f,p);}
 private void smoke(Canvas c,float x,float y,float r,int[] colors){p.setShader(new RadialGradient(x,y,r,colors,null,Shader.TileMode.CLAMP));c.drawRect(getBounds(),p);p.setShader(null);}
 @Override public void setAlpha(int a){p.setAlpha(a);invalidateSelf();}@Override public void setColorFilter(android.graphics.ColorFilter f){p.setColorFilter(f);invalidateSelf();}@Override public int getOpacity(){return android.graphics.PixelFormat.OPAQUE;}
 @Override public boolean setVisible(boolean v,boolean restart){boolean changed=super.setVisible(v,restart);if(v){if(restart||!motion.isStarted())motion.start();}else motion.cancel();return changed;}
}
""")
p=root/'CadenceActivity.java';s=p.read_text()
old='''        Button accessibility=button(hasAccessibilityAccess()?"Review accessibility settings":"Enable Cadence accessibility");
        accessibility.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});
        content.addView(accessibility,m(-1,dp(52),0,10,0,18));'''
new='''        Button accessibility=button(hasAccessibilityAccess()?"Review accessibility settings":"Step 2 · Open Accessibility settings");
        accessibility.setOnClickListener(v->{
            if(!hasAccessibilityAccess() && Build.VERSION.SDK_INT>=33){
                new android.app.AlertDialog.Builder(this).setTitle("One-time Android approval")
                .setMessage("Android has restricted Cadence's Accessibility service. First open Cadence App info, tap ⋮ → Allow restricted settings, and confirm. Then return here and choose Step 2 to enable Cadence under Installed apps. Android requires this manual approval; Cadence cannot grant it itself.")
                .setNegativeButton("Not now",null).setPositiveButton("Step 1 · Open App info",(d,w)->openCadenceAppInfo())
                .setNeutralButton("Step 2 · Accessibility",(d,w)->openAccessibilitySettings()).show();
            }else openAccessibilitySettings();
        });
        content.addView(accessibility,m(-1,dp(52),0,10,0,18));'''
if old not in s: raise SystemExit('accessibility button block missing')
s=s.replace(old,new,1)
old='''        Button appInfo=button("Open Cadence app info");
        appInfo.setOnClickListener(v->{try{Intent i=new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,android.net.Uri.parse("package:"+getPackageName()));startActivity(i);}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});'''
new='''        Button appInfo=button("Step 1 · Allow restricted settings in App info");
        appInfo.setOnClickListener(v->openCadenceAppInfo());'''
if old not in s: raise SystemExit('app info block missing')
s=s.replace(old,new,1)
needle='''    private boolean hasUsageAccess() {'''
helpers='''    private void openCadenceAppInfo(){try{startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,android.net.Uri.parse("package:"+getPackageName())));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}}
    private void openAccessibilitySettings(){try{startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}}

'''
if needle not in s: raise SystemExit('helper insertion point missing')
s=s.replace(needle,helpers+needle,1)
s=s.replace('''content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL);''','''content=new LinearLayout(this); content.setOrientation(LinearLayout.VERTICAL);content.setBackgroundColor(Color.TRANSPARENT);''',1)
s=s.replace('''ScrollView scroll=new ScrollView(this); scroll.setFillViewport(true); scroll.addView(content);''','''ScrollView scroll=new ScrollView(this); scroll.setFillViewport(true);scroll.setBackgroundColor(Color.TRANSPARENT);scroll.setClipToPadding(false);scroll.addView(content);''',1)
p.write_text(s)
