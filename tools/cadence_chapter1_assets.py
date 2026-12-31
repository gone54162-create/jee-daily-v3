from pathlib import Path
import shutil, sys

root = Path(sys.argv[1])
assets = root.parent / "chapter1-assets"
dest = root / "app/src/main/res/drawable-nodpi"
dest.mkdir(parents=True, exist_ok=True)
mapping = {
    "ch1_01_establishing.jpg": "ch1_01_establishing.jpg",
    "ch1_02_study_desk.jpg": "ch1_02_study_desk.jpg",
    "ch1_03_phone_closeup.jpg": "ch1_03_phone_closeup.jpg",
    "ch1_04_bed_window.jpg": "ch1_04_bed_window.jpg",
    "ch1_05_reverse_angle.jpg": "ch1_05_reverse_angle.jpg",
    "ch1_06_closing_transition.jpg": "ch1_06_closing_transition.jpg",
}
for src, name in mapping.items():
    p = assets / src
    if not p.is_file() or p.stat().st_size < 10000:
        raise SystemExit(f"Missing or invalid Chapter 1 background: {p}")
    shutil.copy2(p, dest / name)

activity = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
s = activity.read_text()
needle = '        final int[] scene={Math.max(0,Math.min(4,p.getInt("story_step",0)))};'
if needle not in s: raise SystemExit("Story scene state not found")
s = s.replace(needle, needle + '\n        final int[] chapter1Shot={Math.max(0,Math.min(5,p.getInt("chapter1_shot",0)))};', 1)

needle = '        ImageView backdrop=new ImageView(this);backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);int rid=getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());if(rid!=0)backdrop.setImageResource(rid);'
repl = '''        ImageView backdrop=new ImageView(this);backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int rid=scene[0]==0?getResources().getIdentifier(String.format(java.util.Locale.ROOT,"ch1_%02d_%s",chapter1Shot[0]+1,new String[]{"establishing","study_desk","phone_closeup","bed_window","reverse_angle","closing_transition"}[chapter1Shot[0]]),"drawable",getPackageName()):getResources().getIdentifier("cadence_scene_"+backgrounds[scene[0]],"drawable",getPackageName());
        if(rid!=0)backdrop.setImageResource(rid);'''
if needle not in s: raise SystemExit("Backdrop resource line not found")
s = s.replace(needle, repl.replace(needle, '        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);TextView title=txt(titles[scene[0]],21,0xfffaf7ff,true);'), 1)

needle = '        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);copy.setGravity(Gravity.CENTER_VERTICAL);TextView title=txt(titles[scene[0]],21,0xfffaf7ff,true);'
repl = '''        final String[] chapterOneLines={
            "A room can hold two versions of a day: the one you planned, and the one that quietly slips away. This is where we start.",
            "Your desk is ready for the work that matters. The challenge is protecting a little space for it, consistently.",
            "One quick check can turn into a longer detour. We will make those moments easier to notice—not shame you for them.",
            "Rest matters too. The goal is not to remove your phone from your life; it is to stop it from deciding every transition.",
            "Your routine is shaped by your environment, energy and interruptions. We can change the setup without expecting perfection.",
            "This is the starting frame, not the final picture. Cadence will help you build a routine through small repeatable choices."
        };
        final String storyLine=scene[0]==0?chapterOneLines[chapter1Shot[0]]:dialogue[scene[0]];
        LinearLayout copy=new LinearLayout(this);copy.setOrientation(LinearLayout.VERTICAL);TextView title=txt(titles[scene[0]],21,0xfffaf7ff,true);'''
if needle not in s: raise SystemExit("Dialogue copy block not found")
s = s.replace(needle, repl, 1)
s = s.replace('TextView words=txt(dialogue[scene[0]],13,0xffe7e0ee,false);', 'TextView words=txt(storyLine,13,0xffe7e0ee,false);', 1)
s = s.replace('        Button next=button(scene[0]==4?"Enter Cadence":"Continue to chapter "+(scene[0]+2)+"  ›");next.setOnClickListener(v->{if(scene[0]<4){', '''        Button next=button(scene[0]==0?(chapter1Shot[0]<5?"Next scene  ›":"Continue"):(scene[0]==4?"Enter Cadence":"Continue"));next.setOnClickListener(v->{if(scene[0]==0&&chapter1Shot[0]<5){p.edit().putInt("chapter1_shot",chapter1Shot[0]+1).apply();CadenceUiSounds.play(this,"page");show("shreya_story");}else if(scene[0]<4){''', 1)
s = s.replace('remove("story_step").remove("resume_step").apply();stopCinematicScore();CadenceUiSounds.play(this,"page");show("shreya_onboarding");', 'remove("story_step").remove("resume_step").remove("chapter1_shot").apply();stopCinematicScore();CadenceUiSounds.play(this,"page");show("shreya_onboarding");', 1)
s = s.replace('for(int i=0;i<5;i++){View dot=new View(this);dot.setBackground(bg(i==scene[0]?0xffc8a0f0:0xff49424f,20));', 'for(int i=0;i<(scene[0]==0?6:5);i++){View dot=new View(this);boolean active=scene[0]==0?i==chapter1Shot[0]:i==scene[0];dot.setBackground(bg(active?0xffc8a0f0:0xff49424f,20));', 1)
s = s.replace('TextView chapter=txt(chapters[scene[0]],9,0xffc8a8ee,true);', 'TextView chapter=txt(scene[0]==0?chapters[0]+"  ·  SCENE "+(chapter1Shot[0]+1)+"/6":chapters[scene[0]],9,0xffc8a8ee,true);', 1)
s = s.replace('        speakShreya(dialogue[scene[0]]);', '        speakShreya(storyLine);', 1)
activity.write_text(s)
print("Chapter 1 six-shot cutscene backgrounds and per-shot progression integrated.")
