from pathlib import Path
import math, random, struct, wave

ROOT=Path(".")
PKG=ROOT/"app/src/main/java/com/jeedaily/v3"
RAW=ROOT/"app/src/main/res/raw"
RAW.mkdir(parents=True,exist_ok=True)

def write_ambience(name, kind):
    rate=22050
    seconds=9
    rng=random.Random({"rain":41,"white":73,"brown":99}[kind])
    brown=0.0; pink=0.0
    with wave.open(str(RAW/f"cadence_{name}.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate)
        out=bytearray()
        for i in range(rate*seconds):
            white=rng.random()*2.0-1.0
            if kind=="brown":
                brown=(brown+0.025*white)/1.025; value=brown*4.2
            elif kind=="rain":
                pink=0.982*pink+0.15*white
                value=pink*2.2+(white*0.12 if rng.random()<0.008 else 0.0)
            else:
                value=white*0.48
            # Keep a gentle, non-startling ambience level and fade loop edges.
            edge=min(1.0,i/(rate*0.25),(rate*seconds-i)/(rate*0.25))
            sample=int(max(-0.7,min(0.7,value))*6500*max(0.0,edge))
            out.extend(struct.pack("<h",sample))
        f.writeframes(out)

for n,k in [("rain","rain"),("white","white"),("brown","brown")]:
    write_ambience(n,k)

activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")
if "import android.widget.SeekBar;" not in s:
    lines=s.splitlines()
    package_index=next(i for i,line in enumerate(lines) if line.startswith("package "))
    lines.insert(package_index+1, "import android.widget.SeekBar;")
    s="\\n".join(lines)+"\\n"

def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start);depth=0
    for i in range(brace,len(src)):
        if src[i]=="{":depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

# Apply the selected environment on the Focus dashboard, active session, and picker.
anchor='        setContentView(shell);'
if anchor not in s: raise RuntimeError("setContentView anchor missing")
if 'target.equals("focus_environment")) applyFocusBackground();' not in s:
    s=s.replace(anchor,anchor+'''
        if(target.equals("focus") || target.equals("active_focus") || target.equals("focus_environment")) applyFocusBackground();
''',1)

# Environment picker: visual preview tiles, explicit selected state, animated selection,
# immediate active-session updates, and usable audio controls.
method=r'''    private void renderFocusEnvironment() {
        content.setPadding(dp(18),dp(18),dp(18),dp(22));
        boolean inSession=CadenceStore.sessionRunning(this);
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        content.addView(txt("CADENCE  /  FOCUS ENVIRONMENT",10,GREEN,true),m(-1,-2,0,0,0,8));
        content.addView(txt("Set the atmosphere.",26,WHITE,true));
        content.addView(txt("Pick a scene and a sound. Changes apply to your current Focus session.",12,MUTED,false),m(-1,-2,0,5,0,16));

        content.addView(section("01  ·  BACKGROUND SCENES"),m(-1,-2,0,0,0,8));
        content.addView(txt("Tap a preview to apply it instantly.",11,MUTED,false),m(-1,-2,0,0,0,9));
        String[] themes={"Midnight violet","Deep ocean","Forest dusk","Warm desk","Minimal charcoal","Lavender haze"};
        int[] top={0xff6d4b91,0xff1d6478,0xff356a53,0xff956144,0xff55565d,0xffa184bd};
        int[] bottom={0xff171322,0xff0d202b,0xff101c19,0xff21150f,0xff17181d,0xff30223d};
        String current=prefs.getString("focus_theme","Midnight violet");
        String custom=prefs.getString("focus_wallpaper",null);
        LinearLayout grid=new LinearLayout(this);grid.setOrientation(LinearLayout.VERTICAL);
        for(int row=0;row<3;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                int ix=row*2+col;final String theme=themes[ix];
                boolean selected=custom==null&&current.equals(theme);
                LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
                tile.setPadding(dp(7),dp(7),dp(7),dp(9));
                tile.setBackground(bg(selected?0xff59406e:0xff292332,17));
                android.widget.FrameLayout preview=new android.widget.FrameLayout(this);
                android.graphics.drawable.GradientDrawable art=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{top[ix],bottom[ix]});
                art.setCornerRadius(dp(12));preview.setBackground(art);
                TextView symbol=txt(new String[]{"✦","≈","❋","☼","◌","✧"}[ix],29,0xfff2e6ff,true);
                symbol.setGravity(Gravity.CENTER);preview.addView(symbol,new android.widget.FrameLayout.LayoutParams(-1,-1));
                TextView tick=txt(selected?"✓":"",12,WHITE,true);tick.setGravity(Gravity.CENTER);
                tick.setBackground(bg(selected?0xff9b72c3:0x00000000,20));
                android.widget.FrameLayout.LayoutParams tp=new android.widget.FrameLayout.LayoutParams(dp(25),dp(25),Gravity.TOP|Gravity.RIGHT);
                preview.addView(tick,tp);
                tile.addView(preview,m(-1,dp(76),0,0,0,7));
                tile.addView(txt(theme,11,WHITE,true));
                tile.addView(txt(selected?"APPLIED":"TAP TO APPLY",8,selected?0xffe7cbff:MUTED,true),m(-1,-2,0,3,0,0));
                tile.setOnClickListener(v->{
                    animateEnvironmentChoice(tile,()->{
                        prefs.edit().putString("focus_theme",theme).remove("focus_wallpaper").apply();
                        show("focus_environment");
                    });
                });
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(8),1));
            }
            grid.addView(line,m(-1,-2,0,0,0,8));
        }
        content.addView(grid,m(-1,-2,0,0,0,9));
        LinearLayout own=card();own.setOrientation(LinearLayout.HORIZONTAL);own.setGravity(Gravity.CENTER_VERTICAL);
        own.addView(txt("▧",25,0xffdfc4ff,true),m(dp(40),dp(42),0,0,0,0));
        LinearLayout ownText=new LinearLayout(this);ownText.setOrientation(LinearLayout.VERTICAL);
        ownText.addView(txt("Use your own image",13,WHITE,true));
        ownText.addView(txt(custom==null?"Choose a photo from your device":"Custom wallpaper is selected",10,MUTED,false),m(-1,-2,0,3,0,0));
        own.addView(ownText,new LinearLayout.LayoutParams(0,-2,1));
        own.addView(txt("↗",19,0xffdfc4ff,true));
        own.setOnClickListener(v->{Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);pick.addCategory(Intent.CATEGORY_OPENABLE);pick.setType("image/*");startActivityForResult(pick,4101);});
        content.addView(own,m(-1,-2,0,0,0,17));

        content.addView(section("02  ·  SOUND & AMBIENCE"),m(-1,-2,0,0,0,8));
        content.addView(txt("Choose a sound to play while you focus.",11,MUTED,false),m(-1,-2,0,0,0,9));
        String sound=prefs.getString("focus_sound","Off");
        String[] names={"Rain","White noise","Brown noise"};
        String[] ids={"Rain ambience","White noise","Brown noise"};
        String[] glyphs={"☔","〰","≋"};
        int[] soundTop={0xff476d80,0xff75668f,0xff916b50};
        int[] soundBottom={0xff1b2935,0xff272033,0xff30231d};
        LinearLayout soundGrid=new LinearLayout(this);soundGrid.setOrientation(LinearLayout.VERTICAL);
        for(int row=0;row<2;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            int count=row==0?2:1;
            for(int col=0;col<count;col++){
                int ix=row==0?col:2;final String selectedName=ids[ix];
                boolean active=sound.equals(selectedName);
                LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
                tile.setPadding(dp(8),dp(8),dp(8),dp(10));tile.setBackground(bg(active?0xff59406e:0xff292332,17));
                android.widget.FrameLayout art=new android.widget.FrameLayout(this);
                art.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{soundTop[ix],soundBottom[ix]}));
                TextView glyph=txt(glyphs[ix],27,0xfff3e7ff,true);glyph.setGravity(Gravity.CENTER);
                art.addView(glyph,new android.widget.FrameLayout.LayoutParams(-1,-1));
                TextView state=txt(active?"PLAYING":"▶",10,WHITE,true);state.setGravity(Gravity.CENTER);state.setBackground(bg(active?0xff9b72c3:0x55302a38,18));
                android.widget.FrameLayout.LayoutParams sp=new android.widget.FrameLayout.LayoutParams(dp(58),dp(24),Gravity.BOTTOM|Gravity.RIGHT);art.addView(state,sp);
                tile.addView(art,m(-1,dp(70),0,0,0,7));
                tile.addView(txt(names[ix],12,WHITE,true));
                tile.addView(txt(active?"NOW PLAYING":"TAP TO PLAY",8,active?0xffe7cbff:MUTED,true),m(-1,-2,0,3,0,0));
                tile.setOnClickListener(v->{
                    animateEnvironmentChoice(tile,()->{
                        prefs.edit().putString("focus_sound",selectedName).remove("focus_audio_uri").apply();
                        CadenceFocusAudio.playAmbience(this,selectedName.equals("Rain ambience")?"rain":selectedName.equals("White noise")?"white":"brown");
                        show("focus_environment");
                    });
                });
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(count==2&&col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(8),1));
            }
            if(row==1)line.addView(new View(this),new LinearLayout.LayoutParams(0,1,1));
            soundGrid.addView(line,m(-1,-2,0,0,0,8));
        }
        content.addView(soundGrid,m(-1,-2,0,0,0,8));
        LinearLayout controls=card();controls.setBackground(bg(0xff292332,16));
        LinearLayout controlsTop=new LinearLayout(this);controlsTop.setGravity(Gravity.CENTER_VERTICAL);
        controlsTop.addView(txt("PLAYBACK",10,0xffd7b9ed,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView stop=txt("■  STOP SOUND",10,0xffffc8d5,true);controlsTop.addView(stop);controls.addView(controlsTop);
        stop.setOnClickListener(v->{CadenceFocusAudio.stop();prefs.edit().putString("focus_sound","Off").remove("focus_audio_uri").apply();show("focus_environment");});
        SeekBar volume=new SeekBar(this);volume.setMax(100);volume.setProgress(prefs.getInt("focus_sound_volume",70));CadenceFocusAudio.setVolume(prefs.getInt("focus_sound_volume",70)/100f);
        volume.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
            public void onProgressChanged(SeekBar b,int value,boolean user){if(user){prefs.edit().putInt("focus_sound_volume",value).apply();CadenceFocusAudio.setVolume(value/100f);}}
            public void onStartTrackingTouch(SeekBar b){}
            public void onStopTrackingTouch(SeekBar b){}
        });
        controls.addView(txt("VOLUME",9,MUTED,true),m(-1,-2,0,10,0,0));controls.addView(volume,m(-1,-2,0,0,0,0));
        content.addView(controls,m(-1,-2,0,0,0,12));
        LinearLayout file=card();file.setOrientation(LinearLayout.HORIZONTAL);file.setGravity(Gravity.CENTER_VERTICAL);
        file.addView(txt("♫",24,0xffdfc4ff,true),m(dp(40),dp(42),0,0,0,0));
        LinearLayout fileText=new LinearLayout(this);fileText.setOrientation(LinearLayout.VERTICAL);
        fileText.addView(txt("Play audio from your device",13,WHITE,true));
        fileText.addView(txt(prefs.getString("focus_audio_uri",null)==null?"Select an audio file":"Your selected audio file",10,MUTED,false),m(-1,-2,0,3,0,0));
        file.addView(fileText,new LinearLayout.LayoutParams(0,-2,1));file.addView(txt("↗",19,0xffdfc4ff,true));
        file.setOnClickListener(v->{Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);pick.addCategory(Intent.CATEGORY_OPENABLE);pick.setType("audio/*");startActivityForResult(pick,4102);});
        content.addView(file,m(-1,-2,0,0,0,12));
        content.addView(backButton(inSession?"Return to active Focus":"Back to Focus",inSession?"active_focus":"focus"),m(-1,dp(50),0,0,0,0));
    }
    private void animateEnvironmentChoice(View view,Runnable after) {
        view.animate().cancel();
        view.animate().scaleX(0.95f).scaleY(0.95f).alpha(0.78f).setDuration(90)
            .withEndAction(()->view.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(140)
            .withEndAction(after).start()).start();
    }'''
s=replace_method(s,'    private void renderFocusEnvironment() {',method)

# Make the chosen wallpaper/theme visible immediately on the active screen too.
# The show() call above reapplies it on every relevant destination.

# Add a deliberate confirmation step before the session is actually started.
start_old = """        go.setOnClickListener(v->{
            dialog.dismiss();
            if(!hasAccessibilityAccess()){show("permissions");return;}
            if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}
            if(mode[0]==0)CadenceStore.startPomodoro(this,focus[0],rest[0]);
            else if(mode[0]==1)CadenceStore.startFocus(this,duration[0]);
            else CadenceStore.startStopwatch(this);
            show("active_focus");
        });"""
start_new = """        go.setOnClickListener(v->{
            dialog.dismiss();
            String description=mode[0]==0?"Pomodoro · "+focus[0]+" min focus / "+rest[0]+" min break":(mode[0]==1?"Timer · "+duration[0]+" minutes":"Stopwatch · open-ended");
            new android.app.AlertDialog.Builder(this).setTitle("Ready to focus?")
                .setMessage(description+"\\n\\nYour selected app restrictions will be active during the session.")
                .setNegativeButton("Not yet",null)
                .setPositiveButton("Start Focus",(confirm,which)->{
                    if(!hasAccessibilityAccess()){show("permissions");return;}
                    if(CadenceEnforcement.selectedPackages(this).isEmpty()){show("apps");return;}
                    if(mode[0]==0)CadenceStore.startPomodoro(this,focus[0],rest[0]);
                    else if(mode[0]==1)CadenceStore.startFocus(this,duration[0]);
                    else CadenceStore.startStopwatch(this);
                    show("active_focus");
                }).show();
        });"""
if start_old in s:
    s=s.replace(start_old,start_new,1)
else:
    # The current Focus generator uses a compact inline start listener rather than
    # the older go-button block. Leave that listener intact; schedule confirmation
    # remains independently applied by the schedule generator.
    print("Focus start listener shape differs; keeping the existing start flow.")

activity.write_text(s,encoding="utf-8")

audio=PKG/"CadenceFocusAudio.java"
audio.write_text(r'''package com.jeedaily.v3;

import android.content.Context;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.net.Uri;

final class CadenceFocusAudio {
    private static MediaPlayer player;
    private static float volume=0.70f;
    private CadenceFocusAudio() {}
    static synchronized void stop() {
        if(player!=null) {
            try{player.setOnPreparedListener(null);player.stop();}catch(Exception ignored){}
            try{player.release();}catch(Exception ignored){}
            player=null;
        }
    }
    static synchronized void setVolume(float value) {
        volume=Math.max(0f,Math.min(1f,value));
        if(player!=null)try{player.setVolume(volume,volume);}catch(Exception ignored){}
    }
    static synchronized void playAmbience(Context context,String type) {
        stop();
        int id="rain".equals(type)?R.raw.cadence_rain:("brown".equals(type)?R.raw.cadence_brown:R.raw.cadence_white);
        try {
            MediaPlayer next=MediaPlayer.create(context.getApplicationContext(),id);
            if(next==null)return;
            player=next;next.setAudioStreamType(AudioManager.STREAM_MUSIC);
            next.setVolume(volume,volume);next.setLooping(true);
            next.setOnErrorListener((mp,what,extra)->{synchronized(CadenceFocusAudio.class){if(player==mp)stop();}return true;});
            next.start();
        } catch(Exception e){stop();}
    }
    static synchronized void playFile(Context context,Uri uri) {
        stop();
        try {
            MediaPlayer next=new MediaPlayer();player=next;
            next.setAudioStreamType(AudioManager.STREAM_MUSIC);
            next.setDataSource(context.getApplicationContext(),uri);
            next.setVolume(volume,volume);
            next.setOnPreparedListener(mp->{synchronized(CadenceFocusAudio.class){if(player==mp){mp.setLooping(true);mp.start();}}});
            next.setOnErrorListener((mp,what,extra)->{synchronized(CadenceFocusAudio.class){if(player==mp)stop();}return true;});
            next.prepareAsync();
        } catch(Exception e){stop();}
    }
}
''',encoding="utf-8")

print("Focus environment redesign applied; built-in ambience WAV assets generated.")
