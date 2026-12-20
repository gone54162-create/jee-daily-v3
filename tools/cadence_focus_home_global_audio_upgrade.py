from pathlib import Path
import math, random, re, struct, urllib.request, wave, io

ROOT=Path(".")
PKG=ROOT/"app/src/main/java/com/jeedaily/v3"
RAW=ROOT/"app/src/main/res/raw"
RAW.mkdir(parents=True,exist_ok=True)
activity=PKG/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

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

def replace_regex_method(src, pattern, replacement):
    m=re.search(pattern,src)
    if not m: raise RuntimeError("Missing method pattern "+pattern)
    brace=src.find("{",m.start());depth=0
    for i in range(brace,len(src)):
        if src[i]=="{":depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:m.start()]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+pattern)

def download(url, filename, min_bytes=20000):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 CadenceAndroidBuild/1.0"})
    with urllib.request.urlopen(req,timeout=45) as response:
        data=response.read()
    if len(data)<min_bytes: raise RuntimeError("Audio download too small: "+url+" ("+str(len(data))+")")
    (RAW/filename).write_bytes(data)
    return len(data)

def download_pixabay(page, filename):
    req=urllib.request.Request(page,headers={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/125 Safari/537.36"})
    with urllib.request.urlopen(req,timeout=45) as response:
        html=response.read().decode("utf-8","ignore")
    html=html.replace("\\/","/")
    urls=re.findall(r'https://cdn\.pixabay\.com/audio/[A-Za-z0-9_./%-]+\.mp3(?:\?[A-Za-z0-9_=&%-]+)?',html)
    urls=list(dict.fromkeys(urls))
    if not urls:
        # Some page versions store the source as a JSON escaped audio URL.
        urls=re.findall(r'https?:\\?/\\?/cdn\.pixabay\.com\\?/audio\\?/[^"\'<> ]+?\.mp3',html)
        urls=[u.replace("\\/","/") for u in urls]
    if not urls: raise RuntimeError("Could not resolve the preview MP3 from Pixabay page: "+page)
    # The first embedded audio URL is the track preview; avoid thumbnail/video media.
    return download(urls[0],filename,50000)

# CC0 loops from Mildly Useless. The pages publish direct WAV assets and CC0 1.0 terms.
# These are real recordings/sound loops, not generated low-frequency placeholders.
for url,name in [
 ("https://mildlyuseless.com/res/sfx/ambience/ambience-rain-loop.wav","cadence_rain_ambience.wav"),
 ("https://mildlyuseless.com/res/sfx/ambience/ambience-wind-loop.wav","cadence_wind_ambience.wav"),
 ("https://mildlyuseless.com/res/sfx/ambience/ambience-brown-noise-loop.wav","cadence_brown.wav"),
 ("https://mildlyuseless.com/res/sfx/ambience/ambience-cafe-murmur-loop.wav","cadence_cafe_murmur.wav")
]:
    download(url,name,30000)

# Remove legacy generated files with the same Android resource names before adding the CC0 M4A files.
for stem in ("cadence_jazz_beats","cadence_lofi_beats"):
    for ext in (".wav",".mp3",".m4a"):
        stale=RAW/(stem+ext)
        if stale.exists(): stale.unlink()

# Download CC0 instrumental tracks.
download("https://wsos.app/media/music/dusty-piano-daydream.m4a","cadence_jazz_beats.m4a",50000)
download("https://wsos.app/media/music/rain-window-notes.m4a","cadence_lofi_beats.m4a",50000)

# Clean, correctly scaled noise generators. The noise colours have distinct spectra;
# binaural is stereo with a 6 Hz interaural frequency difference.
RATE=44100
SECONDS=24
def write_noise(name,kind):
    rng=random.Random({"white":8101,"pink":8102}[kind])
    n=RATE*SECONDS
    data=bytearray()
    state=[0.0]*7
    for i in range(n):
        w=rng.uniform(-1.0,1.0)
        if kind=="white":
            x=w*0.16
        else:
            state[0]=0.99886*state[0]+w*0.0555179
            state[1]=0.99332*state[1]+w*0.0750759
            state[2]=0.96900*state[2]+w*0.1538520
            state[3]=0.86650*state[3]+w*0.3104856
            state[4]=0.55000*state[4]+w*0.5329522
            state[5]=-0.7616*state[5]-w*0.0168980
            y=sum(state[:6])+state[6]+w*0.5362
            state[6]=w*0.115926
            x=y*0.045
        # Equal-power seam crossfade over the last 1.2 seconds.
        fade=int(RATE*1.2)
        if i>=n-fade:
            t=(i-(n-fade))/fade
            x*=math.cos(t*math.pi/2)
        data.extend(struct.pack("<h",int(max(-0.25,min(0.25,x))*32767)))
    with wave.open(str(RAW/f"cadence_{name}.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(data)

write_noise("white","white")
write_noise("pink","pink")

def write_binaural():
    n=RATE*SECONDS;data=bytearray()
    # Comfortable carrier tones with a 6 Hz difference. No pulsing sub-bass.
    for i in range(n):
        t=i/RATE
        env=1.0
        fade=int(RATE*1.2)
        if i<fade:env=math.sin((i/fade)*math.pi/2)
        elif i>=n-fade:env=math.cos(((i-(n-fade))/fade)*math.pi/2)
        left=math.sin(2*math.pi*220*t)*0.11*env
        right=math.sin(2*math.pi*226*t)*0.11*env
        data.extend(struct.pack("<hh",int(left*32767),int(right*32767)))
    with wave.open(str(RAW/"cadence_binaural.wav"),"wb") as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(data)
write_binaural()

# Keep only one final audio player implementation; earlier build stages used to overwrite
# the 8-sound mapping with a legacy 3-sound class.
(PKG/"CadenceFocusAudio.java").write_text(r'''package com.jeedaily.v3;
import android.content.Context;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.net.Uri;

final class CadenceFocusAudio {
    private static MediaPlayer player;
    private static String playing="";
    private static float volume=0.34f;
    private CadenceFocusAudio(){}
    static synchronized void stop(){
        MediaPlayer old=player;player=null;playing="";
        if(old!=null){
            try{old.setOnCompletionListener(null);old.setOnErrorListener(null);old.stop();}catch(Exception ignored){}
            try{old.release();}catch(Exception ignored){}
        }
    }
    private static float outputVolume(){
        float boost="wind_ambience".equals(playing)?1.75f:
            ("white".equals(playing)?1.40f:1.0f);
        return Math.min(1.0f,volume*boost);
    }
    static synchronized void setVolume(float value){
        volume=Math.max(0f,Math.min(0.75f,value));
        if(player!=null)try{float out=outputVolume();player.setVolume(out,out);}catch(Exception ignored){}
    }
    static synchronized void playAmbience(Context context,String type){
        if(type==null||type.isEmpty()||"Off".equalsIgnoreCase(type)){stop();return;}
        if(type.equals(playing)&&player!=null)try{if(player.isPlaying())return;}catch(Exception ignored){}
        int id;
        switch(type){
            case "pink": id=R.raw.cadence_pink;break;
            case "white": id=R.raw.cadence_white;break;
            case "brown": id=R.raw.cadence_brown;break;
            case "binaural": id=R.raw.cadence_binaural;break;
            case "rain_ambience": id=R.raw.cadence_rain_ambience;break;
            case "wind_ambience": id=R.raw.cadence_wind_ambience;break;
            case "jazz_beats": id=R.raw.cadence_jazz_beats;break;
            case "lofi_beats": id=R.raw.cadence_lofi_beats;break;
            default: stop();return;
        }
        stop();
        try{
            MediaPlayer next=MediaPlayer.create(context.getApplicationContext(),id);
            if(next==null)return;
            player=next;playing=type;
            float out=outputVolume();next.setVolume(out,out);
            next.setLooping(true);
            next.setOnErrorListener((mp,what,extra)->{synchronized(CadenceFocusAudio.class){if(player==mp)stop();}return true;});
            next.start();
        }catch(Exception e){stop();}
    }
    static synchronized void playFile(Context context,Uri uri){
        stop();
        try{
            MediaPlayer next=new MediaPlayer();player=next;playing="custom";
            next.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build());
            next.setDataSource(context.getApplicationContext(),uri);
            next.setVolume(volume,volume);
            next.setOnPreparedListener(mp->{synchronized(CadenceFocusAudio.class){if(player==mp){mp.setLooping(true);mp.start();}}});
            next.setOnErrorListener((mp,what,extra)->{synchronized(CadenceFocusAudio.class){if(player==mp)stop();}return true;});
            next.prepareAsync();
        }catch(Exception e){stop();}
    }
}
''',encoding="utf-8")

# Rebuild the Focus page: only the daily focus card, Screen Time card and floating Start Focus window.
focus=r'''    private void renderFocus() {
        content.setPadding(dp(20),dp(18),dp(20),dp(24));
        LinearLayout mast=new LinearLayout(this);mast.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout brand=new LinearLayout(this);brand.setOrientation(LinearLayout.VERTICAL);
        brand.addView(txt("CADENCE",11,0xffc9b5df,true));
        brand.addView(txt("YOUR DAILY RHYTHM",9,MUTED,true),m(-1,-2,0,3,0,0));
        mast.addView(brand,new LinearLayout.LayoutParams(0,-2,1));
        mast.addView(txt(new java.text.SimpleDateFormat("EEE  ·  d MMM",java.util.Locale.getDefault()).format(new java.util.Date()).toUpperCase(java.util.Locale.ROOT),10,MUTED,true));
        content.addView(mast,m(-1,-2,0,0,0,20));
        content.addView(txt("Focus",29,WHITE,true));
        content.addView(txt("One task. One session. Your pace.",12,MUTED,false),m(-1,-2,0,4,0,15));

        long done=CadenceStore.currentFocusMs(this),goal=6L*60L*60L*1000L;
        float progress=Math.max(0f,Math.min(1f,done/(float)goal));
        LinearLayout focusBox=card();focusBox.setPadding(dp(17),dp(17),dp(17),dp(16));
        android.graphics.drawable.GradientDrawable fb=bg(0xff292332,22);
        fb.setStroke(dp(1),0xff51445e);focusBox.setBackground(fb);focusBox.setElevation(dp(3));
        LinearLayout focusTop=new LinearLayout(this);focusTop.setGravity(Gravity.CENTER_VERTICAL);
        focusTop.addView(txt("◉  FOCUS PROGRESS",10,0xffd8c4ea,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView goalChip=txt("DAILY GOAL  ·  6H",8,0xffd8c4ea,true);
        goalChip.setPadding(dp(9),dp(6),dp(9),dp(6));goalChip.setBackground(bg(0xff40364a,16));
        focusTop.addView(goalChip);focusBox.addView(focusTop);
        android.widget.FrameLayout gauge=new android.widget.FrameLayout(this);
        FocusProgressView ring=new FocusProgressView(this);ring.setProgress(progress);
        gauge.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(160),dp(160),Gravity.CENTER));
        LinearLayout centre=new LinearLayout(this);centre.setOrientation(LinearLayout.VERTICAL);centre.setGravity(Gravity.CENTER);
        centre.addView(txt("FOCUS TODAY",9,MUTED,true));
        TextView value=txt(formatDuration(done),27,WHITE,true);value.setGravity(Gravity.CENTER);
        centre.addView(value,m(-1,-2,0,5,0,3));
        centre.addView(txt(Math.round(progress*100)+"% COMPLETE",9,0xffd6c4e7,true));
        gauge.addView(centre,new android.widget.FrameLayout.LayoutParams(-1,-1));
        focusBox.addView(gauge,m(-1,dp(174),0,5,0,5));
        android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        bar.setMax(1000);bar.setProgress((int)(progress*1000));
        if(Build.VERSION.SDK_INT>=21){bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffc6a6e8));bar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff49404f));}
        focusBox.addView(bar,m(-1,dp(6),0,4,0,7));
        focusBox.addView(txt(done>=goal?"Daily focus target reached.":formatDuration(goal-done)+" remaining to your daily target.",10,MUTED,false));
        content.addView(focusBox,m(-1,-2,0,0,0,13));

        LinearLayout screen=card();screen.setOrientation(LinearLayout.HORIZONTAL);screen.setGravity(Gravity.CENTER_VERTICAL);
        screen.setPadding(dp(15),dp(14),dp(15),dp(14));
        android.graphics.drawable.GradientDrawable sb=bg(0xff22212a,18);
        sb.setStroke(dp(1),0xff3c3744);screen.setBackground(sb);screen.setElevation(dp(2));
        LinearLayout screenText=new LinearLayout(this);screenText.setOrientation(LinearLayout.VERTICAL);
        screenText.addView(txt("▥  SCREEN TIME",9,0xffd0c0e0,true));
        screenText.addView(txt(hasUsageAccess()?compactUsage(todayUsageTotal()):"Connect Usage Access",22,WHITE,true),m(-1,-2,0,5,0,2));
        screenText.addView(txt("TODAY  ·  APP FOREGROUND TIME  ·  VIEW BREAKDOWN",8,MUTED,true));
        screen.addView(screenText,new LinearLayout.LayoutParams(0,-2,1));
        TextView arrow=txt("↗",21,0xffd4c2e7,true);arrow.setGravity(Gravity.CENTER);
        arrow.setBackground(bg(0xff393342,18));screen.addView(arrow,m(dp(38),dp(38),8,0,0,0));
        screen.setOnClickListener(v->{CadenceUiSounds.play(this,"page");show("screen_time");});
        content.addView(screen,m(-1,-2,0,0,0,17));

        LinearLayout startPanel=card();startPanel.setPadding(dp(17),dp(17),dp(17),dp(17));
        android.graphics.drawable.GradientDrawable startBg=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            new int[]{0xff514063,0xff332b40,0xff24202c});
        startBg.setCornerRadius(dp(23));startBg.setStroke(dp(1),0xff76638c);
        startPanel.setBackground(startBg);startPanel.setElevation(dp(13));startPanel.setTranslationZ(dp(5));
        startPanel.addView(txt("✦  READY WHEN YOU ARE",9,0xffe0ccef,true));
        startPanel.addView(txt(CadenceStore.sessionRunning(this)?"Your session is already running.":"Make the next hour count.",18,WHITE,true),m(-1,-2,0,7,0,4));
        startPanel.addView(txt("Choose Pomodoro, Timer or Stopwatch. Your Focus space is ready.",10,0xffc9bfd1,false),m(-1,-2,0,0,0,13));
        Button start=button(CadenceStore.sessionRunning(this)?"Return to active Focus":"Start Focus  ↗");
        start.setTextSize(15);startPanel.addView(start,m(-1,dp(54),0,0,0,0));
        start.setOnClickListener(v->{CadenceUiSounds.play(this,"start");if(CadenceStore.sessionRunning(this))show("active_focus");else showSessionSheet();});
        content.addView(startPanel,m(-1,-2,0,0,0,14));
        startPanel.setAlpha(0f);startPanel.setTranslationY(dp(18));startPanel.setScaleX(0.985f);startPanel.setScaleY(0.985f);
        startPanel.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f)
            .setDuration(420).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
    }'''
s=replace_method(s,"    private void renderFocus() {",focus)

# The home Focus screen and the Screen Time page now share the exact same event-based total.
if "private long todayUsageTotal()" not in s:
    anchor="    private String appCategory(String pkg) {"
    helper=r'''
    private long todayUsageTotal() {
        java.util.Calendar day=java.util.Calendar.getInstance();
        day.set(java.util.Calendar.HOUR_OF_DAY,0);day.set(java.util.Calendar.MINUTE,0);
        day.set(java.util.Calendar.SECOND,0);day.set(java.util.Calendar.MILLISECOND,0);
        long total=0L;
        java.util.Map<String,Long> values=readForegroundUsage(day.getTimeInMillis(),System.currentTimeMillis());
        for(Long value:values.values())if(value!=null&&value>0)total+=value;
        return total;
    }
'''
    if anchor not in s: raise RuntimeError("Category helper anchor missing")
    s=s.replace(anchor,helper+"\n"+anchor,1)

# Apply the selected scene/custom wallpaper to the app shell on every page, not just Focus.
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
        } catch(Exception ignored) {
            if(shell!=null)shell.setBackground(new CadenceSceneDrawable("Night sky"));
        }
    }'''
if "private void applyFocusBackground()" in s:
    s=replace_method(s,"    private void applyFocusBackground() {",background)
else:
    anchor="    private void renderFocus() {"
    s=s.replace(anchor,background+"\n"+anchor,1)

# Replace the focus-only condition in show() with an unconditional app-shell background.
s=re.sub(r'if\s*\(\s*target\.equals\("focus"\)\s*\|\|\s*target\.equals\("active_focus"\)\s*\|\|\s*target\.equals\("focus_environment"\)\s*\)\s*applyFocusBackground\(\)\s*;',
         'applyFocusBackground();',s)
# Some earlier versions only applied it to Focus; replace that variant too.
s=s.replace('if(target.equals("focus")) applyFocusBackground();','applyFocusBackground();')

# Make bottom navigation a set of small boxed symbol + annotation tiles.
nav=r'''    private void addNav(String label,String dest) {
        String symbol="focus".equals(dest)?"◉":("schedule".equals(dest)?"▦":"⊘");
        String caption="focus".equals(dest)?"FOCUS":("schedule".equals(dest)?"SCHEDULE":"BLOCKS");
        boolean active=page.equals(dest);
        LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
        tile.setGravity(Gravity.CENTER);tile.setPadding(dp(5),dp(5),dp(5),dp(4));
        android.graphics.drawable.GradientDrawable surface=bg(active?0xff40364a:0xff211f27,15);
        if(active)surface.setStroke(dp(1),0xff79648d);
        tile.setBackground(surface);tile.setElevation(active?dp(3):dp(1));
        TextView icon=txt(symbol,18,active?0xffeadcf5:0xffaaa1b1,true);
        icon.setGravity(Gravity.CENTER);tile.addView(icon,m(-1,dp(22),0,0,0,1));
        TextView title=txt(caption,8,active?0xffeadcf5:0xffaaa1b1,true);
        title.setGravity(Gravity.CENTER);tile.addView(title,m(-1,dp(13),0,0,0,0));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(52),1);
        lp.setMargins(dp(4),0,dp(4),0);nav.addView(tile,lp);
        tile.setOnClickListener(v->{CadenceUiSounds.play(this,"page");show(dest);});
    }'''
s=replace_regex_method(s,r'private\s+void\s+addNav\s*\([^)]*\)\s*\{',nav)

# Rebuild the environment picker with separate special-sound and ambience sections.
environment=r'''    private void renderFocusEnvironment() {
        content.setPadding(dp(18),dp(18),dp(18),dp(24));
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean inSession=CadenceStore.sessionRunning(this);
        content.addView(txt("CADENCE  /  FOCUS ENVIRONMENT",9,0xffd2c0e0,true),m(-1,-2,0,0,0,8));
        content.addView(txt("Build your atmosphere.",25,WHITE,true));
        content.addView(txt("Your selected scene and sound follow you throughout Cadence.",11,MUTED,false),m(-1,-2,0,5,0,16));

        content.addView(section("01  ·  SCENES"),m(-1,-2,0,0,0,8));
        String[] themes={"Snow mountains","Rainy sky","Forest","Library","Classroom","Ocean dusk","Night sky"};
        String current=prefs.getString("focus_theme","Night sky");
        String custom=prefs.getString("focus_wallpaper",null);
        LinearLayout sceneGrid=new LinearLayout(this);sceneGrid.setOrientation(LinearLayout.VERTICAL);
        for(int row=0;row<4;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                int ix=row*2+col;if(ix>=themes.length)continue;
                String theme=themes[ix];boolean active=custom==null&&current.equals(theme);
                LinearLayout tile=card();tile.setPadding(dp(7),dp(7),dp(7),dp(9));
                android.graphics.drawable.GradientDrawable surface=bg(active?0xff443650:0xff25232c,16);
                if(active)surface.setStroke(dp(1),0xffa58ab9);
                tile.setBackground(surface);tile.setElevation(dp(2));
                android.widget.FrameLayout preview=new android.widget.FrameLayout(this);
                preview.setBackground(new CadenceSceneDrawable(theme));
                TextView tick=txt(active?"✓":"",11,WHITE,true);tick.setGravity(Gravity.CENTER);
                tick.setBackground(bg(active?0xff7b6392:0x00000000,18));
                android.widget.FrameLayout.LayoutParams tp=new android.widget.FrameLayout.LayoutParams(dp(25),dp(25),Gravity.TOP|Gravity.RIGHT);
                preview.addView(tick,tp);
                tile.addView(preview,m(-1,dp(78),0,0,0,7));
                tile.addView(txt(theme,11,WHITE,true));
                tile.addView(txt(active?"APPLIED":"TAP TO APPLY",8,active?0xffe3d1f2:MUTED,true),m(-1,-2,0,3,0,0));
                tile.setOnClickListener(v->{animateEnvironmentChoice(tile,()->{prefs.edit().putString("focus_theme",theme).remove("focus_wallpaper").apply();show("focus_environment");});});
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
            }
            sceneGrid.addView(line,m(-1,-2,0,0,0,9));
        }
        content.addView(sceneGrid,m(-1,-2,0,0,0,11));
        LinearLayout own=card();own.setOrientation(LinearLayout.HORIZONTAL);own.setGravity(Gravity.CENTER_VERTICAL);
        own.addView(txt("▧",23,0xffd8c5e9,true),m(dp(38),dp(40),0,0,0,0));
        LinearLayout ownText=new LinearLayout(this);ownText.setOrientation(LinearLayout.VERTICAL);
        ownText.addView(txt("Use your own wallpaper",12,WHITE,true));
        ownText.addView(txt(custom==null?"Choose an image from your device":"Custom image is active",9,MUTED,false),m(-1,-2,0,3,0,0));
        own.addView(ownText,new LinearLayout.LayoutParams(0,-2,1));
        own.addView(txt("↗",18,0xffd8c5e9,true));
        own.setOnClickListener(v->{Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);pick.addCategory(Intent.CATEGORY_OPENABLE);pick.setType("image/*");startActivityForResult(pick,4101);});
        content.addView(own,m(-1,-2,0,0,0,15));

        String selected=prefs.getString("focus_sound","Off");
        if("Rain ambience".equals(selected))selected="rain_ambience";
        if("White noise".equals(selected))selected="white";
        if("Brown noise".equals(selected))selected="brown";
        prefs.edit().putString("focus_sound",selected).apply();
        content.addView(section("02  ·  SPECIAL SOUNDS"),m(-1,-2,0,0,0,7));
        content.addView(txt("Steady sound textures. Binaural beats require stereo headphones.",10,MUTED,false),m(-1,-2,0,0,0,8));
        addCadenceSoundGrid(new String[]{"Pink noise","White noise","Brown noise","Binaural beats"},
            new String[]{"pink","white","brown","binaural"},
            new String[]{"Soft balanced spectrum","Full-spectrum steady hiss","Deep low-frequency texture","Stereo 220 / 226 Hz tones"},selected);
        content.addView(section("03  ·  AMBIENCES"),m(-1,-2,0,7,0,7));
        content.addView(txt("Natural spaces and instrumental background.",10,MUTED,false),m(-1,-2,0,0,0,8));
        addCadenceSoundGrid(new String[]{"Rain ambience","Windy weather","Jazz beats","Lo-fi beats"},
            new String[]{"Soft continuous rainfall","Open-air wind and slow gusts","Relaxed jazz instrumental","Mellow study instrumental"},
            new String[]{"rain_ambience","wind_ambience","jazz_beats","lofi_beats"},selected);

        LinearLayout controls=card();controls.setBackground(bg(0xff25232c,17));
        LinearLayout controlHead=new LinearLayout(this);controlHead.setGravity(Gravity.CENTER_VERTICAL);
        controlHead.addView(txt("PLAYBACK",9,0xffd2c0e0,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView stop=txt("■  STOP",9,0xffffc7d2,true);controlHead.addView(stop);controls.addView(controlHead);
        stop.setOnClickListener(v->{CadenceFocusAudio.stop();prefs.edit().putString("focus_sound","Off").remove("focus_audio_uri").apply();show("focus_environment");});
        SeekBar volume=new SeekBar(this);volume.setMax(75);volume.setProgress(prefs.getInt("focus_sound_volume",34));
        CadenceFocusAudio.setVolume(volume.getProgress()/100f);
        volume.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
            public void onProgressChanged(SeekBar b,int value,boolean user){if(user){prefs.edit().putInt("focus_sound_volume",value).apply();CadenceFocusAudio.setVolume(value/100f);}}
            public void onStartTrackingTouch(SeekBar b){}
            public void onStopTrackingTouch(SeekBar b){}
        });
        controls.addView(txt("VOLUME  ·  KEEP IT COMFORTABLE",8,MUTED,true),m(-1,-2,0,10,0,0));
        controls.addView(volume,m(-1,-2,0,0,0,0));
        content.addView(controls,m(-1,-2,0,10,0,13));
        content.addView(backButton(inSession?"Return to active Focus":"Back to Focus",inSession?"active_focus":"focus"),m(-1,dp(50),0,0,0,0));
    }
    private void addCadenceSoundGrid(String[] names,String[] ids,String[] descriptions,String selected) {
        LinearLayout grid=new LinearLayout(this);grid.setOrientation(LinearLayout.VERTICAL);
        for(int row=0;row<2;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                int ix=row*2+col;String id=ids[ix];boolean active=id.equals(selected);
                LinearLayout tile=card();tile.setPadding(dp(11),dp(12),dp(11),dp(12));
                android.graphics.drawable.GradientDrawable surface=bg(active?0xff443650:0xff24222a,17);
                if(active)surface.setStroke(dp(1),0xffa58ab9);
                tile.setBackground(surface);tile.setElevation(dp(2));
                LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);
                TextView symbol=txt(new String[]{"◌","〰","≋","◉"}[ix],20,active?0xffe5d5f3:0xffb7a9c5,true);
                symbol.setGravity(Gravity.CENTER);symbol.setBackground(bg(active?0xff5a456c:0xff36313d,14));
                top.addView(symbol,m(dp(34),dp(34),0,0,8,0));
                top.addView(txt(names[ix],11,WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
                tile.addView(top);
                tile.addView(txt(descriptions[ix],9,MUTED,false),m(-1,-2,0,8,0,7));
                tile.addView(txt(active?"NOW PLAYING":"TAP TO PLAY",8,active?0xffdfc8f1:MUTED,true));
                tile.setOnClickListener(v->{animateEnvironmentChoice(tile,()->{
                    prefsSound(id);CadenceFocusAudio.playAmbience(this,id);show("focus_environment");
                });});
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(8),1));
            }
            grid.addView(line,m(-1,-2,0,0,0,8));
        }
        content.addView(grid,m(-1,-2,0,0,0,9));
    }
    private void prefsSound(String id) {
        getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_sound",id).remove("focus_audio_uri").apply();
    }'''
s=replace_method(s,"    private void renderFocusEnvironment() {",environment)

# Re-apply the selected sound when returning from Android settings or activity recreation.
if "private void restoreSelectedFocusSound()" not in s:
    helper=r'''
    private void restoreSelectedFocusSound() {
        try {
            android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String uri=p.getString("focus_audio_uri",null);
            String sound=p.getString("focus_sound","Off");
            CadenceFocusAudio.setVolume(p.getInt("focus_sound_volume",34)/100f);
            if(uri!=null&&!uri.isEmpty())CadenceFocusAudio.playFile(this,android.net.Uri.parse(uri));
            else CadenceFocusAudio.playAmbience(this,sound);
        }catch(Exception ignored){}
    }
'''
    anchor="    private void renderFocusEnvironment() {"
    s=s.replace(anchor,helper+"\n"+anchor,1)
# Replace base lifecycle method, which previously rebuilt page but did not restore audio.
s=replace_regex_method(s,r'@Override\s+protected\s+void\s+onResume\s*\(\s*\)\s*\{',
'''    @Override protected void onResume() {
        super.onResume();
        if(content!=null)show(page);
        restoreSelectedFocusSound();
    }''')

activity.write_text(s,encoding="utf-8")
print("Cadence focus home, app-wide scenes, eight-sound playback and real audio assets applied.")
