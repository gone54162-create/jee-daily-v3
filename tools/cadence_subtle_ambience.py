from pathlib import Path
p=Path("app/src/main/java/com/jeedaily/v3/CadenceAmbienceView.java")
p.write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Shader;
import android.view.View;

final class CadenceAmbienceView extends View {
    private final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.DITHER_FLAG);
    CadenceAmbienceView(Context context){super(context);setLayerType(View.LAYER_TYPE_SOFTWARE,null);}
    private void glow(Canvas canvas,float x,float y,float radius,int[] colors){
        paint.setShader(new RadialGradient(x,y,radius,colors,null,Shader.TileMode.CLAMP));
        canvas.drawCircle(x,y,radius,paint);
        paint.setShader(null);
    }
    @Override protected void onDraw(Canvas canvas){
        super.onDraw(canvas);float w=getWidth(),h=getHeight();if(w<=0||h<=0)return;
        canvas.drawColor(0xff050509);
        glow(canvas,w*.10f,h*.28f,Math.max(w*.94f,h*.70f),new int[]{0x4a7650b8,0x2864489d,0x10432c70,0x00000000});
        glow(canvas,w*.91f,h*.62f,Math.max(w*.86f,h*.72f),new int[]{0x3b7653b0,0x225a438e,0x0d39275f,0x00000000});
    }
}
''',encoding="utf-8")
print("Replaced animated background with a subtle static radial ambience.")
