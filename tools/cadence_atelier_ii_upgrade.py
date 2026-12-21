from pathlib import Path
import re, urllib.request

PKG=Path("app/src/main/java/com/jeedaily/v3")
RAW=Path("app/src/main/res/drawable-nodpi")
RAW.mkdir(parents=True,exist_ok=True)
# Unsplash-hosted photographs, used as bundled in-app thumbnails/backgrounds.
photos={
 "cadence_scene_aurora":"photo-1470770841072-f978cf4d019e",
 "cadence_scene_forest":"photo-1448375240586-882707db888b",
 "cadence_scene_night":"photo-1475274047050-1d0c0975c63e",
 "cadence_scene_ocean":"photo-1500375592092-40eb2168fd21",
 "cadence_scene_mountain":"photo-1464822759023-fed622ff2c3b",
 "cadence_scene_desk":"photo-1498050108023-c5249f4df085",
 "cadence_audio_rain":"photo-1519692933481-e162a57d6721",
 "cadence_audio_cafe":"photo-1501339847302-ac426a4a7cbb",
 "cadence_audio_lofi":"photo-1497366206548-37526070297c",
 "cadence_audio_jazz":"photo-1511192336575-5a79af67a629",
 "cadence_audio_wind":"photo-1470252649378-9c29740c9fa8",
 "cadence_audio_noise":"photo-1518837695005-2083093ee35b",
}
for name,pid in photos.items():
    candidates=[pid,"photo-1500530855697-b586d89ba3ee"]
    data=None
    last_error=None
    for candidate in candidates:
        url=f"https://images.unsplash.com/{candidate}?fit=crop&w=720&q=82&fm=jpg"
        req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 CadenceAndroid/1.0"})
        try:
            with urllib.request.urlopen(req,timeout=40) as response: data=response.read()
            if len(data)>=12000 and data[:3]==b'\xff\xd8\xff': break
            data=None
        except Exception as error:
            last_error=error
    if data is None: raise RuntimeError("Could not download photo "+name+": "+str(last_error))
    (RAW/(name+".jpg")).write_bytes(data)

p=PKG/"CadenceActivity.java"
s=p.read_text(encoding="utf-8")
def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise RuntimeError("Missing method "+signature)
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise RuntimeError("Unclosed method "+signature)

