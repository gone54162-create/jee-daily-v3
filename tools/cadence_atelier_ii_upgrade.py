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
p.write_text(s,encoding="utf-8")
audio=PKG/"CadenceFocusAudio.java"
a=audio.read_text(encoding="utf-8")
if 'case "cafe_murmur":' not in a:
    anchor='            case "rain_ambience": id=R.raw.cadence_rain_ambience;break;'
    if anchor not in a: raise RuntimeError("Audio mapping anchor missing")
    a=a.replace(anchor,'            case "cafe_murmur": id=R.raw.cadence_cafe_murmur;break;\n'+anchor,1)
    audio.write_text(a,encoding="utf-8")
print("Cadence Atelier II: photo-backed themes, photographic sound rows, persistent dark-scrim scenes.")
