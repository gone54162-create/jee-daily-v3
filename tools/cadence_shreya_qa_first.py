from pathlib import Path
import random, sys
from PIL import Image, ImageDraw
root=Path(sys.argv[1]); java=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'; res=root/'app/src/main/res/drawable-nodpi'
s=java.read_text()
# A stale/in-progress Focus session must never hijack the Shreya onboarding route.
# The session guard otherwise rewrites show("shreya_onboarding") to active_focus,
# leaving the onboarding renderer untouched and triggering the empty-content fallback.
old_guard='''        if (CadenceStore.sessionRunning(this)
                && !target.equals("active_focus")
                && !target.equals("focus_environment") && !target.equals("focus_theme") && !target.equals("focus_sound")) {'''
new_guard='''        if (CadenceStore.sessionRunning(this)
                && !target.equals("active_focus")
                && !target.equals("focus_environment") && !target.equals("focus_theme") && !target.equals("focus_sound")
                && !target.startsWith("shreya_")) {'''
if old_guard not in s:
    raise SystemExit("Session redirect guard not found; refusing to build without onboarding exemption")
s=s.replace(old_guard,new_guard,1)
if '&& !target.startsWith("shreya_")' not in s:
    raise SystemExit("Onboarding session exemption failed")
# Android may call onResume while the first-run journey is visible. Rebuilding
# a Shreya page here is unsafe: the old page can be replaced by a stale Focus
# route while an existing focus session is still marked active.
resume_old = '        if(content!=null){suppressShreyaGuideOnce=true;show(page);}'
resume_new = '        if(content!=null&&(page==null||!page.startsWith("shreya_"))){suppressShreyaGuideOnce=true;show(page);}'
if resume_old in s:
    s=s.replace(resume_old,resume_new,1)
elif resume_new not in s:
    raise SystemExit("onResume lifecycle redirect anchor not found")

# A new intent may restore Focus only after Shreya has completed onboarding.
intent_old = '        if(CadenceStore.sessionRunning(this))show("active_focus");}'
intent_new = '        android.content.SharedPreferences journey=getSharedPreferences("cadence_shreya",MODE_PRIVATE);if(CadenceStore.sessionRunning(this)&&journey.getBoolean("completed",false))show("active_focus");}'
if intent_old in s:
    s=s.replace(intent_old,intent_new,1)
elif intent_new not in s:
    raise SystemExit("onNewIntent redirect anchor not found")
# Onboarding is a navigation lock until Shreya explicitly completes all 17 steps.
# This is intentionally enforced inside show(), so lifecycle callbacks, splash
# recovery, session redirects and stale Focus routes cannot bypass the journey.
gate='''        android.content.SharedPreferences shreyaJourney=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        boolean shreyaIntroSeen=shreyaJourney.getBoolean("qa_intro_seen_v1",false);
        boolean shreyaCompleted=shreyaJourney.getBoolean("completed",false);
        if(shreyaIntroSeen && !shreyaCompleted && !target.startsWith("shreya_")){
            android.util.Log.w("CadenceStartup","Blocked premature route to "+target+"; onboarding is incomplete");
            target="shreya_onboarding";
        }
'''
show_anchor='''        if (CadenceStore.sessionRunning(this)
                && !target.equals("active_focus")
                && !target.equals("focus_environment") && !target.equals("focus_theme") && !target.equals("focus_sound")
                && !target.startsWith("shreya_")) {
            target = "active_focus";
        }
'''
if show_anchor not in s: raise SystemExit("Final show() route guard anchor not found")
if 'Blocked premature route to ' not in s:
    s=s.replace(show_anchor,show_anchor+gate,1)
if 'shreyaIntroSeen && !shreyaCompleted && !target.startsWith("shreya_")' not in s:
    raise SystemExit("Onboarding navigation lock was not applied")