# Image-backed themes and sound artwork, with the established Cadence palette.
env=r'''    private int cadenceImage(String name) {
        return getResources().getIdentifier(name,"drawable",getPackageName());
    }
    private android.widget.ImageView cadenceArtwork(String name,int radius) {
        android.widget.ImageView image=new android.widget.ImageView(this);
        image.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
        int id=cadenceImage(name);
        if(id!=0)image.setImageResource(id);
        android.graphics.drawable.GradientDrawable clip=bg(0xff211b29,radius);
        image.setBackground(clip);image.setClipToOutline(true);
        return image;
    }
    private void renderFocusEnvironment() {
        content.setPadding(dp(18),dp(16),dp(18),dp(25));
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        boolean inSession=CadenceStore.sessionRunning(this);
        content.addView(txt("CADENCE  /  FOCUS ENVIRONMENT",9,0xffcbb8df,true),m(-1,-2,0,0,0,7));
        content.addView(txt("Shape your space.",27,WHITE,true));
        content.addView(txt("A quieter visual space. A soundscape that stays out of your way.",11,MUTED,false),m(-1,-2,0,5,0,18));

        content.addView(section("SCENES  ·  CHOOSE A BACKGROUND"),m(-1,-2,0,0,0,9));
        String[] sceneNames={"Aurora","Forest canopy","Midnight sky","Ocean dusk","Mountain mist","Study desk"};
        String[] sceneIds={"aurora","forest","night","ocean","mountain","desk"};
        String current=prefs.getString("focus_theme","Night sky");
        String[] oldNames={"Snow mountains","Rainy sky","Forest","Library","Classroom","Ocean dusk","Night sky"};
        String[] oldIds={"mountain","aurora","forest","desk","desk","ocean","night"};
        for(int i=0;i<oldNames.length;i++)if(oldNames[i].equals(current))current=sceneNames[java.util.Arrays.asList(sceneIds).indexOf(oldIds[i])];
        int selectedScene=java.util.Arrays.asList(sceneNames).indexOf(current);
        String custom=prefs.getString("focus_wallpaper",null);
        LinearLayout sceneGrid=new LinearLayout(this);sceneGrid.setOrientation(LinearLayout.VERTICAL);
        for(int row=0;row<3;row++){
            LinearLayout line=new LinearLayout(this);line.setOrientation(LinearLayout.HORIZONTAL);
            for(int col=0;col<2;col++){
                int ix=row*2+col;final String id=sceneIds[ix],label=sceneNames[ix];
                boolean active=custom==null&&selectedScene==ix;
                LinearLayout tile=new LinearLayout(this);tile.setOrientation(LinearLayout.VERTICAL);
                tile.setPadding(dp(6),dp(6),dp(6),dp(9));
                android.graphics.drawable.GradientDrawable surface=bg(active?0xff34283f:0xff211e27,17);
                if(active)surface.setStroke(dp(1.4f),0xffa98ac8);
                tile.setBackground(surface);tile.setElevation(dp(active?4:1));
                android.widget.FrameLayout imageFrame=new android.widget.FrameLayout(this);
                android.widget.ImageView art=cadenceArtwork("cadence_scene_"+id,14);
                imageFrame.addView(art,new android.widget.FrameLayout.LayoutParams(-1,-1));
                View shade=new View(this);
                shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.BOTTOM_TOP,
                    new int[]{0xd9000000,0x00000000,0x22000000}));
                imageFrame.addView(shade,new android.widget.FrameLayout.LayoutParams(-1,-1));
                TextView state=txt(active?"✓  SELECTED":"",9,WHITE,true);
                state.setPadding(dp(8),dp(5),dp(8),dp(5));state.setBackground(bg(active?0xff795b92:0x00000000,16));
                android.widget.FrameLayout.LayoutParams badge=new android.widget.FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.RIGHT);
                badge.setMargins(dp(6),dp(6),dp(6),0);imageFrame.addView(state,badge);
                TextView caption=txt(label,12,WHITE,true);
                android.widget.FrameLayout.LayoutParams cp=new android.widget.FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);
                cp.setMargins(dp(9),0,dp(5),dp(9));imageFrame.addView(caption,cp);
                tile.addView(imageFrame,m(-1,dp(142),0,0,0,0));
                tile.setOnClickListener(v->{
                    animateEnvironmentChoice(tile,()->{
                        prefs.edit().putString("focus_theme",label).remove("focus_wallpaper").apply();
                        show("focus_environment");
                    });
                });
                line.addView(tile,new LinearLayout.LayoutParams(0,-2,1f));
                if(col==0)line.addView(new View(this),new LinearLayout.LayoutParams(dp(9),1));
            }
            sceneGrid.addView(line,m(-1,-2,0,0,0,9));
        }
        content.addView(sceneGrid,m(-1,-2,0,0,0,9));
        LinearLayout customTile=card();customTile.setOrientation(LinearLayout.HORIZONTAL);customTile.setGravity(Gravity.CENTER_VERTICAL);
        customTile.setPadding(dp(13),dp(11),dp(13),dp(11));
        customTile.addView(txt("▧",23,0xffd8c4eb,true),m(dp(38),dp(40),0,0,dp(9),0));
        LinearLayout customCopy=new LinearLayout(this);customCopy.setOrientation(LinearLayout.VERTICAL);
        customCopy.addView(txt("Use your own image",12,WHITE,true));
        customCopy.addView(txt(custom==null?"Choose a photo from your device":"Your wallpaper is active",9,MUTED,false),m(-1,-2,0,3,0,0));
        customTile.addView(customCopy,new LinearLayout.LayoutParams(0,-2,1));
        customTile.addView(txt("›",24,0xffd8c4eb,true));
        customTile.setOnClickListener(v->{Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);pick.addCategory(Intent.CATEGORY_OPENABLE);pick.setType("image/*");startActivityForResult(pick,4101);});
        content.addView(customTile,m(-1,-2,0,2,0,18));

        String selected=prefs.getString("focus_sound","Off");
        if("Rain ambience".equals(selected))selected="rain_ambience";
        if("White noise".equals(selected))selected="white";
        if("Brown noise".equals(selected))selected="brown";
        prefs.edit().putString("focus_sound",selected).apply();
        content.addView(section("SOUND  ·  PICK YOUR BACKGROUND AUDIO"),m(-1,-2,0,0,0,6));
        content.addView(txt("Tap a sound to preview it. Your choice carries into Focus sessions.",10,MUTED,false),m(-1,-2,0,0,0,10));
        addCadenceAudioRows(new String[]{"Rain ambience","Cafe atmosphere","Lo-fi instrumentals","Jazz instrumentals","Wind through trees","Brown noise","Pink noise","White noise"},
            new String[]{"rain_ambience","cafe_murmur","lofi_beats","jazz_beats","wind_ambience","brown","pink","white"},
            new String[]{"Soft rainfall · nature","Low-key room tone","Warm instrumental loops","Relaxed jazz textures","Open-air ambience","Deep, soft noise","Balanced noise texture","Full-spectrum noise"},
            new String[]{"cadence_audio_rain","cadence_audio_cafe","cadence_audio_lofi","cadence_audio_jazz","cadence_audio_wind","cadence_audio_noise","cadence_audio_noise","cadence_audio_noise"},selected);

        LinearLayout playback=card();playback.setOrientation(LinearLayout.VERTICAL);
        playback.setPadding(dp(14),dp(12),dp(14),dp(12));
        LinearLayout head=new LinearLayout(this);head.setGravity(Gravity.CENTER_VERTICAL);
        head.addView(txt("PLAYBACK CONTROL",9,0xffd6c4e8,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView stop=txt("STOP SOUND  ■",9,0xffe2cdeF,true);head.addView(stop);playback.addView(head);
        stop.setOnClickListener(v->{CadenceFocusAudio.stop();prefs.edit().putString("focus_sound","Off").remove("focus_audio_uri").apply();show("focus_environment");});
        SeekBar volume=new SeekBar(this);volume.setMax(75);volume.setProgress(prefs.getInt("focus_sound_volume",34));
        CadenceFocusAudio.setVolume(volume.getProgress()/100f);
        volume.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
            public void onProgressChanged(SeekBar b,int value,boolean user){if(user){prefs.edit().putInt("focus_sound_volume",value).apply();CadenceFocusAudio.setVolume(value/100f);}}
            public void onStartTrackingTouch(SeekBar b){} public void onStopTrackingTouch(SeekBar b){}
        });
        playback.addView(txt("VOLUME",8,MUTED,true),m(-1,-2,0,9,0,0));playback.addView(volume,m(-1,-2,0,0,0,0));
        content.addView(playback,m(-1,-2,0,8,0,13));
        content.addView(backButton(inSession?"Return to active Focus":"Back to Focus",inSession?"active_focus":"focus"),m(-1,dp(50),0,0,0,0));
    }
    private void addCadenceAudioRows(String[] names,String[] ids,String[] subtitles,String[] artNames,String selected) {
        android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
        for(int i=0;i<names.length;i++){
            final String id=ids[i];final int index=i;
            boolean active=id.equals(selected);
            LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(9),dp(8),dp(11),dp(8));
            android.graphics.drawable.GradientDrawable surface=bg(active?0xff352a40:0xff211f27,16);
            if(active)surface.setStroke(dp(1),0xff9b7ab9);
            row.setBackground(surface);
            row.addView(cadenceArtwork(artNames[i],12),m(dp(58),dp(58),0,0,dp(12),0));
            LinearLayout labels=new LinearLayout(this);labels.setOrientation(LinearLayout.VERTICAL);
            labels.addView(txt(names[i],12,WHITE,true));
            labels.addView(txt(subtitles[i],9,MUTED,false),m(-1,-2,0,4,0,0));
            row.addView(labels,new LinearLayout.LayoutParams(0,-2,1));
            TextView play=txt(active?"Ⅱ":"▶",13,active?0xffdfc6f4:0xffb9adca,true);
            play.setGravity(Gravity.CENTER);play.setBackground(bg(active?0xff59456b:0xff34303a,22));
            row.addView(play,m(dp(34),dp(34),dp(7),0,0,0));
            row.setOnClickListener(v->{
                    prefs.edit().putString("focus_sound",id).apply();
                    if("cafe_murmur".equals(id))CadenceFocusAudio.playAmbience(this,"cafe_murmur");
                    else CadenceFocusAudio.playAmbience(this,id);
                    show("focus_environment");
            });
            content.addView(row,m(-1,-2,0,0,0,7));
        }
    }
'''
s=replace_method(s,"    private void renderFocusEnvironment() {",env)

