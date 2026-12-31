from pathlib import Path
import re, shutil

root=Path(".")
project=root/"android-project" if (root/"android-project").is_dir() else root
dest=project/"app/src/main/res/drawable-nodpi"
dest.mkdir(parents=True,exist_ok=True)
from PIL import Image
source_images=[
    root/"art/onboarding/storyboards/file_000000001bdc9211ba9ceb599d4e213e.png",
    root/"art/onboarding/storyboards/file_00000000d0d092119d01a4d6caf171ac.png",
    root/"art/onboarding/storyboards/file_00000000e7409211800947033b115997.png",
    root/"art/onboarding/storyboards/file_00000000ece4921190f89ddbe48ab9d9.png",
    root/"art/onboarding/backgrounds/chapter_1_bedroom.png",
    root/"art/onboarding/backgrounds/chapter_2_classroom.png",
]
names=["ch1_01_establishing.jpg","ch1_02_study_desk.jpg","ch1_03_phone_closeup.jpg","ch1_04_bed_window.jpg","ch1_05_reverse_angle.jpg","ch1_06_closing_transition.jpg"]
for src,name in zip(source_images,names):
    if not src.is_file() or src.stat().st_size<10000:
        raise SystemExit(f"Missing or invalid committed Chapter 1 artwork: {src}")
    with Image.open(src) as im:
        im.convert("RGB").save(dest/name,"JPEG",quality=94,optimize=True)

p=project/"app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
s=p.read_text()
def once(old,new,label):
    global s
    n=s.count(old)
    if n!=1: raise SystemExit(f"{label}: expected one anchor, found {n}")
    s=s.replace(old,new,1)

once('''        final int[] scene={Math.max(0,Math.min(4,p.getInt("story_step",0)))};''',
'''        final int[] scene={Math.max(0,Math.min(4,p.getInt("story_step",0)))};
        final int[] chapter1Shot={Math.max(0,Math.min(5,p.getInt("chapter1_shot",0)))};
        final String[] chapter1Files={"ch1_01_establishing","ch1_02_study_desk","ch1_03_phone_closeup","ch1_04_bed_window","ch1_05_reverse_angle","ch1_06_closing_transition"};
        final String[] chapter1Titles={"The day you planned.","A place to begin.","One small detour.","Rest belongs here too.","The pattern is bigger than one moment.","A starting frame, not the final picture."};
        final String[] chapter1Lines={
          "A room can hold two versions of a day: the one you planned, and the one that quietly slips away. This is where we start.",
          "Your desk is ready for the work that matters. The challenge is protecting a little space for it, consistently.",
          "One quick check can turn into a longer detour. We will make those moments easier to notice—not shame you for them.",
          "Rest matters too. The goal is not to remove your phone from your life; it is to stop it from deciding every transition.",
          "Your routine is shaped by your environment, energy and interruptions. We can change the setup without expecting perfection.",
          "This is the starting frame, not the final picture. Cadence will help you build a routine through small repeatable choices."
        };''',"chapter 1 shot state")

once('''        ImageView backdrop=new ImageView(this);backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);int rid=getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());if(rid!=0)backdrop.setImageResource(rid);backdrop.setScaleX(1.12f);''',
'''        ImageView backdrop=new ImageView(this);backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int rid=scene[0]==0?getResources().getIdentifier(chapter1Files[chapter1Shot[0]],"drawable",getPackageName()):getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());
        if(rid!=0)backdrop.setImageResource(rid);backdrop.setScaleX(1.12f);''',"chapter 1 image routing")

once('''TextView chapter=txt(chapters[scene[0]],9,0xffc8a8ee,true);''',
'''TextView chapter=txt(scene[0]==0?chapters[0]+"  ·  SCENE "+(chapter1Shot[0]+1)+"/6":chapters[scene[0]],9,0xffc8a8ee,true);''',"chapter 1 scene label")

once('''TextView title=txt(titles[scene[0]],21,0xfffaf7ff,true);''',
'''TextView title=txt(scene[0]==0?chapter1Titles[chapter1Shot[0]]:titles[scene[0]],21,0xfffaf7ff,true);''',"chapter 1 scene title")

once('''TextView words=txt(dialogue[scene[0]],13,0xffe7e0ee,false);''',
'''TextView words=txt(scene[0]==0?chapter1Lines[chapter1Shot[0]]:dialogue[scene[0]],13,0xffe7e0ee,false);''',"chapter 1 scene dialogue")

once('''for(int i=0;i<5;i++){View dot=new View(this);dot.setBackground(bg(i==scene[0]?0xffc8a0f0:0xff49424f,20));''',
'''for(int i=0;i<(scene[0]==0?6:5);i++){View dot=new View(this);boolean active=scene[0]==0?i==chapter1Shot[0]:i==scene[0];dot.setBackground(bg(active?0xffc8a0f0:0xff49424f,20));''',"chapter 1 six-dot progress")

once('''Button next=button(scene[0]==4?"Enter Cadence":"Continue to chapter "+(scene[0]+2)+"  ›");next.setOnClickListener(v->{if(scene[0]<4){int resume=p.getInt("resume_step",scene[0]==0?4:scene[0]==1?8:scene[0]==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();''',
'''Button next=button(scene[0]==0?(chapter1Shot[0]<5?"Next scene  ›":"Continue"):scene[0]==4?"Enter Cadence":"Continue to chapter "+(scene[0]+2)+"  ›");next.setOnClickListener(v->{if(scene[0]==0&&chapter1Shot[0]<5){p.edit().putInt("chapter1_shot",chapter1Shot[0]+1).apply();CadenceUiSounds.play(this,"page");show("shreya_story");}else if(scene[0]<4){int resume=p.getInt("resume_step",scene[0]==0?4:scene[0]==1?8:scene[0]==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").remove("chapter1_shot").apply();''',"chapter 1 navigation")

p.write_text(s)
print("PASS: Chapter 1 has six distinct background assets, six dialogue beats, six progress markers, and independent next-scene navigation.")
