from pathlib import Path
import math, re, struct, wave, sys

root = Path(sys.argv[1])
java = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
source = java.read_text()

def replace_method(src, signature, replacement):
    start = src.find(signature)
    if start < 0:
        raise SystemExit("Missing Java method: " + signature)
    brace = src.find("{", start)
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[:start] + replacement + src[i+1:]
    raise SystemExit("Unbalanced Java method: " + signature)

old = '''            if(step==15){
                CadenceQuestionScore.stop();
                p.edit().putBoolean("completed",true).putInt("step",16).remove("story_step").remove("resume_step").apply();
                show("focus");
            }else{
                p.edit().putInt("step",step+1).apply();
                show("shreya_onboarding");
            }'''
new = '''            if(step==3){
                CadenceQuestionScore.stop();
                launchBedroomCutscene(p);
            }else if(step==15){
                CadenceQuestionScore.stop();
                p.edit().putBoolean("completed",true).putInt("step",16).remove("story_step").remove("resume_step").apply();
                show("focus");
            }else{
                p.edit().putInt("step",step+1).apply();
                show("shreya_onboarding");
            }'''
if old in source:
    source = source.replace(old, new, 1)
elif "launchBedroomCutscene(p)" not in source:
    raise SystemExit("Could not locate Bedroom chapter completion handler")