# Five original, chapter-specific pixel-art environments.
def make_scene(index):
    random.seed(140+index); W,H=270,450
    sky=[(31,22,49),(42,35,68),(17,22,55),(35,25,48),(61,48,88)][index]
    glow=[(228,132,157),(246,185,191),(83,91,166),(188,113,111),(255,166,153)][index]
    im=Image.new('RGB',(W,H),sky); d=ImageDraw.Draw(im)
    for y in range(H):
        t=max(0,min(1,(y-20)/300)); c=tuple(int(sky[k]*(1-t)+glow[k]*t*.48) for k in range(3)); d.line((0,y,W,y),fill=c)
    if index in (0,1,4): d.ellipse((165,55,216,106),fill=(255,203,168))
    # Distant city, window lights and layered silhouettes.
    for layer in range(3):
        base=245+layer*38; x=-8
        while x<W:
            bw=random.randint(22,45); bh=random.randint(65,180); col=random.choice([(23,24,48),(31,29,60),(43,35,70),(52,41,76)])
            d.rectangle((x,base-bh,x+bw,base+20),fill=col)
            for yy in range(base-bh+14,base,13):
                for xx in range(x+5,x+bw-3,9):
                    if random.random()<.6:d.rectangle((xx,yy,xx+3,yy+5),fill=random.choice([(255,193,145),(236,151,174),(135,148,211),(187,148,224)]))
            x+=bw+random.randint(3,9)
    if index in (0,3):
        # Bedroom / study window, shelves and desk.
        d.rectangle((4,30,265,305),fill=(24,19,40),outline=(113,79,132),width=5); d.rectangle((13,40,256,292),fill=(43,39,73))
        for x in (94,176): d.rectangle((x,40,x+4,292),fill=(112,78,125))
        d.rectangle((13,160,256,165),fill=(112,78,125))
        if index==0:
            d.rectangle((0,0,38,290),fill=(36,25,52)); d.rectangle((224,0,270,290),fill=(36,25,52))
            for y in range(20,220,28):
                d.rectangle((226,y,266,y+4),fill=(128,83,111))
                for x in range(230,264,9): d.rectangle((x,y-17,x+6,y),fill=random.choice([(77,83,126),(135,87,116),(171,119,105)]))
        else:
            for x in range(20,250,19): d.rectangle((x,76,x+11,147),fill=random.choice([(93,64,88),(66,77,113),(142,91,106)]))
        d.rectangle((0,315,270,450),fill=(39,27,44)); d.polygon([(0,330),(270,330),(245,352),(18,352)],fill=(119,74,78))
    elif index==1:
        # Balcony framed by blossoms.
        d.rectangle((0,42,270,335),fill=(50,49,87))
        for x in range(0,270,30): d.rectangle((x,78,x+22,320),fill=random.choice([(33,35,69),(44,40,77),(56,47,88)]))
        for y in range(95,320,43): d.line((0,y,270,y),fill=(104,86,131),width=2)
        for _ in range(100):
            x=random.randint(0,90); y=random.randint(28,260); d.ellipse((x,y,x+random.randint(5,12),y+random.randint(5,12)),fill=random.choice([(230,153,183),(247,190,194),(174,126,178)]))
        d.rectangle((0,336,270,344),fill=(111,78,106)); d.line((0,370,270,370),fill=(142,102,127),width=4)
        for x in range(8,270,28): d.line((x,344,x,425),fill=(102,76,112),width=3)
    elif index==2:
        # Rainy rooftop.
        d.rectangle((0,0,270,360),fill=(21,27,69))
        for _ in range(200):
            x=random.randrange(W); y=random.randrange(360); d.line((x,y,x-3,y+random.randint(8,22)),fill=random.choice([(79,111,177),(103,123,194),(136,111,181)]))
        d.polygon([(0,355),(270,330),(270,450),(0,450)],fill=(22,24,53)); d.line((0,355,270,330),fill=(139,113,171),width=4); d.rectangle((0,390,270,400),fill=(45,39,76))
    else:
        # Sunset rooftop.
        d.polygon([(0,300),(42,235),(88,280),(140,205),(194,275),(242,220),(270,255),(270,450),(0,450)],fill=(49,52,91))
        d.rectangle((0,350,270,450),fill=(43,43,75)); d.line((0,365,270,365),fill=(154,110,139),width=4)
        for x in range(12,270,30): d.line((x,365,x,430),fill=(109,86,129),width=3)
    # Keep the environment free of character silhouettes. Shreya is rendered
    # separately from the approved two-tone pose sprites in the foreground.
    # Warm window glints and fine environmental texture.
    for _ in range(260):
        x=random.randrange(W); y=random.randrange(H)
        if random.random()<.4:d.point((x,y),fill=random.choice([(255,213,177),(171,153,219),(119,139,194)]))
    im.resize((540,900),Image.Resampling.NEAREST).save(res/f'cadence_pixel_scene_{index}.png',optimize=True)