# Make photographic scenes persist across all pages and use a dark legibility scrim.
background=r'''    private void applyFocusBackground() {
        try {
            android.content.SharedPreferences prefs=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String custom=prefs.getString("focus_wallpaper",null);
            if(custom!=null){
                java.io.InputStream in=getContentResolver().openInputStream(android.net.Uri.parse(custom));
                android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeStream(in);
                if(in!=null)in.close();
                if(bitmap!=null){android.graphics.drawable.Drawable photo=new android.graphics.drawable.BitmapDrawable(getResources(),bitmap);
                    android.graphics.drawable.ColorDrawable shade=new android.graphics.drawable.ColorDrawable(0x990b0910);
                    shell.setBackground(new android.graphics.drawable.LayerDrawable(new android.graphics.drawable.Drawable[]{photo,shade}));return;}
            }
            String theme=prefs.getString("focus_theme","Night sky");
            String id="night";
            if(theme.toLowerCase(java.util.Locale.ROOT).contains("aurora")||theme.toLowerCase(java.util.Locale.ROOT).contains("rain"))id="aurora";
            else if(theme.toLowerCase(java.util.Locale.ROOT).contains("forest"))id="forest";
            else if(theme.toLowerCase(java.util.Locale.ROOT).contains("ocean"))id="ocean";
            else if(theme.toLowerCase(java.util.Locale.ROOT).contains("mountain")||theme.toLowerCase(java.util.Locale.ROOT).contains("snow"))id="mountain";
            else if(theme.toLowerCase(java.util.Locale.ROOT).contains("desk")||theme.toLowerCase(java.util.Locale.ROOT).contains("library")||theme.toLowerCase(java.util.Locale.ROOT).contains("classroom"))id="desk";
            int resource=cadenceImage("cadence_scene_"+id);
            if(resource!=0){
                android.graphics.drawable.Drawable photo=new android.graphics.drawable.BitmapDrawable(getResources(),android.graphics.BitmapFactory.decodeResource(getResources(),resource));
                android.graphics.drawable.ColorDrawable shade=new android.graphics.drawable.ColorDrawable(0xb20b0812);
                shell.setBackground(new android.graphics.drawable.LayerDrawable(new android.graphics.drawable.Drawable[]{photo,shade}));
            }else shell.setBackground(new CadenceSceneDrawable(theme));
        }catch(Exception ignored){if(shell!=null)shell.setBackground(new CadenceSceneDrawable("Night sky"));}
    }'''
