from pathlib import Path

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
source = activity.read_text()

# Tie the signature chime to the actual reveal animator completion, not a guessed delay.
old = '        reveal.start();\n\n        frame.postDelayed(()->{'
new = '''        reveal.addListener(new android.animation.AnimatorListenerAdapter(){
            private boolean fired=false;
            @Override public void onAnimationEnd(android.animation.Animator animation){
                if(!fired && !isFinishing()){
                    fired=true;
                    CadenceUiSounds.playLaunch(CadenceActivity.this);
                }
            }
        });
        reveal.start();

        frame.postDelayed(()->{'''
if old not in source:
    raise SystemExit("Splash reveal start anchor not found")
source = source.replace(old, new, 1)

old = '        // The original two-note Cadence signature lands as the completed loop settles.\n        frame.postDelayed(()->{if(!isFinishing())CadenceUiSounds.play(this,"launch");},1260L);\n'
if old not in source:
    raise SystemExit("Old delayed launch-sound callback not found")
source = source.replace(old, "", 1)

# Replace the disconnected, inset beam segments with one continuous closed mitered
# triangular beam. Its front face is a single closed path, so no corner can expose
# a square cap or a gap. Offset side faces provide the dimensional extrusion.
class_start = source.find("private final class PenroseProgressView extends View")
if class_start < 0:
    raise SystemExit("PenroseProgressView class not found")
method_sig = "        @Override protected void onDraw(android.graphics.Canvas c){"
start = source.find(method_sig, class_start)
if start < 0:
    raise SystemExit("Penrose onDraw method not found")
brace = source.find("{", start)
depth = 0
end = -1
for i in range(brace, len(source)):
    if source[i] == "{":
        depth += 1
    elif source[i] == "}":
        depth -= 1
        if depth == 0:
            end = i + 1
            break
if end < 0:
    raise SystemExit("Penrose onDraw braces are unbalanced")

draw = r'''        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float w=getWidth(),h=getHeight();
            if(w<=0||h<=0)return;

            // The centreline is a single closed triangular path. The front beam is
            // stroked as one path with MITER joins, never as three capped cuboids.
            float ax=w*.5f, ay=dp(25);
            float bx=w-dp(40), by=h-dp(30);
            float cx=dp(40), cy=h-dp(30);
            float half=dp(17), ox=dp(9), oy=dp(8);

            android.graphics.Path front=new android.graphics.Path();
            front.moveTo(ax,ay);front.lineTo(bx,by);front.lineTo(cx,cy);front.close();
            android.graphics.Path rear=new android.graphics.Path();
            rear.moveTo(ax+ox,ay+oy);rear.lineTo(bx+ox,by+oy);
            rear.lineTo(cx+ox,cy+oy);rear.close();

            // Soft cast shadow and deep-purple extrusion behind the continuous face.
            paint.setShader(null);paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(half*2f+dp(1));paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setColor(0xff17101f);paint.setShadowLayer(dp(9),dp(3),dp(5),0xaa6e3b99);
            c.drawPath(rear,paint);paint.clearShadowLayer();

            // Three side planes join at their mitred corners; there are no exposed ends.
            float[][] pts={{ax,ay,bx,by},{bx,by,cx,cy},{cx,cy,ax,ay}};
            for(float[] p:pts){
                android.graphics.Path side=new android.graphics.Path();
                side.moveTo(p[0]-half,p[1]);side.lineTo(p[2]-half,p[3]);
                side.lineTo(p[2]+ox-half,p[3]+oy);
                side.lineTo(p[0]+ox-half,p[1]+oy);side.close();
                paint.setStyle(android.graphics.Paint.Style.FILL);
                paint.setShader(new android.graphics.LinearGradient(0,Math.min(p[1],p[3]),
                    0,Math.max(p[1],p[3])+oy,
                    new int[]{0xff71409a,0xff39204f,0xff1c1327},null,
                    android.graphics.Shader.TileMode.CLAMP));
                c.drawPath(side,paint);
            }

            // One continuous silver front face. Miter joins make all three edges meet.
            paint.setShader(new android.graphics.LinearGradient(0,ay,0,by,
                new int[]{0xfffaf8ff,0xffd6d1df,0xff8e899d},null,
                android.graphics.Shader.TileMode.CLAMP));
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(half*2f);paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setStrokeMiter(8f);paint.setColor(Color.WHITE);
            c.drawPath(front,paint);paint.setShader(null);

            // Fine inner arris and outer rim reinforce the solid, machined section.
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(dp(1.2f));paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setColor(0xfffbf9ff);c.drawPath(front,paint);

            // Progress follows the same continuous centreline and uses a blunt end,
            // so the progress overlay cannot create detached corner blocks.
            android.graphics.PathMeasure measure=new android.graphics.PathMeasure(front,true);
            android.graphics.Path lit=new android.graphics.Path();
            float fraction=Math.max(0f,Math.min(1f,progress));
            measure.getSegment(0f,measure.getLength()*fraction,lit,true);
            paint.setShader(new android.graphics.LinearGradient(0,ay,0,by,
                new int[]{0xffe4c5ff,0xffa45be0,0xff7133a8},null,
                android.graphics.Shader.TileMode.CLAMP));
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(half*2f-dp(1));paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setColor(Color.WHITE);paint.setShadowLayer(dp(7),0,0,0x997d3bb5);
            c.drawPath(lit,paint);paint.clearShadowLayer();paint.setShader(null);

            // A narrow moving specular streak runs around the fixed perimeter.
            float total=measure.getLength(),head=lightPhase*total,span=total*.065f;
            android.graphics.Path streak=new android.graphics.Path();
            if(head+span<=total)measure.getSegment(head,head+span,streak,true);
            else{
                measure.getSegment(head,total,streak,true);
                measure.getSegment(0f,(head+span)-total,streak,true);
            }
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(dp(2));paint.setStrokeCap(android.graphics.Paint.Cap.BUTT);
            paint.setStrokeJoin(android.graphics.Paint.Join.MITER);
            paint.setColor(0xffffffff);paint.setShadowLayer(dp(8),0,0,0xffe0c6ff);
            c.drawPath(streak,paint);paint.clearShadowLayer();
            paint.setStyle(android.graphics.Paint.Style.FILL);
        }'''