for i in range(5): make_scene(i)
# Enforce the full-screen scene and floating QA panel even if the earlier layout
# patch failed to match its source text.
s=s.replace('content.addView(hero,m(-1,dp(400),0,0,0,0));',
            'content.addView(hero,m(-1,Math.max(dp(620),getResources().getDisplayMetrics().heightPixels),0,0,0,0));',1)
s=s.replace('content.addView(lower,m(-1,-2,0,0,0,0));',
            'FrameLayout.LayoutParams qaLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);qaLp.setMargins(dp(10),0,dp(10),dp(10));hero.addView(lower,qaLp);',1)
s=s.replace('new int[]{0x22000000,0x22000000,0xe908070d,0xff08070d}',
            'new int[]{0x10000000,0x18000000,0x3808070d,0x6008070d}',1)
# Full-colour, nuanced pixel-art companion poses. Preserve the original
# Shreya palette and shading; never collapse the character to a two-tone mask.
for i in range(9):
    source=Image.open(res/f'shreya_pose_{i}.png').convert('RGBA')
    alpha=source.getchannel('A')
    rgb=source.convert('RGB')
    rgb.thumbnail((112,112),Image.Resampling.LANCZOS)
    # Quantize to a rich adaptive palette so highlights, midtones and shadows survive.
    pal=rgb.quantize(colors=48,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG)
    pixel=pal.convert('RGBA')
    pixel.putalpha(alpha.resize(pixel.size,Image.Resampling.LANCZOS))
    # Nearest-neighbour enlargement retains deliberate pixel edges on Android.
    pixel.resize((224,224),Image.Resampling.NEAREST).save(res/f'shreya_pixel_pose_{i}.png',optimize=True)
# Select a different environment for each chapter and preserve crisp pixel edges.
s=s.replace('int scene=step==0?0:step<=4?1:step<=8?3:step<=11?2:5;','int scene=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;',1)
old_bg='int id=getResources().getIdentifier("cadence_scene_"+scene,"drawable",getPackageName());if(id!=0)bg.setImageResource(id);'
new_bg='int[] sceneResources={R.drawable.cadence_pixel_scene_0,R.drawable.cadence_pixel_scene_1,R.drawable.cadence_pixel_scene_2,R.drawable.cadence_pixel_scene_3,R.drawable.cadence_pixel_scene_4};bg.setImageResource(sceneResources[scene]);bg.setVisibility(View.VISIBLE);bg.setAlpha(1f);'
if old_bg not in s: raise SystemExit('Original QA background loader not found')
s=s.replace(old_bg,new_bg,1)
s=s.replace('ObjectAnimator zx=ObjectAnimator.ofFloat(bg,"scaleX",1.1f,1.2f),zy=ObjectAnimator.ofFloat(bg,"scaleY",1.1f,1.18f),pan=ObjectAnimator.ofFloat(bg,"translationX",0f,-dp(12));','ObjectAnimator zx=ObjectAnimator.ofFloat(bg,"scaleX",1f,1f),zy=ObjectAnimator.ofFloat(bg,"scaleY",1f,1f),pan=ObjectAnimator.ofFloat(bg,"translationX",0f,-dp(5));',1)
s=s.replace('companionLp=new FrameLayout.LayoutParams(dp(156),dp(174),Gravity.LEFT|Gravity.CENTER_VERTICAL);','companionLp=new FrameLayout.LayoutParams(dp(68),dp(76),Gravity.LEFT|Gravity.TOP);',1)
s=s.replace('companionLp.leftMargin=dp(8);companionLp.topMargin=dp(38);','companionLp.leftMargin=dp(12);companionLp.topMargin=dp(300);',1)
s=s.replace('lower.bringToFront();','companion.bringToFront();',1)
s=s.replace('FrameLayout companion=shreyaAvatarFrame(mood[step],156,174);','FrameLayout companion=shreyaPixelAvatarFrame(mood[step],68,76);',1)
# Add Shreya as a real foreground child of the full-screen onboarding scene.
anchor='\n    }\n    private String shreyaStoryMulti'
if anchor not in s:
    raise SystemExit('Onboarding renderer end marker not found')