s=replace_method(s,"    private void applyFocusBackground() {",background)

# Ensure the picker and selected scene use the same resource IDs and never lose app-wide theming.
if 'private int cadenceImage(String name)' not in s: raise RuntimeError("Image resource helper missing")
if 'addCadenceAudioRows(' not in s or 'cadence_scene_' not in s: raise RuntimeError("Visual picker verification failed")

# Cadence feedback repair: scene backgrounds are active-session-only; pickers are separate.
s=s.replace('''        setContentView(root);ambience.setVisibility(View.VISIBLE);ambience.invalidate();
        applyFocusBackground();

        if(target.equals("focus")) { applyFocusBackground(); renderFocus(); }''','''        setContentView(root);ambience.setVisibility(View.VISIBLE);ambience.invalidate();
        if(target.equals("active_focus")) applyFocusBackground();
        else shell.setBackgroundColor(Color.TRANSPARENT);

        if(target.equals("focus")) { renderFocus(); }''',1)
s=s.replace('''        else if(target.equals("focus_environment")) renderFocusEnvironment();
        else if(target.equals("active_focus")) renderActiveFocus();''','''        else if(target.equals("focus_environment") || target.equals("focus_theme") || target.equals("focus_sound")) renderFocusEnvironment();
        else if(target.equals("active_focus")) renderActiveFocus();''',1)
