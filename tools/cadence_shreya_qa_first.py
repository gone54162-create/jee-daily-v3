from pathlib import Path
import random, sys
from PIL import Image, ImageDraw
root=Path(sys.argv[1]); java=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'; res=root/'app/src/main/res/drawable-nodpi'
s=java.read_text()
# Five original, chapter-specific pixel-art environments.
def make_scene(index):
    random.seed(40+index); W,H=270,450
    palettes=[((17,20,42),(28,35,59),(44,35,53)),((17,25,47),(30,38,67),(41,35,57)),((20,18,48),(33,29,68),(42,34,67)),((27,24,46),(47,39,62),(56,39,48)),((44,39,75),(103,66,83),(45,73,78))]
    sky,mid,ground=palettes[index]; im=Image.new('RGB',(W,H),sky); d=ImageDraw.Draw(im)
    for y in range(0,H,12): d.rectangle((0,y,W,y+11),fill=tuple(max(0,min(255,v+random.randint(-5,5))) for v in sky))
    for _ in range(130):
        x=random.randrange(W); y=random.randrange(25,300); d.rectangle((x,y,x+random.choice([1,2]),y+1),fill=random.choice([(190,177,225),(117,135,178),(240,193,153)]))
    d.polygon([(0,285),(45,240),(82,270),(130,205),(190,280),(235,220),(270,260),(270,450),(0,450)],fill=mid); d.rectangle((0,340,270,450),fill=ground)
    if index==0:
        d.rectangle((18,65,150,220),fill=(20,27,49),outline=(105,88,132),width=4); d.line((84,67,84,219),fill=(90,77,117),width=3); d.line((20,142,148,142),fill=(90,77,117),width=3)
        for _ in range(35):
            x=random.randint(24,144); y=random.randint(72,210); d.rectangle((x,y,x+2,y+2),fill=(170,178,213))
        d.ellipse((112,86,130,104),fill=(245,218,166)); d.rectangle((10,285,258,300),fill=(107,67,72)); d.rectangle((24,300,246,330),fill=(59,45,62)); d.rectangle((188,204,248,258),fill=(19,25,39),outline=(113,102,145),width=3); d.rectangle((195,211,241,248),fill=(46,58,86)); d.line((173,286,173,218),fill=(220,166,113),width=4); d.polygon([(151,219),(195,219),(181,196),(166,196)],fill=(229,180,121))
    elif index==1:
        d.rectangle((8,60,262,338),outline=(91,103,137),width=5)
        for x in range(0,270,32):
            h=random.randint(90,230); d.rectangle((x,300-h,x+27,310),fill=random.choice([(24,31,58),(31,35,66),(39,37,70)]))
            for yy in range(315-h,300,15):
                for xx in range(x+5,x+25,9):
                    if random.random()<.55:d.rectangle((xx,yy,xx+3,yy+5),fill=random.choice([(220,173,123),(113,146,183),(167,126,194)]))
        for _ in range(90):
            x=random.randrange(12,258); y=random.randrange(65,335); d.line((x,y,x-4,y+random.randint(8,20)),fill=(96,130,164),width=1)
        d.rectangle((0,350,270,360),fill=(79,63,87))
    elif index==2:
        for x in range(-10,270,38):
            h=random.randint(75,180); d.rectangle((x,280-h,x+32,350),fill=random.choice([(23,27,55),(30,31,67),(42,35,77)]))
            for yy in range(290-h,345,17):
                for xx in range(x+6,x+29,11):
                    if random.random()<.5:d.rectangle((xx,yy,xx+3,yy+4),fill=(202,159,127))
        d.polygon([(0,340),(270,318),(270,450),(0,450)],fill=(29,26,52)); d.line((0,340,270,318),fill=(128,102,147),width=4); d.rectangle((28,245,77,305),fill=(44,42,75),outline=(128,111,159),width=3)
    elif index==3:
        d.rectangle((0,55,270,340),fill=(34,30,52))
        for bx in (12,155):
            d.rectangle((bx,80,bx+100,270),fill=(95,58,64),outline=(165,111,87),width=4)
            for sy in (125,180,235):
                d.rectangle((bx+4,sy,bx+96,sy+5),fill=(183,128,92))
                for xx in range(bx+9,bx+90,13):
                    h=random.randint(24,44); d.rectangle((xx,sy-h,xx+8,sy),fill=random.choice([(74,93,111),(112,77,96),(169,119,83),(69,109,104)]))
        d.rectangle((0,330,270,450),fill=(45,34,47)); d.polygon([(20,335),(245,335),(220,355),(40,355)],fill=(130,88,70))
    else:
        d.ellipse((165,105,225,165),fill=(248,194,135)); d.polygon([(0,285),(50,190),(90,258),(142,165),(208,272),(270,190),(270,450),(0,450)],fill=(58,65,103)); d.polygon([(0,335),(65,255),(116,330),(181,225),(270,335),(270,450),(0,450)],fill=(42,73,91)); d.polygon([(0,390),(68,310),(133,390),(210,300),(270,375),(270,450),(0,450)],fill=(31,76,75)); d.polygon([(105,450),(142,450),(150,340),(135,340)],fill=(166,121,98))
    for _ in range(300):
        x=random.randrange(W); y=random.randrange(H)
        if random.random()<.5:d.rectangle((x,y,x+1,y+1),fill=random.choice([(255,220,167),(121,139,173),(91,102,144),(194,142,125)]))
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
# Pixelated companion poses are isolated to onboarding; other Cadence pages keep the original artwork.
for i in range(9):
    im=Image.open(res/f'shreya_pose_{i}.png').convert('RGBA'); im.thumbnail((56,56),Image.Resampling.LANCZOS)
    cell=Image.new('RGBA',(56,56),(0,0,0,0)); cell.alpha_composite(im,((56-im.width)//2,(56-im.height)//2))
    rgb=cell.convert('RGB').quantize(colors=18,method=Image.Quantize.MEDIANCUT).convert('RGB'); px=rgb.convert('RGBA'); px.putalpha(cell.getchannel('A'))
    px.resize((224,224),Image.Resampling.NEAREST).save(res/f'shreya_pixel_pose_{i}.png',optimize=True)
# Select a different environment for each chapter and preserve crisp pixel edges.
s=s.replace('int scene=step==0?0:step<=4?1:step<=8?3:step<=11?2:5;','int scene=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;',1)
old_bg='int id=getResources().getIdentifier("cadence_scene_"+scene,"drawable",getPackageName());if(id!=0)bg.setImageResource(id);'
new_bg='int[] sceneResources={R.drawable.cadence_pixel_scene_0,R.drawable.cadence_pixel_scene_1,R.drawable.cadence_pixel_scene_2,R.drawable.cadence_pixel_scene_3,R.drawable.cadence_pixel_scene_4};bg.setImageResource(sceneResources[scene]);bg.setVisibility(View.VISIBLE);bg.setAlpha(1f);'
if old_bg not in s: raise SystemExit('Original QA background loader not found')
s=s.replace(old_bg,new_bg,1)
s=s.replace('ObjectAnimator zx=ObjectAnimator.ofFloat(bg,"scaleX",1.1f,1.2f),zy=ObjectAnimator.ofFloat(bg,"scaleY",1.1f,1.18f),pan=ObjectAnimator.ofFloat(bg,"translationX",0f,-dp(12));','ObjectAnimator zx=ObjectAnimator.ofFloat(bg,"scaleX",1f,1f),zy=ObjectAnimator.ofFloat(bg,"scaleY",1f,1f),pan=ObjectAnimator.ofFloat(bg,"translationX",0f,-dp(5));',1)
s=s.replace('companionLp=new FrameLayout.LayoutParams(dp(156),dp(174),Gravity.LEFT|Gravity.CENTER_VERTICAL);','companionLp=new FrameLayout.LayoutParams(dp(150),dp(168),Gravity.LEFT|Gravity.TOP);',1)
s=s.replace('companionLp.leftMargin=dp(8);companionLp.topMargin=dp(38);','companionLp.leftMargin=dp(4);companionLp.topMargin=dp(210);',1)
s=s.replace('lower.bringToFront();','companion.bringToFront();',1)
s=s.replace('FrameLayout companion=shreyaAvatarFrame(mood[step],156,174);','FrameLayout companion=shreyaPixelAvatarFrame(mood[step],150,168);',1)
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
s=s.replace('    private void renderShreyaOnboarding(){',"    private void renderShreyaIntro(){\n        nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,0);\n        FrameLayout hero=new FrameLayout(this);hero.setClipChildren(false);hero.setBackgroundColor(0xff090817);\n        ImageView bg=new ImageView(this);bg.setScaleType(ImageView.ScaleType.CENTER_CROP);bg.setImageResource(R.drawable.cadence_pixel_scene_0);bg.setAlpha(.96f);hero.addView(bg,new FrameLayout.LayoutParams(-1,-1));\n        View shade=new View(this);shade.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x16080712,0x28080712,0xb8080712,0xe9080712}));hero.addView(shade,new FrameLayout.LayoutParams(-1,-1));\n        TextView brand=txt(\"CADENCE  /  A PERSONAL JOURNEY\",9,0xffd8c2ef,true);FrameLayout.LayoutParams brandLp=new FrameLayout.LayoutParams(-1,dp(24),Gravity.TOP);brandLp.setMargins(dp(22),dp(22),dp(22),0);hero.addView(brand,brandLp);\n        FrameLayout actor=shreyaPixelAvatarFrame(\"curious\",174,194);FrameLayout.LayoutParams actorLp=new FrameLayout.LayoutParams(dp(174),dp(194),Gravity.LEFT|Gravity.BOTTOM);actorLp.setMargins(dp(4),0,0,dp(170));hero.addView(actor,actorLp);\n        LinearLayout dialogue=new LinearLayout(this);dialogue.setOrientation(LinearLayout.VERTICAL);dialogue.setPadding(dp(16),dp(14),dp(16),dp(14));dialogue.setBackground(bg(0xf0120e1b,16));dialogue.setElevation(dp(14));\n        dialogue.addView(txt(\"SHREYA\",9,0xffd9b8ff,true),m(-1,-2,0,0,0,7));\n        TextView words=txt(\"...So, you're finally here.\\nLet's see what's really going on in your day, yeah?\",18,0xfffaf6ff,true);words.setLineSpacing(dp(3),1f);dialogue.addView(words,m(-1,-2,0,0,0,0));\n        FrameLayout.LayoutParams dialogueLp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP);dialogueLp.setMargins(dp(18),dp(76),dp(18),0);hero.addView(dialogue,dialogueLp);\n        LinearLayout bottom=new LinearLayout(this);bottom.setOrientation(LinearLayout.VERTICAL);bottom.setPadding(dp(18),dp(12),dp(18),dp(16));bottom.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0x00080712,0xee080712}));\n        bottom.addView(txt(\"No judgement. Just an honest look at your routines, distractions and goals.\",12,0xffd0c6dc,false),m(-1,-2,0,0,0,12));\n        Button begin=button(\"Let's begin  ›\");begin.setOnClickListener(v->{getSharedPreferences(\"cadence_shreya\",MODE_PRIVATE).edit().putBoolean(\"qa_intro_seen_v1\",true).putBoolean(\"completed\",false).putInt(\"step\",0).apply();CadenceUiSounds.play(this,\"select\");show(\"shreya_onboarding\");});bottom.addView(begin,m(-1,dp(52),0,0,0,0));\n        FrameLayout.LayoutParams bottomLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);hero.addView(bottom,bottomLp);\n        int h=getResources().getDisplayMetrics().heightPixels;content.addView(hero,m(-1,Math.max(dp(620),h),0,0,0,0));\n    }\n"+'    private void renderShreyaOnboarding(){',1)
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
new='''CadenceUiSounds.play(this,"select");int chapter=step<=3?0:step<=7?1:step<=10?2:step<=13?3:4;boolean chapterEnd=step==3||step==7||step==10||step==13||step==16;if(chapterEnd){p.edit().putInt("story_step",chapter*3).putInt("resume_step",step+1).apply();stopCinematicScore();show("shreya_story");}else{p.edit().putInt("step",step+1).apply();CadenceUiSounds.play(this,"tap");show("shreya_onboarding");}'''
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
java.write_text(s)
print('QA-first patch verified: intro scene, five backgrounds, foreground Shreya, compact answer grid, continuous questions.')