actor='''        FrameLayout companion=shreyaPixelAvatarFrame(mood[step],150,168);
        companion.setVisibility(View.VISIBLE);companion.setAlpha(1f);companion.setElevation(dp(28));
        companion.setContentDescription("Shreya, your companion");
        FrameLayout.LayoutParams companionLp=new FrameLayout.LayoutParams(dp(150),dp(168),Gravity.LEFT|Gravity.TOP);
        companionLp.leftMargin=dp(4);companionLp.topMargin=dp(210);
        hero.addView(companion,companionLp);companion.bringToFront();
        '''
s=s.replace(anchor,'\n'+actor+'    }\n    private String shreyaStoryMulti',1)
route='if(target.equals("shreya_onboarding")) { renderShreyaOnboarding(); }'
if route not in s: raise SystemExit('QA route dispatch anchor not found')
s=s.replace(route,'if(target.equals("shreya_intro")) { renderShreyaIntro(); } else '+route,1)
intro_java = '''    private void renderShreyaIntro(){
        nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,0);
        FrameLayout hero=new FrameLayout(this);hero.setClipChildren(false);hero.setBackgroundColor(0xff090817);
        ImageView bg=new ImageView(this);bg.setScaleType(ImageView.ScaleType.CENTER_CROP);bg.setImageResource(R.drawable.cadence_pixel_scene_0);bg.setAlpha(.96f);hero.addView(bg,new FrameLayout.LayoutParams(-1,-1));
        View shade=new View(this);shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x16080712,0x28080712,0xb8080712,0xe9080712}));hero.addView(shade,new FrameLayout.LayoutParams(-1,-1));
        TextView brand=txt("CADENCE  /  A PERSONAL JOURNEY",9,0xffd8c2ef,true);FrameLayout.LayoutParams brandLp=new FrameLayout.LayoutParams(-1,dp(24),Gravity.TOP);brandLp.setMargins(dp(22),dp(22),dp(22),0);hero.addView(brand,brandLp);
        FrameLayout actor=shreyaPixelAvatarFrame("curious",174,194);FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(174),dp(194),Gravity.LEFT|Gravity.BOTTOM);actorLp.setMargins(dp(4),0,0,dp(170));hero.addView(actor,actorLp);
        LinearLayout dialogue=new LinearLayout(this);dialogue.setOrientation(LinearLayout.VERTICAL);dialogue.setPadding(dp(16),dp(14),dp(16),dp(14));dialogue.setBackground(bg(0xf0120e1b,16));dialogue.setElevation(dp(14));
        dialogue.addView(txt("SHREYA",9,0xffd9b8ff,true),m(-1,-2,0,0,0,7));
        TextView words=txt("...So, you're finally here.\\nLet's see what's really going on in your day, yeah?",18,0xfffaf6ff,true);words.setLineSpacing(dp(3),1f);dialogue.addView(words,m(-1,-2,0,0,0,0));
        FrameLayout.LayoutParams dialogueLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP);dialogueLp.setMargins(dp(18),dp(76),dp(18),0);hero.addView(dialogue,dialogueLp);
        LinearLayout bottom=new LinearLayout(this);bottom.setOrientation(LinearLayout.VERTICAL);bottom.setPadding(dp(18),dp(12),dp(18),dp(16));bottom.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x00080712,0xee080712}));
        bottom.addView(txt("No judgement. Just an honest look at your routines, distractions and goals.",12,0xffd0c6dc,false),m(-1,-2,0,0,0,12));
        Button begin=button("Let's begin  ›");begin.setOnClickListener(v->{try{getSharedPreferences("cadence_shreya",MODE_PRIVATE).edit().putBoolean("qa_intro_seen_v1",true).putBoolean("completed",false).putInt("step",0).commit();CadenceUiSounds.play(this,"select");show("shreya_onboarding");if(!"shreya_onboarding".equals(page)||content==null||content.getChildCount()==0)throw new IllegalStateException("Canonical Shreya onboarding route produced no content");android.util.Log.i("CadenceStartup","Intro button rendered onboarding directly, step "+getSharedPreferences("cadence_shreya",MODE_PRIVATE).getInt("step",-1));}catch(Throwable error){android.util.Log.e("CadenceStartup","Intro-to-QA transition failed",error);renderCadenceEmergencyScreen(error);}});bottom.addView(begin,m(-1,dp(52),0,0,0,0));
        FrameLayout.LayoutParams bottomLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);hero.addView(bottom,bottomLp);
        int h=getResources().getDisplayMetrics().heightPixels;content.addView(hero,m(-1,Math.max(dp(620),h),0,0,0,0));
    }'''