s=s.replace('''                && !target.equals("focus_environment")) {''','''                && !target.equals("focus_environment") && !target.equals("focus_theme") && !target.equals("focus_sound")) {''',1)
s=s.replace('''if(!"active_focus".equals(target)&&!(CadenceStore.sessionRunning(this)&&"focus_environment".equals(target)))CadenceDevicePolicy.leaveFocusRestrictions(this);''','''if(!"active_focus".equals(target)&&!(CadenceStore.sessionRunning(this)&&(target.equals("focus_environment")||target.equals("focus_theme")||target.equals("focus_sound"))))CadenceDevicePolicy.leaveFocusRestrictions(this);''',1)
s=s.replace('''if(target.equals("active_focus") || (target.equals("focus_environment") && CadenceStore.sessionRunning(this))) nav.setVisibility(View.GONE);''','''if(target.equals("active_focus") || ((target.equals("focus_environment")||target.equals("focus_theme")||target.equals("focus_sound")) && CadenceStore.sessionRunning(this))) nav.setVisibility(View.GONE);''',1)
# Split the existing image-backed scene and sound controls into two independent pages.
a=s.index('    private void renderFocusEnvironment() {')
b=s.index('    private void addCadenceAudioRows(',a)
body=s[a:b]
body=body.replace('''        boolean inSession=CadenceStore.sessionRunning(this);''','''        boolean inSession=CadenceStore.sessionRunning(this);
        boolean themes=page.equals("focus_theme") || (page.equals("focus_environment") && "background".equals(prefs.getString("focus_environment_section","background")));''',1)
i=body.index('        content.addView(section("SCENES')
j=body.index('        String selected=prefs.getString("focus_sound"')
k=body.index('        content.addView(backButton(inSession?')
scene=body[i:j]; sound=body[j:k]
body=body[:i]+'        if(themes){\n'+scene+'        } else {\n'+sound+'        }\n'+body[k:]
body=body.replace('''content.addView(backButton(inSession?"Return to active Focus":"Back to Focus",inSession?"active_focus":"focus"),''','''content.addView(backButton(inSession?"Return to active Focus":"Back to Focus",inSession?"active_focus":"focus"),''',1)
s=s[:a]+body+s[b:]
# Dedicated shortcut destinations and picker returns.
s=s.replace('''theme.setOnClickListener(v->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","background").apply();show("focus_environment");});
        sound.setOnClickListener(v->{getSharedPreferences("cadence_v4",MODE_PRIVATE).edit().putString("focus_environment_section","sound").apply();show("focus_environment");});''','''theme.setOnClickListener(v->show("focus_theme"));
        sound.setOnClickListener(v->show("focus_sound"));''',1)