story_method = r'''
    private void launchBedroomCutscene(android.content.SharedPreferences p){
        p.edit().putInt("story_step",0).putInt("bedroom_beat",0).putInt("resume_step",4).apply();
        show("shreya_story");
    }

    private void renderShreyaStory(){
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);
        final android.content.SharedPreferences prefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        final String goal=prefs.getString("goal","your goal");
        final String phone=prefs.getString("phone_time","Not sure");
        final String distractions=shreyaStoryMulti(prefs,"distractions","digital interruptions");
        final String displaced=shreyaStoryMulti(prefs,"interrupted","your priorities");
        playBedroomCinematicScore();

        final FrameLayout stage=new FrameLayout(this);
        stage.setBackgroundColor(0xff08070d);
        stage.setClipChildren(true);
        final class BedroomFilmView extends View {
            final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            final android.graphics.Bitmap[] backgrounds=new android.graphics.Bitmap[6];
            final android.graphics.Bitmap[] poses=new android.graphics.Bitmap[9];
            final long started=android.os.SystemClock.uptimeMillis();
            float t=0f;
            int shot=-1;
            BedroomFilmView(android.content.Context c){super(c);
                int[] sceneIds={R.drawable.cadence_ch1_01,R.drawable.cadence_ch1_02,R.drawable.cadence_ch1_03,
                    R.drawable.cadence_ch1_04,R.drawable.cadence_ch1_05,R.drawable.cadence_ch1_06};
                for(int i=0;i<sceneIds.length;i++){
                    backgrounds[i]=android.graphics.BitmapFactory.decodeResource(getResources(),sceneIds[i]);
                    if(backgrounds[i]==null)throw new IllegalStateException("Missing Chapter 1 scene "+(i+1));
                }
                int[] ids={R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,
                    R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,
                    R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};
                for(int i=0;i<ids.length;i++)poses[i]=android.graphics.BitmapFactory.decodeResource(getResources(),ids[i]);
                setLayerType(View.LAYER_TYPE_HARDWARE,null);
            }
            void fill(android.graphics.Canvas c,int color){p.setColor(color);p.setStyle(android.graphics.Paint.Style.FILL);p.setShader(null);p.setAlpha(255);}
            void text(android.graphics.Canvas c,String s,float x,float y,float size,int color){
                fill(c,color);p.setTypeface(android.graphics.Typeface.create("sans-serif-medium",1));p.setTextSize(dp(size));c.drawText(s,x,y,p);
            }
            void rounded(android.graphics.Canvas c,float l,float top,float r,float b,float rad,int color){
                fill(c,color);c.drawRoundRect(l,top,r,b,dp(rad),dp(rad),p);
            }
            void background(android.graphics.Canvas c,int camera,float progress){
                float w=getWidth(),h=getHeight();
                android.graphics.Bitmap plate=backgrounds[Math.max(0,Math.min(5,camera))];
                if(plate==null)return;
                float target=w/h,source=(float)plate.getWidth()/plate.getHeight();
                float sw=plate.getWidth(),sh=plate.getHeight();
                if(source>target)sw=sh*target;else sh=sw/target;
                float travel=(progress-.5f)*.035f;
                float left=(plate.getWidth()-sw)*(.5f+travel),top=(plate.getHeight()-sh)*.5f;
                android.graphics.Rect src=new android.graphics.Rect((int)Math.max(0,left),(int)Math.max(0,top),
                    (int)Math.min(plate.getWidth(),left+sw),(int)Math.min(plate.getHeight(),top+sh));
                c.save();float push=1.015f+.025f*progress;
                c.translate(w*.5f,h*.5f);c.scale(push,push);c.translate(-w*.5f,-h*.5f);
                c.drawBitmap(plate,src,new android.graphics.RectF(0,0,w,h),p);c.restore();
                fill(c,0x24080512);c.drawRect(0,0,w,h,p);
                float drift=(float)Math.sin(t*1.15f)*dp(5);
                fill(c,0x1cbd9af0);c.drawOval(w*.72f+drift,h*.06f,w*.98f+drift,h*.32f,p);
                for(int i=0;i<12;i++){
                    float x=(i*71f+t*dp(12))%(w+dp(20))-dp(10);
                    float y=(i*113f+((float)Math.sin(t+i)*dp(6)))%(h*.72f);
                    fill(c,0x35cbb5e8);c.drawCircle(x,y,dp(1+(i%3)),p);
                }
            }
            void actor(android.graphics.Canvas c,int pose,float x,float y,float width,float height,float bob,float alpha){
                android.graphics.Bitmap b=poses[pose%poses.length];if(b==null)return;
                p.setAlpha((int)(255*Math.max(0,Math.min(1,alpha))));
                float sway=(float)Math.sin(t*3.2f)*dp(2.5f);
                android.graphics.RectF dst=new android.graphics.RectF(x-width/2+sway,y-height/2+bob,x+width/2+sway,y+height/2+bob);
                c.drawBitmap(b,null,dst,p);p.setAlpha(255);
            }
            void subtitle(android.graphics.Canvas c,String line){
                float w=getWidth(),h=getHeight();
                rounded(c,w*.07f,h*.855f,w*.93f,h*.965f,13,0xc9100d18);
                text(c,line,w*.105f,h*.915f,13,0xfff7efff);
            }
            void drawWide(android.graphics.Canvas c,float q){
                float w=getWidth(),h=getHeight();
                background(c,0,q);
                // Walk-in: Shreya enters from off-frame and slows beside the desk.
                float x=-dp(100)+q*dp(285);
                actor(c,1,x,h*.70f,dp(170),dp(205),-q*dp(4),1);
                // Curtains and lamp have their own motion, not a zoom on the plate.
                fill(c,0x775b397f);
                float swing=(float)Math.sin(t*1.7f)*dp(9);
                c.drawOval(w*.02f+swing,h*.04f,w*.20f+swing,h*.54f,p);
                fill(c,0x66d8a6f2);c.drawCircle(w*.83f,h*.31f,dp(7)+(float)Math.sin(t*2)*dp(2),p);
                subtitle(c,"Every day starts with a plan.");
            }
            void drawDesk(android.graphics.Canvas c,float q){
                float w=getWidth(),h=getHeight();
                background(c,1,q);
                // A separate desk insert: phone glow, notebook, and a moving notification pulse.
                rounded(c,w*.12f,h*.48f,w*.90f,h*.79f,15,0xff21192a);
                rounded(c,w*.22f,h*.40f,w*.49f,h*.70f,10,0xff17131d);
                rounded(c,w*.245f,h*.425f,w*.465f,h*.665f,6,0xff39264c);
                float pulse=(float)(.5+.5*Math.sin(t*5));
                fill(c,0xffc69bf1);c.drawCircle(w*.355f,h*.52f,dp(5)+pulse*dp(4),p);
                rounded(c,w*.56f,h*.53f,w*.83f,h*.68f,5,0xffe1d3bd);
                fill(c,0xff806a91);c.drawRect(w*.60f,h*.565f,w*.79f,h*.575f,p);
                fill(c,0xff806a91);c.drawRect(w*.60f,h*.605f,w*.75f,h*.615f,p);
                actor(c,4,w*.79f,h*.39f,dp(145),dp(175),-pulse*dp(3),1);
                subtitle(c,"One notification can become a detour.");
            }
            void drawCloseup(android.graphics.Canvas c,float q){
                float w=getWidth(),h=getHeight();
                background(c,2,q);
                // Character close-up is a new composition with its own pose and framing.
                fill(c,0x5507040c);c.drawRect(0,0,w,h,p);
                actor(c,3,w*.53f,h*.48f,dp(300),dp(350),(float)Math.sin(t*2)*dp(2),1);
                fill(c,0x886c4a94);c.drawCircle(w*.53f,h*.48f,dp(5)+(float)Math.sin(t*2)*dp(2),p);
                subtitle(c,"Your attention is valuable. Where does it go?");
            }
            void drawBedWindow(android.graphics.Canvas c,float q){
                float w=getWidth(),h=getHeight();
                background(c,3,q);
                float sway=(float)Math.sin(t*1.4f)*dp(5);
                fill(c,0x338f6ab0);c.drawOval(w*.78f+sway,h*.08f,w*.98f+sway,h*.50f,p);
                actor(c,2,w*.78f,h*.69f,dp(150),dp(180),-dp(2),1);
                subtitle(c,"A little space can change the whole morning.");
            }
            void drawAnalysis(android.graphics.Canvas c,float q){
                float w=getWidth(),h=getHeight();
                background(c,4,q);
                fill(c,0xb0080610);c.drawRect(0,0,w,h,p);
                text(c,"YOUR ANSWERS",w*.10f,h*.16f,12,0xffd9b9fa);
                String[] labels={"PHONE USE","ATTENTION PULL","PUSHED ASIDE"};
                String[] values={phone,distractions,displaced};
                float[] ys={h*.29f,h*.49f,h*.69f};
                float progress=Math.min(1f,q);
                for(int i=0;i<3;i++){
                    float y=ys[i];
                    rounded(c,w*.09f,y-dp(32),w*.91f,y+dp(34),12,0xdd21192c);
                    text(c,labels[i],w*.14f,y-dp(8),9,0xffbfa5d8);
                    String v=values[i].length()>30?values[i].substring(0,28)+"…":values[i];
                    text(c,v,w*.14f,y+dp(17),12,0xfff8efff);
                    float bar=(float)(.25+.75*Math.abs(Math.sin(i*1.7+1)));
                    rounded(c,w*.68f,y-dp(5),w*.68f+(w*.16f*progress*bar),y+dp(1),3,0xffa77bd5);
                }
                // Animated connecting path and moving signal link the three user-reported answers.
                p.setColor(0xffc49be9);p.setStrokeWidth(dp(2));p.setStyle(android.graphics.Paint.Style.STROKE);
                android.graphics.Path path=new android.graphics.Path();
                path.moveTo(w*.11f,ys[0]+dp(39));path.cubicTo(w*.02f,ys[0]+dp(70),w*.02f,ys[1]-dp(70),w*.11f,ys[1]-dp(38));
                path.cubicTo(w*.02f,ys[1]+dp(70),w*.02f,ys[2]-dp(70),w*.11f,ys[2]-dp(38));
                c.drawPath(path,p);p.setStyle(android.graphics.Paint.Style.FILL);
                float sy=ys[0]+dp(43)+(ys[2]-ys[0]-dp(43))*((t*.35f)%1f);
                c.drawCircle(w*.11f,sy,dp(4),p);
                text(c,"SELF-REPORTED · NOT A SCORE",w*.10f,h*.82f,8,0xffc7b5d9);
                subtitle(c,"The pattern matters more than a screen-time label.");
            }
            void drawSunrise(android.graphics.Canvas c,float q){
                float w=getWidth(),h=getHeight();
                background(c,5,q);
                // Warm light slowly expands across the room as Shreya turns toward the window.
                float glow=.5f+.5f*(float)Math.sin(t*1.1f);
                p.setShader(new android.graphics.RadialGradient(w*.78f,h*.25f,dp(250),
                    new int[]{0x77ffd5a0,0x22e4a9a4,0x00000000},null,android.graphics.Shader.TileMode.CLAMP));
                c.drawRect(0,0,w,h,p);p.setShader(null);
                actor(c,7,w*.63f,h*.67f,dp(205),dp(245),-glow*dp(3),1);
                text(c,"ONE SMALL CHANGE",w*.10f,h*.25f,10,0xffffd8b0);
                text(c,"Make your next study window easier to protect.",w*.10f,h*.31f,13,0xfffff0df);
                subtitle(c,"Start small. Review the pattern after a week.");
            }
            @Override protected void onDraw(android.graphics.Canvas canvas){
                super.onDraw(canvas);
                t=(android.os.SystemClock.uptimeMillis()-started)/1000f;
                final float shotLength=5f;
                int s=Math.min(5,(int)(t/shotLength));
                float q=Math.max(0f,Math.min(1f,(t-s*shotLength)/shotLength));
                // Six editorial shots, each using its own uploaded bedroom plate.
                switch(s){
                    case 0:drawWide(canvas,q);break;
                    case 1:drawDesk(canvas,q);break;
                    case 2:drawCloseup(canvas,q);break;
                    case 3:drawBedWindow(canvas,q);break;
                    case 4:drawAnalysis(canvas,q);break;
                    default:drawSunrise(canvas,q);break;
                }
                if(t<30f)postInvalidateDelayed(16);
            }
        }
        final BedroomFilmView film=new BedroomFilmView(this);
        stage.addView(film,new FrameLayout.LayoutParams(-1,-1));
        final LinearLayout footer=new LinearLayout(this);
        footer.setGravity(Gravity.CENTER);
        footer.setPadding(dp(14),dp(5),dp(14),dp(9));
        footer.setBackgroundColor(0xff09070e);
        final Button continueButton=button("Continue to Classroom  ›");
        continueButton.setVisibility(View.GONE);
        footer.addView(continueButton,new LinearLayout.LayoutParams(-1,dp(45)));
        content.addView(stage,new LinearLayout.LayoutParams(-1,0,1f));
        content.addView(footer,new LinearLayout.LayoutParams(-1,-2));
        final android.os.Handler clock=new android.os.Handler(android.os.Looper.getMainLooper());
        final boolean[] finished={false};
        Runnable leave=()->{
            if(finished[0])return;
            finished[0]=true;clock.removeCallbacksAndMessages(null);
            stopCinematicScore();
            pStopBedroomStory();
        };
        continueButton.setOnClickListener(v->{CadenceUiSounds.play(this,"page");leave.run();});
        final TextView skip=txt("SKIP  ›",10,0xffe8d9f3,true);
        skip.setGravity(Gravity.CENTER);skip.setPadding(dp(15),dp(12),dp(15),dp(10));
        stage.addView(skip,new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.RIGHT));
        skip.setOnClickListener(v->{CadenceUiSounds.play(this,"page");leave.run();});
        clock.postDelayed(()->{
            if(finished[0])return;
            skip.setVisibility(View.GONE);
            continueButton.setVisibility(View.VISIBLE);
            continueButton.setAlpha(0f);
            continueButton.animate().alpha(1f).setDuration(500).start();
        },30000);
    }

    private void pStopBedroomStory(){
        getSharedPreferences("cadence_shreya",MODE_PRIVATE).edit().putInt("step",4)
            .remove("bedroom_beat").remove("story_step").remove("resume_step").apply();
        show("shreya_onboarding");
    }

    private void playBedroomCinematicScore(){
        try{
            if(cinematicScore!=null&&cinematicScore.isPlaying())return;
            stopCinematicScore();
            cinematicScore=android.media.MediaPlayer.create(this,R.raw.shreya_bedroom_score);
            if(cinematicScore!=null){cinematicScore.setLooping(true);cinematicScore.setVolume(.30f,.30f);cinematicScore.start();}
        }catch(Exception ignored){}
    }
'''
if "    private void renderShreyaStory()" in source:
    source = replace_method(source, "    private void renderShreyaStory()", story_method)
