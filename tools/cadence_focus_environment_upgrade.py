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
    s="\n".join(lines)+"\n"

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
        String current=prefs.getString("focus_theme","Night sky");
        if("Midnight violet".equals(current)||"Lavender haze".equals(current)||"Minimal charcoal".equals(current))current="Night sky";
        else if("Deep ocean".equals(current))current="Ocean dusk";
        else if("Forest dusk".equals(current))current="Forest";
        else if("Warm desk".equals(current))current="Library";
        prefs.edit().putString("focus_theme",current).apply();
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
        if("Rain ambience".equals(sound))sound="rain_ambience";
        else if("White noise".equals(sound))sound="white";
        else if("Brown noise".equals(sound))sound="brown";
        prefs.edit().putString("focus_sound",sound).apply();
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



# ---------------------------------------------------------------------------
# Cadence sound library + scene themes (v2)
# ---------------------------------------------------------------------------
import math as _math, random as _random, struct as _struct, wave as _wave

def _write_audio(filename, kind, seconds=12, rate=22050):
    rng=_random.Random({"pink":171,"binaural":182,"rain":193,"lofi":204,"deep":215,"cafe":226}.get(kind,237))
    frames=rate*seconds
    channels=2 if kind=="binaural" else 1
    left=[];right=[]
    brown=0.0;pink_state=[0.0]*7
    def pink_noise(w):
        nonlocal pink_state
        # Paul Kellet-style filtered white noise approximation.
        pink_state[0]=0.99886*pink_state[0]+w*0.0555179
        pink_state[1]=0.99332*pink_state[1]+w*0.0750759
        pink_state[2]=0.96900*pink_state[2]+w*0.1538520
        pink_state[3]=0.86650*pink_state[3]+w*0.3104856
        pink_state[4]=0.55000*pink_state[4]+w*0.5329522
        pink_state[5]=-0.7616*pink_state[5]-w*0.0168980
        return sum(pink_state[:6])+pink_state[6]+w*0.5362
    for i in range(frames):
        t=i/rate
        w=rng.random()*2-1
        if kind=="pink":
            v=pink_noise(w)*0.23
            l=v;r=v
        elif kind=="binaural":
            # A quiet stereo carrier with a 6 Hz interaural difference.
            # This is an audio effect only; no cognitive/medical claims.
            fade=min(1.0,i/(rate*0.5),(frames-i)/(rate*0.5))
            l=0.105*_math.sin(2*_math.pi*220*t)*fade
            r=0.105*_math.sin(2*_math.pi*226*t)*fade
        elif kind=="rain":
            # Soft, layered rainfall: filtered broadband bed, diffuse patter,
            # and rare rounded drops. No sharp transient spikes.
            pink=pink_noise(w)*0.20
            brown=(brown+0.018*w)/1.018
            bed=0.13*pink+0.035*brown
            drop=0.0
            if rng.random()<0.0017:
                drop=0.11*_math.sin(2*_math.pi*rng.uniform(260,520)*t)*_math.exp(-((t*7)%1.0)*4)
            l=bed+drop;r=l
        elif kind=="deep":
            # Original slow evolving pad, gently detuned and filtered.
            swell=0.5+0.5*_math.sin(2*_math.pi*t/8.0)
            l=0.12*swell*_math.sin(2*_math.pi*110*t)+0.035*_math.sin(2*_math.pi*164.8*t)
            r=0.12*swell*_math.sin(2*_math.pi*110.7*t)+0.035*_math.sin(2*_math.pi*165.4*t)
        elif kind=="lofi":
            # Original instrumental loop: soft kick, brushed snare, warm bass,
            # and mellow electric-piano chord voicings (not based on a song).
            beat=t%1.0
            bar=int(t//4)%4
            roots=[110.0,98.0,130.8,87.3]
            root=roots[bar]
            kick=(0.22*_math.exp(-beat*15)*_math.sin(2*_math.pi*(62-25*beat)*t)) if beat<0.24 else 0
            snare=(0.055*rng.uniform(-1,1)*_math.exp(-((beat-0.5)/0.09)**2)) 
            chord=[root*2,root*2.4,root*3,root*3.6]
            keys=sum(0.018*_math.sin(2*_math.pi*f*t)*_math.exp(-((beat-0.02)/0.45)**2) for f in chord)
            bass=0.05*_math.sin(2*_math.pi*root*t)
            l=kick+snare+keys+bass;r=kick+snare+keys*0.94+bass
        elif kind=="cafe":
            # Original soft jazz-room instrumental: mellow seventh chords,
            # upright-bass pulse and brushed texture.
            bar=int(t//3)%4
            roots=[146.83,130.81,174.61,116.54]
            root=roots[bar]
            beat=t%0.75
            chord=[root,root*1.189,root*1.498,root*1.782]
            piano=sum(0.022*_math.sin(2*_math.pi*f*t)*_math.exp(-beat*1.8) for f in chord)
            bass=0.045*_math.sin(2*_math.pi*(root/2)*t)
            brush=0.008*rng.uniform(-1,1)
            l=piano+bass+brush;r=piano*0.96+bass+brush
        else:
            l=r=0
        fade=min(1.0,i/(rate*0.35),(frames-i)/(rate*0.35))
        left.append(max(-0.85,min(0.85,l*fade)))
        right.append(max(-0.85,min(0.85,r*fade)))
    with _wave.open(str(RAW/f"cadence_{filename}.wav"),"wb") as out:
        out.setnchannels(channels);out.setsampwidth(2);out.setframerate(rate)
        buf=bytearray()
        for i in range(frames):
            buf.extend(_struct.pack("<h",int(left[i]*26000)))
            if channels==2: buf.extend(_struct.pack("<h",int(right[i]*26000)))
        out.writeframes(buf)

for _name,_kind in [("pink","pink"),("binaural","binaural"),("rain_ambience","rain"),
                    ("lofi_beats","lofi"),("deep_ambience","deep"),("cafe_jazz","cafe")]:
    _write_audio(_name,_kind)

# Replace the previous single mixed sound grid with clearly separated
# "Special sounds" and "Ambiences" groups.
activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")
start=s.find('        content.addView(section("02  ·  SOUND & AMBIENCE")')
end=s.find('        LinearLayout controls=card();',start)
if start<0 or end<0: raise RuntimeError("Sound section boundaries not found")
sound_ui=r'''        content.addView(section("02  ·  SOUND LIBRARY"),m(-1,-2,0,0,0,8));
        content.addView(txt("Two kinds of audio, kept separate.",11,MUTED,false),m(-1,-2,0,0,0,12));
        String sound=prefs.getString("focus_sound","Off");
        content.addView(section("SPECIAL SOUNDS"),m(-1,-2,0,0,0,6));
        content.addView(txt("Steady sound textures and tones.",10,MUTED,false),m(-1,-2,0,0,0,8));
        addFocusSoundGrid(new String[]{"Binaural beats","Pink noise","White noise","Brown noise"},
            new String[]{"binaural","pink","white","brown"},
            new String[]{"STEREO  ·  6 HZ","SOFT  ·  EVEN","BRIGHT  ·  STEADY","LOW  ·  DEEP"},
            sound,prefs);
        content.addView(section("AMBIENCES"),m(-1,-2,0,14,0,6));
        content.addView(txt("A place-like atmosphere for longer sessions.",10,MUTED,false),m(-1,-2,0,0,0,8));
        addFocusSoundGrid(new String[]{"Rain ambience","Lo-fi beats","Deep ambience","Café jazz"},
            new String[]{"rain_ambience","lofi_beats","deep_ambience","cafe_jazz"},
            new String[]{"SOFT RAINFALL","ORIGINAL INSTRUMENTAL","SLOW EVOLVING PAD","ORIGINAL JAZZ ROOM"},
            sound,prefs);
        content.addView(txt("Binaural beats use separate left/right tones; stereo headphones are needed to hear the difference. Keep volume comfortable. These sounds are for atmosphere, not a proven study or medical treatment.",10,MUTED,false),m(-1,-2,0,7,0,12));
'''
s=s[:start]+sound_ui+s[end:]
# Add reusable sound tile renderer before animateEnvironmentChoice.
helper=r'''    private void addFocusSoundGrid(String[] labels,String[] ids,String[] subtitles,String current,
            android.content.SharedPreferences prefs) {
        for(int row=0;row<2;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                int ix=row*2+col;final String id=ids[ix],label=labels[ix];
                boolean active=current.equals(id);
                LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
                tile.setPadding(dp(10),dp(10),dp(10),dp(11));
                android.graphics.drawable.GradientDrawable surface=bg(active?0xff40334d:0xff26242d,18);
                surface.setStroke(dp(1),active?0xff9478aa:0xff3a3540);tile.setBackground(surface);
                tile.setElevation(dp(3));
                TextView mark=txt(active?"Ⅱ":"▶",11,active?0xffeadcf5:0xffc7b4d9,true);
                mark.setGravity(Gravity.CENTER);mark.setBackground(bg(active?0xff69547b:0xff38313f,18));
                tile.addView(mark,m(dp(30),dp(30),0,0,0,9));
                tile.addView(txt(label,12,WHITE,true));
                tile.addView(txt(subtitles[ix],8,MUTED,true),m(-1,-2,0,4,0,0));
                tile.setOnClickListener(v->{
                    animateEnvironmentChoice(tile,()->{
                        prefs.edit().putString("focus_sound",id).remove("focus_audio_uri").apply();
                        CadenceFocusAudio.playAmbience(this,id);
                        show("focus_environment");
                    });
                });
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
            }
            content.addView(line,m(-1,-2,0,0,0,8));
        }
    }
'''
if 'private void addFocusSoundGrid(' not in s:
    anchor='    private void animateEnvironmentChoice(View view,Runnable after) {'
    if anchor not in s: raise RuntimeError("Sound helper insertion point missing")
    s=s.replace(anchor,helper+anchor,1)

# Lower the default sound level for newly installed and upgraded sessions.
s=s.replace('prefs.getInt("focus_sound_volume",70)','prefs.getInt("focus_sound_volume",38)')
s=s.replace('putInt("focus_sound_volume",70)','putInt("focus_sound_volume",38)')

# Replace audio playback mapping to all supported sound assets.
audio=PKG/"CadenceFocusAudio.java"
audio.write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.net.Uri;

final class CadenceFocusAudio {
    private static MediaPlayer player;
    private static float volume=0.38f;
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
        int id;
        switch(type) {
            case "pink": id=R.raw.cadence_pink;break;
            case "white": id=R.raw.cadence_white;break;
            case "brown": id=R.raw.cadence_brown;break;
            case "binaural": id=R.raw.cadence_binaural;break;
            case "rain_ambience": id=R.raw.cadence_rain_ambience;break;
            case "lofi_beats": id=R.raw.cadence_lofi_beats;break;
            case "deep_ambience": id=R.raw.cadence_deep_ambience;break;
            case "cafe_jazz": id=R.raw.cadence_cafe_jazz;break;
            default: return;
        }
        try {
            MediaPlayer next=MediaPlayer.create(context.getApplicationContext(),id);
            if(next==null)return;
            player=next;next.setAudioStreamType(AudioManager.STREAM_MUSIC);
            next.setVolume(volume,volume);next.setLooping(true);next.start();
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

# Premium scene backdrop: illustrated native drawable, not emoji placeholders.
scene=PKG/"CadenceSceneDrawable.java"
scene.write_text(r'''package com.jeedaily.v3;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.LinearGradient;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.graphics.Rect;
import android.graphics.RectF;

final class CadenceSceneDrawable extends Drawable {
    private final String scene;
    private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
    CadenceSceneDrawable(String scene){this.scene=scene;}
    private void fill(Canvas c,int color){p.setColor(color);p.setStyle(Paint.Style.FILL);p.setShader(null);}
    private void polygon(Canvas c,int color,float... xy){
        fill(c,color);Path path=new Path();path.moveTo(xy[0],xy[1]);
        for(int i=2;i<xy.length;i+=2)path.lineTo(xy[i],xy[i+1]);
        path.close();c.drawPath(path,p);
    }
    private void rect(Canvas c,int color,float l,float t,float r,float b,float radius){
        fill(c,color);c.drawRoundRect(new RectF(l,t,r,b),radius,radius,p);
    }
    @Override public void draw(Canvas c){
        Rect b=getBounds();float w=b.width(),h=b.height();c.save();c.translate(b.left,b.top);
        int top=Color.rgb(24,27,39),bottom=Color.rgb(9,11,17);
        if(scene.equals("Snow mountains")){top=0xff25384a;bottom=0xff0b1722;}
        else if(scene.equals("Rainy sky")){top=0xff263744;bottom=0xff101923;}
        else if(scene.equals("Forest")){top=0xff1e3b34;bottom=0xff0a1714;}
        else if(scene.equals("Library")){top=0xff443326;bottom=0xff17120f;}
        else if(scene.equals("Classroom")){top=0xff3b3a35;bottom=0xff17191b;}
        else if(scene.equals("Ocean dusk")){top=0xff1b3d52;bottom=0xff09131e;}
        else if(scene.equals("Night sky")){top=0xff28213e;bottom=0xff090b16;}
        p.setShader(new LinearGradient(0,0,w,h,top,bottom,Shader.TileMode.CLAMP));c.drawRect(0,0,w,h,p);p.setShader(null);
        if(scene.equals("Snow mountains")){
            polygon(c,0xff30485a,0,h*.72f,w*.18f,h*.30f,w*.36f,h*.72f,w*.56f,h*.24f,w*.82f,h*.72f,w,h*.44f,w,h);
            polygon(c,0xffdce8ed,w*.10f,h*.49f,w*.18f,h*.30f,w*.27f,h*.51f,w*.21f,h*.47f,w*.18f,h*.53f);
            polygon(c,0xffc9d8df,w*.45f,h*.43f,w*.56f,h*.24f,w*.69f,h*.48f,w*.59f,h*.43f,w*.56f,h*.50f);
            rect(c,0x557d9bad,w*.08f,h*.78f,w*.92f,h*.80f,30);
        } else if(scene.equals("Rainy sky")){
            for(int i=0;i<38;i++){float x=(i*73%1000)/1000f*w,y=(i*131%700)/700f*h;fill(c,0x668da9bc);c.drawLine(x,y,x-w*.012f,y+h*.06f,p);}
            rect(c,0x553c5360,w*.08f,h*.60f,w*.92f,h*.64f,24);
        } else if(scene.equals("Forest")){
            for(int i=0;i<9;i++){float x=w*(i+0.5f)/9f;float ht=h*(0.27f+(i%3)*0.07f);polygon(c,i%2==0?0xff1a4a3b:0xff245541,x-w*.12f,h*.78f,x,h*.78f-ht,x+w*.12f,h*.78f);}
            rect(c,0xff0b211a,0,h*.79f,w,h,0);
            fill(c,0x3342a080);c.drawCircle(w*.72f,h*.31f,w*.13f,p);
        } else if(scene.equals("Library")){
            rect(c,0xff251b15,w*.08f,h*.22f,w*.92f,h*.76f,8);
            for(int shelf=0;shelf<3;shelf++){float y=h*(.32f+shelf*.16f);rect(c,0xff8b6747,w*.10f,y,w*.90f,y+h*.012f,1);
                for(int j=0;j<10;j++){float x=w*(.13f+j*.075f);rect(c,new int[]{0xff8b5542,0xffa17c50,0xff586c64,0xff6f5268}[j%4],x,y-h*.09f,x+w*.045f,y,2);}
            }
            rect(c,0xffb28a5a,w*.43f,h*.75f,w*.57f,h*.82f,5);
        } else if(scene.equals("Classroom")){
            rect(c,0xff263b37,w*.12f,h*.17f,w*.88f,h*.57f,7);
            rect(c,0xffa6a08a,w*.16f,h*.21f,w*.84f,h*.52f,3);
            rect(c,0xff6c5841,w*.08f,h*.68f,w*.92f,h*.73f,5);
            for(int i=0;i<4;i++){float x=w*(.16f+i*.18f);rect(c,0xff4a392d,x,h*.76f,x+w*.12f,h*.81f,4);rect(c,0xff876a4e,x+w*.02f,h*.81f,x+w*.10f,h*.86f,3);}
        } else if(scene.equals("Ocean dusk")){
            fill(c,0xffd9a77c);c.drawCircle(w*.72f,h*.36f,w*.09f,p);
            for(int i=0;i<6;i++){fill(c,0x445b9db1);c.drawLine(w*.08f,h*(.62f+i*.045f),w*.92f,h*(.62f+i*.045f),p);}
        } else {
            fill(c,0xffc5b1d9);c.drawCircle(w*.72f,h*.30f,w*.075f,p);
            for(int i=0;i<55;i++){float x=(i*83%1000)/1000f*w,y=(i*47%700)/700f*h;fill(c,0x99ffffff);c.drawCircle(x,y,Math.max(1,w*.0015f),p);}
        }
        c.restore();
    }
    @Override public void setAlpha(int a){}
    @Override public void setColorFilter(android.graphics.ColorFilter f){}
    @Override public int getOpacity(){return android.graphics.PixelFormat.TRANSLUCENT;}
}
''',encoding="utf-8")

# Replace background application with the native scene renderer.
s=activity.read_text(encoding="utf-8")
def _replace_method(src, signature, replacement):
    st=src.find(signature)
    if st<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",st);depth=0
    for i in range(brace,len(src)):
        if src[i]=="{":depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:st]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)
background=r'''    private void applyFocusBackground() {
        try {
            android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String uri=p.getString("focus_wallpaper",null);
            if(uri!=null) {
                java.io.InputStream in=getContentResolver().openInputStream(android.net.Uri.parse(uri));
                android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeStream(in);
                if(in!=null)in.close();
                if(bitmap!=null){shell.setBackground(new android.graphics.drawable.BitmapDrawable(getResources(),bitmap));return;}
            }
            shell.setBackground(new CadenceSceneDrawable(p.getString("focus_theme","Night sky")));
        } catch(Exception ignored) {}
    }'''
s=_replace_method(s,"    private void applyFocusBackground() {",background)
activity.write_text(s,encoding="utf-8")

# Replace the theme list and tile preview with scene names and drawable artwork.
s=activity.read_text(encoding="utf-8")
s=s.replace('String[] themes={"Midnight violet","Deep ocean","Forest dusk","Warm desk","Minimal charcoal","Lavender haze"};',
'''String[] themes={"Snow mountains","Rainy sky","Forest","Library","Classroom","Ocean dusk","Night sky"};''')
# Use a 2-column grid with 4 rows, including the 7th theme.
s=s.replace('for(int row=0;row<3;row++){','for(int row=0;row<4;row++){',1)
s=s.replace('int ix=row*2+col;final String theme=themes[ix];','int ix=row*2+col;if(ix>=themes.length)continue;final String theme=themes[ix];',1)
old_preview='''android.graphics.drawable.GradientDrawable art=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{top[ix],bottom[ix]});
                art.setCornerRadius(dp(12));preview.setBackground(art);
                TextView symbol=txt(new String[]{"✦","≈","❋","☼","◌","✧"}[ix],29,0xfff2e6ff,true);
                symbol.setGravity(Gravity.CENTER);preview.addView(symbol,new android.widget.FrameLayout.LayoutParams(-1,-1));'''
new_preview='''preview.setBackground(new CadenceSceneDrawable(theme));'''
if old_preview not in s: raise RuntimeError("Theme preview block not found")
s=s.replace(old_preview,new_preview,1)
# Keep the theme tiles as visual scenes; no decorative glyphs.
activity.write_text(s,encoding="utf-8")

print("Cadence sound library v2 and native scene themes generated.")

print("Focus environment redesign applied; built-in ambience WAV assets generated.")