s=s.replace('    private void renderShreyaOnboarding(){',intro_java+'\n    private void renderShreyaOnboarding(){',1)
if 'private void renderShreyaIntro()' not in s: raise SystemExit('Intro scene was not added')
# Add pixel-art avatar helper without changing Shreya on other pages.
old='private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){'
new='private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){return shreyaAvatarFrame(mood,widthDp,heightDp,false); }\n    private android.widget.FrameLayout shreyaPixelAvatarFrame(String mood,int widthDp,int heightDp){return shreyaAvatarFrame(mood,widthDp,heightDp,true); }\n    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp,boolean pixelated){'
s=s.replace(old,new,1)
old='''final int[] ids={R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,
            R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,
            R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};'''
new='''final int[] ids=pixelated?new int[]{R.drawable.shreya_pixel_pose_0,R.drawable.shreya_pixel_pose_1,R.drawable.shreya_pixel_pose_2,R.drawable.shreya_pixel_pose_3,R.drawable.shreya_pixel_pose_4,R.drawable.shreya_pixel_pose_5,R.drawable.shreya_pixel_pose_6,R.drawable.shreya_pixel_pose_7,R.drawable.shreya_pixel_pose_8}:new int[]{R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};'''
s=s.replace(old,new,1)
s=s.replace('for(int pose:sequence)expression.addFrame(getResources().getDrawable(ids[pose],getTheme()),frameMs);','for(int pose:sequence){android.graphics.drawable.Drawable frameDrawable=getResources().getDrawable(ids[pose],getTheme());if(pixelated&&frameDrawable instanceof android.graphics.drawable.BitmapDrawable)((android.graphics.drawable.BitmapDrawable)frameDrawable).setFilterBitmap(false);expression.addFrame(frameDrawable,frameMs);}',1)
# Glass QA window stays floating over the environment; progress fits its inset width.
s=s.replace('widthPixels-dp(44)','widthPixels-dp(64)',1)
# Two-column answer tiles prevent long scrolling lists from covering the scene.
s=s.replace('private void shreyaRefreshChoiceCards(LinearLayout box,android.content.SharedPreferences p,String key,boolean multi){','private void shreyaRefreshChoiceCards(android.view.ViewGroup box,android.content.SharedPreferences p,String key,boolean multi){',1)
old='''private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        String selected=p.getString(key,"");
        for(int i=0;i<choices.length;i++){
            final String choice=choices[i];
            shreyaChoiceCard(box,choice,i,choice.equals(selected),false,()->{
                p.edit().putString(key,choice).apply();
                shreyaRefreshChoiceCards(box,p,key,false);
            });
        }
    }'''
new='''private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",8,0xffb8a9c8,true),m(-1,-2,0,0,0,5));android.widget.GridLayout grid=new android.widget.GridLayout(this);grid.setColumnCount(2);box.addView(grid,m(-1,-2,0,0,0,0));String selected=p.getString(key,"");
        for(int i=0;i<choices.length;i++){final String choice=choices[i];shreyaChoiceCard(grid,choice,i,choice.equals(selected),false,()->{p.edit().putString(key,choice).apply();shreyaRefreshChoiceCards(grid,p,key,false);});}
    }'''