source = source[:start] + draw + source[end:]
activity.write_text(source)

# Give the app-opening chime its own MediaPlayer path. SoundPool remains for short UI
# ticks, but the longer signature sound no longer shares its tiny sample pool/queue.
sounds = Path("app/src/main/java/com/jeedaily/v3/CadenceUiSounds.java")
ui = sounds.read_text()
if "static void playLaunch(Context context)" not in ui:
    insert = r'''
    static void playLaunch(Context context){
        try{
            android.media.AudioAttributes attributes=new android.media.AudioAttributes.Builder()
                .setUsage(android.media.AudioAttributes.USAGE_MEDIA)
                .setContentType(android.media.AudioAttributes.CONTENT_TYPE_MUSIC).build();
            android.media.MediaPlayer player=android.media.MediaPlayer.create(
                context.getApplicationContext(),R.raw.cadence_ui_launch,attributes,
                android.media.AudioManager.AUDIO_SESSION_ID_GENERATE);
            if(player==null)return;
            player.setVolume(1f,1f);
            player.setOnCompletionListener(mp->mp.release());
            player.setOnErrorListener((mp,what,extra)->{mp.release();return true;});
            player.start();
        }catch(Exception ignored){}
    }
'''
    marker = "    static synchronized void play(Context c,String event){"
    if marker not in ui:
        raise SystemExit("CadenceUiSounds play method anchor not found")
    ui = ui.replace(marker, insert + marker, 1)
    sounds.write_text(ui)

# Static source assertions guard against regression to the known failed construction.
# Earlier helper methods still contain the legacy inset implementation, but the final
# onDraw method no longer calls them. Verify the renderer that is actually executed.
check = activity.read_text()
draw_start = check.find(method_sig, check.find("private final class PenroseProgressView extends View"))
if draw_start < 0:
    raise SystemExit("Final Penrose onDraw method missing")
draw_brace = check.find("{", draw_start)
draw_depth = 0
draw_end = -1
for i in range(draw_brace, len(check)):
    if check[i] == "{":
        draw_depth += 1
    elif check[i] == "}":
        draw_depth -= 1
        if draw_depth == 0:
            draw_end = i + 1
            break
if draw_end < 0:
    raise SystemExit("Final Penrose onDraw braces are unbalanced")
final_draw = check[draw_start:draw_end]
if "float inset=dp(25)" in final_draw or "beam(c," in final_draw:
    raise SystemExit("Legacy inset beam renderer is still active")
if "front.close();" not in final_draw or "Paint.Join.MITER" not in final_draw:
    raise SystemExit("Continuous mitered Penrose path verification failed")
if "reveal.addListener(new android.animation.AnimatorListenerAdapter()" not in check:
    raise SystemExit("Launch chime is not tied to reveal completion")
if "CadenceUiSounds.playLaunch(CadenceActivity.this)" not in check:
    raise SystemExit("Dedicated launch playback call missing")
if "static void playLaunch(Context context)" not in sounds.read_text():
    raise SystemExit("Dedicated MediaPlayer launch method missing")
print("Cadence junction/audio repair applied and source assertions passed.")