s=s.replace('''                        show("focus_environment");
                    });''','''                        show("focus_theme");
                    });''',1)
s=s.replace('''show("focus_environment");});''','''show("focus_sound");});''',1)
s=s.replace('''                    show("focus_environment");
            });''','''                    show("focus_sound");
            });''',1)
s=s.replace('''        } else if("focus_environment".equals(page) && CadenceStore.sessionRunning(this)) {''','''        } else if(("focus_environment".equals(page)||"focus_theme".equals(page)||"focus_sound".equals(page)) && CadenceStore.sessionRunning(this)) {''',1)
s=s.replace('''            show("focus_environment");
        } else if(requestCode==4102)''','''            show("focus_theme");
        } else if(requestCode==4102)''',1)
s=s.replace('''            show("focus_environment");
        }
    }
    private void renderFocusSettings()''','''            show("focus_sound");
        }
    }
    private void renderFocusSettings()''',1)
# Do not restart preview audio after the session has ended; stop it when leaving the sound picker.
s=s.replace('''        if(!target.equals(page)) CadenceUiSounds.play(this,"page");
        page=target;''','''        if(!target.equals(page)) CadenceUiSounds.play(this,"page");
        if("focus_sound".equals(page) && !"focus_sound".equals(target) && !CadenceStore.sessionRunning(this)) CadenceFocusAudio.stop();
        page=target;''',1)
s=replace_method(s,"    private void restoreSelectedFocusSound() {",r'''    private void restoreSelectedFocusSound() {
        try {
            if(!CadenceStore.sessionRunning(this)){CadenceFocusAudio.stop();return;}
            android.content.SharedPreferences p=getSharedPreferences("cadence_v4",MODE_PRIVATE);
            String uri=p.getString("focus_audio_uri",null),sound=p.getString("focus_sound","Off");
            CadenceFocusAudio.setVolume(p.getInt("focus_sound_volume",50)/100f);
            if(uri!=null&&!uri.isEmpty())CadenceFocusAudio.playFile(this,android.net.Uri.parse(uri));
            else CadenceFocusAudio.playAmbience(this,sound);
        }catch(Exception ignored){CadenceFocusAudio.stop();}
    }''')
s=s.replace('''        restoreSelectedFocusSound();
    }

    @Override protected void onNewIntent''','''        if(CadenceStore.sessionRunning(this)) restoreSelectedFocusSound();
        else CadenceFocusAudio.stop();
    }

    @Override protected void onNewIntent''',1)