if old not in s: raise SystemExit('single choice helper not found')
s=s.replace(old,new,1)
old='''private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        org.json.JSONArray selected;
        try{selected=new org.json.JSONArray(p.getString(key,"[]"));}
        catch(Exception e){selected=new org.json.JSONArray();}
        for(int i=0;i<choices.length;i++){
            final String choice=choices[i];
            boolean active=false;
            for(int j=0;j<selected.length();j++)if(choice.equals(selected.optString(j)))active=true;
            shreyaChoiceCard(box,choice,i,active,true,()->{'''
new='''private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",8,0xffb8a9c8,true),m(-1,-2,0,0,0,5));android.widget.GridLayout grid=new android.widget.GridLayout(this);grid.setColumnCount(2);box.addView(grid,m(-1,-2,0,0,0,0));org.json.JSONArray selected;try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception e){selected=new org.json.JSONArray();}
        for(int i=0;i<choices.length;i++){final String choice=choices[i];boolean active=false;for(int j=0;j<selected.length();j++)if(choice.equals(selected.optString(j)))active=true;shreyaChoiceCard(grid,choice,i,active,true,()->{'''
if old not in s: raise SystemExit('multi choice helper not found')
s=s.replace(old,new,1).replace('shreyaRefreshChoiceCards(box,p,key,true);','shreyaRefreshChoiceCards(grid,p,key,true);',1)
s=s.replace('private void shreyaChoiceCard(LinearLayout box,String label,int index,boolean active,boolean multi,Runnable action){','private void shreyaChoiceCard(android.view.ViewGroup box,String label,int index,boolean active,boolean multi,Runnable action){',1)
s=s.replace('row.setPadding(dp(13),dp(8),dp(13),dp(8));','row.setPadding(dp(8),dp(6),dp(7),dp(6));',1).replace('row.addView(indexView,m(dp(34),dp(34),0,0,dp(12),0));','row.addView(indexView,m(dp(24),dp(24),0,0,dp(6),0));',1).replace('TextView textView=txt(label,13,active?0xfffaf6ff:0xffe0d9e8,true);','TextView textView=txt(label,11,active?0xfffaf6ff:0xffe0d9e8,true);',1).replace('row.addView(marker,m(dp(28),dp(34),dp(8),0,0,0));','row.addView(marker,m(dp(18),dp(26),dp(3),0,0,0));',1)
s=s.replace('box.addView(row,m(-1,-2,0,0,0,9));','if(box instanceof android.widget.GridLayout){android.widget.GridLayout.LayoutParams gp=new android.widget.GridLayout.LayoutParams(android.widget.GridLayout.spec(android.widget.GridLayout.UNDEFINED),android.widget.GridLayout.spec(android.widget.GridLayout.UNDEFINED,1f));gp.width=0;gp.height=dp(58);gp.setMargins(dp(3),dp(3),dp(3),dp(3));box.addView(row,gp);}else box.addView(row,m(-1,dp(58),0,0,0,5));',1)
# Chapter endings now continue to the next QA page; cinematic scenes will be a later phase.
old='''CadenceUiSounds.play(this,"select");int chapter=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;boolean chapterEnd=step==3||step==7||step==10||step==13||step==16;if(chapterEnd){p.edit().putInt("story_step",chapter*3).putInt("resume_step",step+1).apply();stopCinematicScore();show("shreya_story");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}'''
new='''CadenceUiSounds.play(this,"select");int chapter=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;boolean chapterEnd=step==3||step==7||step==10||step==13||step==16;if(chapterEnd){p.edit().putInt("story_step",chapter*3).putInt("resume_step",step+1).apply();stopCinematicScore();show("shreya_story");}else{p.edit().putInt("step",step+1).apply();CadenceUiSounds.play(this,"tap");page="shreya_onboarding";content.removeAllViews();renderShreyaOnboarding();}'''
if old not in s: raise SystemExit('chapter transition block not found')
s=s.replace(old,new,1)
# Fail the build if the visual layer edits did not actually land.
for i in range(5):
    if not (res/f'cadence_pixel_scene_{i}.png').is_file():
        raise SystemExit(f'Missing generated QA background: cadence_pixel_scene_{i}')
if 'companion.bringToFront();' not in s:
    raise SystemExit('Shreya foreground ordering was not applied')