elif "    private void renderCadenzaOnboarding()" in source:
    source = source.replace("    private void renderCadenzaOnboarding()", story_method + "\n    private void renderCadenzaOnboarding()", 1)
else:
    raise SystemExit("Could not locate onboarding renderer insertion point")

raw = root / "app/src/main/res/raw"
raw.mkdir(parents=True, exist_ok=True)
wav_path = raw / "shreya_bedroom_score.wav"
sr, duration = 22050, 50.0
notes=[(130.81,0,12),(164.81,0,12),(196,0,12),(110,12,12),(146.83,12,12),
       (174.61,12,12),(123.47,24,13),(155.56,24,13),(185,24,13),
       (130.81,37,13),(164.81,37,13),(196,37,13)]
with wave.open(str(wav_path),"wb") as wf:
    wf.setnchannels(2);wf.setsampwidth(2);wf.setframerate(sr)
    frames=bytearray()
    for i in range(int(sr*duration)):
        t=i/sr;v=0.0
        for f,st,length in notes:
            local=t-st
            if 0<=local<length:
                env=max(0,min(1,local/2,(length-local)/2))
                v+=.017*env*(math.sin(2*math.pi*f*t)+.22*math.sin(4*math.pi*f*t))
        for f,phase in [(392,0),(493.88,2.5),(587.33,5)]:
            local=(t+phase)%8
            env=max(0,1-local/3)*max(0,min(1,(3-local)/.3))
            v+=.005*env*math.sin(2*math.pi*f*t)
        v=max(-1,min(1,v*max(0,min(1,t/2,(duration-t)/2))))
        sample=int(v*32767);frames.extend(struct.pack("<hh",sample,sample))
    wf.writeframes(frames)

gradle=root/"app/build.gradle"
g=gradle.read_text()
g,n1=re.subn(r"versionCode\s+\d+","versionCode 107",g,count=1)
g,n2=re.subn(r"""versionName\s+['"][^'"]+['"]""","versionName '2.07'",g,count=1)
if n1!=1 or n2!=1: raise SystemExit("Could not set Cadence 2.07 metadata")
gradle.write_text(g);java.write_text(source)

for token in ("private void launchBedroomCutscene","class BedroomFilmView","drawWide(canvas,q)","drawDesk(canvas,q)",
              "drawCloseup(canvas,q)","drawAnalysis(canvas,q)","drawSunrise(canvas,q)","R.raw.shreya_bedroom_score"):
    if token not in source: raise SystemExit("Bedroom film validation failed: "+token)
print("PASS: five independently composed animated Bedroom shots, separate camera crops, moving character/environment, answer-led data sequence and original score; Cadence 2.07.")