s=s.replace('''CadenceStore.stopFocus(this);show("focus");});''','''CadenceStore.stopFocus(this);CadenceFocusAudio.stop();show("focus");});''',1)
s=s.replace('''if(left<=0){CadenceStore.stopFocus(this);show("focus");return;}''','''if(left<=0){CadenceStore.stopFocus(this);CadenceFocusAudio.stop();show("focus");return;}''',1)
s=s.replace('''@Override public void onFinish(){CadenceStore.stopFocus(CadenceActivity.this);show("focus");}''','''@Override public void onFinish(){CadenceStore.stopFocus(CadenceActivity.this);CadenceFocusAudio.stop();show("focus");}''',1)
# Rhythm sheet visual polish without removing Pomodoro, Timer, Stopwatch, duration pickers, protections or app selection.
s=s.replace('''panel.setPadding(dp(18),dp(16),dp(18),dp(18));panel.setBackground(bg(0xff211b2b,28));''','''panel.setPadding(dp(20),dp(14),dp(20),dp(20));panel.setBackground(bg(0xff17151d,28));panel.setElevation(dp(18));''',1)
s=s.replace('''panel.addView(txt("Choose your rhythm",22,WHITE,true),m(-1,-2,0,0,0,4));''','''panel.addView(txt("Choose your rhythm",24,WHITE,true),m(-1,-2,0,0,0,4));''',1)
s=s.replace('''tile.setPadding(dp(4),dp(8),dp(4),dp(8));''','''tile.setPadding(dp(5),dp(10),dp(5),dp(10));''',1)
s=s.replace('''tile.setBackground(bg(active?0xff59436d:0xff302a38,16));''','''tile.setBackground(bg(active?0xff4a385d:0xff25232b,17));tile.setElevation(active?dp(3):0);''',1)
s=s.replace('''TextView title=txt(names[i],10,WHITE,true);''','''TextView title=txt(names[i],11,WHITE,true);''',1)
s=s.replace('''Button go=button("Start Focus  ↗");panel.addView(go,m(-1,dp(50),0,dp(14),0,0));''','''Button go=button("Start Focus  ↗");panel.addView(go,m(-1,dp(54),0,dp(16),0,0));''',1)
# Active session: clearer hierarchy, more breathing room, distinct scene/sound quick actions and stronger primary controls.
s=s.replace('''content.setPadding(dp(20),dp(18),dp(20),dp(22));content.setGravity(Gravity.CENTER_HORIZONTAL);
        TextView brand=txt("CADENCE  ·  FOCUS ACTIVE",9,0xffd8c3ec,true);''','''content.setPadding(dp(20),dp(18),dp(20),dp(24));content.setGravity(Gravity.CENTER_HORIZONTAL);
        TextView brand=txt("●  CADENCE  ·  FOCUS SESSION ACTIVE",9,0xffd8c3ec,true);''',1)
s=s.replace('''dial.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(236),dp(236),Gravity.CENTER));''','''dial.addView(ring,new android.widget.FrameLayout.LayoutParams(dp(258),dp(258),Gravity.CENTER));''',1)
s=s.replace('''content.addView(dial,m(-1,dp(244),0,0,0,6));''','''content.addView(dial,m(-1,dp(270),0,0,0,12));''',1)
s=s.replace('''TextView theme=txt("◈",21,0xffe2d1f0,true);''','''TextView theme=txt("◈",23,0xffe2d1f0,true);''',1)
s=s.replace('''TextView sound=txt("♫",21,0xffd2c2e7,true);''','''TextView sound=txt("♫",23,0xffd2c2e7,true);''',1)
s=s.replace('''Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");content.addView(pause,m(-1,dp(48),0,dp(5),0,6));''','''Button pause=button(CadenceStore.sessionPaused(this)?"Resume session":"Pause session");content.addView(pause,m(-1,dp(54),0,dp(8),0,8));''',1)
# Verification: the active-only background gate and the two independent picker routes must exist.
if 'if(target.equals("active_focus")) applyFocusBackground();' not in s: raise RuntimeError("Active-only theme gate missing")
if 'show("focus_theme")' not in s or 'show("focus_sound")' not in s: raise RuntimeError("Separate theme/sound routes missing")
if 'if(!CadenceStore.sessionRunning(this)){CadenceFocusAudio.stop();return;}' not in s: raise RuntimeError("Session-scoped audio stop missing")
if 'Choose your rhythm' not in s or 'Pomodoro' not in s or 'Stopwatch' not in s: raise RuntimeError("Rhythm modes missing")

p.write_text(s,encoding="utf-8")
audio=PKG/"CadenceFocusAudio.java"
a=audio.read_text(encoding="utf-8")
if 'case "cafe_murmur":' not in a:
    anchor='            case "rain_ambience": id=R.raw.cadence_rain_ambience;break;'
    if anchor not in a: raise RuntimeError("Audio mapping anchor missing")
    a=a.replace(anchor,'            case "cafe_murmur": id=R.raw.cadence_cafe_murmur;break;\n'+anchor,1)
    audio.write_text(a,encoding="utf-8")
print("Cadence Atelier II: photo-backed themes, photographic sound rows, persistent dark-scrim scenes.")