for i in range(5):
    if f'R.drawable.cadence_pixel_scene_{i}' not in s:
        raise SystemExit(f'Chapter background resource reference {i} was not applied')
if 'shreyaPixelAvatarFrame(mood[step],150,168)' not in s:
    raise SystemExit('Pixel Shreya avatar was not attached to QA')
if 'private void renderShreyaIntro()' not in s:
    raise SystemExit('Intro scene was not added')
storyOld='int rid=getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());if(rid!=0)backdrop.setImageResource(rid);'
storyNew='int[] storyScenes={R.drawable.cadence_pixel_scene_0,R.drawable.cadence_pixel_scene_1,R.drawable.cadence_pixel_scene_2,R.drawable.cadence_pixel_scene_3,R.drawable.cadence_pixel_scene_4};backdrop.setImageResource(storyScenes[chapterIndex]);'
if storyOld not in s: raise SystemExit('Story scene background loader not found')
s=s.replace(storyOld,storyNew,1)
# Match the reference composition: character stays left, dialogue floats on the right.
s=s.replace('FrameLayout.LayoutParams wp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP);wp.setMargins(dp(14),dp(58),dp(14),0);hero.addView(words,wp);','FrameLayout.LayoutParams wp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP|Gravity.RIGHT);wp.setMargins(dp(122),dp(58),dp(12),0);hero.addView(words,wp);',1)
s=s.replace('dialogueLp.setMargins(dp(18),dp(76),dp(18),0);','dialogueLp.setMargins(dp(128),dp(76),dp(12),0);',1)
s=s.replace('FrameLayout actor=shreyaAvatarFrame(moods[scene[0]],196,218);','FrameLayout actor=shreyaPixelAvatarFrame(moods[scene[0]],76,84);',1)
s=s.replace('FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(196),dp(218),Gravity.CENTER_HORIZONTAL|Gravity.CENTER_VERTICAL);\n        actorLp.topMargin=dp(-28);actorLp.bottomMargin=dp(54);stage.addView(actor,actorLp);','FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(76),dp(84),Gravity.LEFT|Gravity.BOTTOM);\n        actorLp.leftMargin=dp(12);actorLp.bottomMargin=dp(118);stage.addView(actor,actorLp);',1)
s=s.replace('actor.setAlpha(0f);actor.setScaleX(.72f);actor.setScaleY(.72f);actor.setTranslationY(dp(42));','actor.setAlpha(0f);actor.setScaleX(.82f);actor.setScaleY(.82f);actor.setTranslationY(dp(12));',1)
# On the third beat of every chapter, show a proper chapter-completion title card.
completion='''        if(beatIndex==2){
            LinearLayout complete=new LinearLayout(this);complete.setOrientation(LinearLayout.VERTICAL);complete.setGravity(Gravity.CENTER);complete.setPadding(dp(18),dp(14),dp(18),dp(14));
            android.graphics.drawable.GradientDrawable completeBg=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xe91a1428,0xf20a0915});completeBg.setCornerRadius(dp(18));completeBg.setStroke(dp(1),0x887d5ba8);complete.setBackground(completeBg);complete.setElevation(dp(16));
            complete.addView(txt("CHAPTER "+(chapterIndex+1)+" COMPLETE",9,0xffd7b4ff,true),m(-1,-2,0,0,0,7));
            TextView chapterName=txt(new String[]{"The Pattern","The Friction","The Interpretation","The Intervention","The Beginning"}[chapterIndex],23,0xffffe8f4,true);chapterName.setGravity(Gravity.CENTER);complete.addView(chapterName,m(-1,-2,0,0,0,0));
            FrameLayout.LayoutParams cp=new FrameLayout.LayoutParams(-1,-2,Gravity.CENTER);cp.setMargins(dp(28),0,dp(28),dp(100));stage.addView(complete,cp);
        }
'''
s=s.replace('        stage.addView(dialogueCard,dialogueLp);','        stage.addView(dialogueCard,dialogueLp);\n'+completion,1)
# Contextualize the questionnaire with choices grounded in actual routines.
choice_replacements = [
('new String[]{"JEE","NEET","School / board exams","College / university","General productivity"}', 'new String[]{"JEE Main + Advanced","NEET UG","School / board exams","College coursework","Build a skill / personal project","A more consistent daily routine"}'),
('new String[]{"Under 2 hours","2–4 hours","4–6 hours","6–8 hours","Over 8 hours","Not sure"}', 'new String[]{"Under 1 hour","1–2 hours","2–4 hours","4–6 hours","6–8 hours","Over 8 hours","Not sure"}'),
('new String[]{"Short-form videos (Shorts / Reels)","Social media feeds","Long-form video / streaming","Games","Messaging / notifications","Browsing / other apps"}', 'new String[]{"Shorts / Reels / endless feeds","YouTube beyond what I planned","Chats and notifications","Games","Browsing and app-hopping","I switch tasks or lose focus without my phone"}'),
('new String[]{"Study or coursework","Sleep / winding down","Exercise or movement","Family / offline time","Personal projects","Nothing specific"}', 'new String[]{"Study / deep work","Sleep and winding down","Exercise / movement","Creative or personal projects","Family and offline time","Nothing specific"}'),
('new String[]{"Mostly consistent","Good days and difficult days","Often start late","Frequent interruptions","Still finding a routine"}', 'new String[]{"I start on time and stay steady","I start well, then lose momentum","I delay starting even when I know the task","My day gets interrupted often","My schedule changes every day","Still figuring it out"}'),
('new String[]{"30 minutes","1 hour","2 hours","3 hours","4 hours","5+ hours","Not sure yet"}', 'new String[]{"15–25 minutes","30–45 minutes","1 hour","90 minutes","2 hours","3+ hours","Not sure yet"}'),
('new String[]{"Lectures + practice questions","Textbooks + problem solving","Revision + mock tests","Projects / independent work","A mix depending on the day"}', 'new String[]{"Video lessons → notes → practice","Read concepts → solve problems","Practice first → review mistakes","Revision and mock tests","A mix depending on the day"}'),
('new String[]{"A protected focus session","Fewer notifications","A clear first step","A short planned break","A gentle reminder"}', 'new String[]{"Keep my phone away during focus","Help me start the first five minutes","Bring me back after interruptions","Show one clear next task","Remind me to take a real break"}'),
('new String[]{"Protect one study window","Set a boundary for short-form apps","Reduce interruptions","Make starting easier","Track my routine for a week first"}', 'new String[]{"Protect one 45–60 minute study block","Set a boundary for Shorts and Reels","Silence nonessential notifications","Make the first task obvious","Track my baseline for seven days"}'),
('new String[]{"This feels realistic","Make it a little easier","I\'ll choose later"}', 'new String[]{"Yes, this is realistic","Reduce it a little","Let me decide after a week"}'),
('new String[]{"I\'ll focus on showing up","I\'ll review progress weekly","I\'ll adjust without giving up","I\'ll start small and build gradually"}', 'new String[]{"Show up for the first ten minutes","Review my week every Sunday","Reset after a difficult day","Build gradually without chasing perfection"}'),
('new String[]{"Early morning","Late morning / afternoon","Evening","Night","Different every day"}', 'new String[]{"Early morning","Late morning","Afternoon","Evening","Night","It changes day to day"}')
]
for old, new in choice_replacements:
    if old not in s:
        raise SystemExit('Expected original onboarding answer set missing: ' + old[:60])
    s = s.replace(old, new, 1)

# Make Shreya's prompts concrete rather than generic motivational filler.
s=s.replace("An estimate is enough. We're looking for a useful starting point.", "No need to check your settings. Pick the range closest to a normal day.")
s=s.replace("Choose the things that most often pull you away. No judgement here.", "Which interruptions steal time you meant to spend elsewhere? Select every one that fits.")
s=s.replace("When attention gets scattered, what tends to lose its place?", "When your attention gets pulled away, what do you most often postpone?")
s=s.replace("There isn't one correct way to learn.", "Think about what you actually do on a normal study day—not the method you wish you used.")
s=s.replace("A target should fit your real life. We can adjust it later.", "Choose a focus block you could repeat on an ordinary day, not your most ambitious day.")

java.write_text(s)
print('QA-first patch verified: intro scene, five backgrounds, foreground Shreya, compact answer grid, continuous questions.')
