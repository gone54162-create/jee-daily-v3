from pathlib import Path
import re, sys

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(".")
activity=root/"app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
gradle=root/"app/build.gradle"
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a); depth=0; quoted=False; escaped=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quoted:
            if escaped: escaped=False
            elif ch=="\\": escaped=True
            elif ch=='"': quoted=False
        elif ch=='"': quoted=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return a,i+1
    raise RuntimeError("Unclosed method: "+signature)

def statement_end(src,start):
    par=0; brace=0; bracket=0; quoted=False; escaped=False
    for i in range(start,len(src)):
        ch=src[i]
        if quoted:
            if escaped: escaped=False
            elif ch=="\\": escaped=True
            elif ch=='"': quoted=False
            continue
        if ch=='"': quoted=True
        elif ch=='(': par+=1
        elif ch==')': par-=1
        elif ch=='{': brace+=1
        elif ch=='}': brace-=1
        elif ch=='[': bracket+=1
        elif ch==']': bracket-=1
        elif ch==';' and par==0 and brace==0 and bracket==0:return i+1
    raise RuntimeError("Could not find end of Java statement")

# 1) Remove the unwanted app-picker tile from Blocks only. Leave the allowance
# list/cards and the independent Focus setup picker untouched.
a,b=span(s,"    private void renderBlocks()")
blocks=s[a:b]
for marker in ('content.addView(section("CHOOSE DISTRACTING APPS")',
               'content.addView(navCard("Choose apps"'):
    while marker in blocks:
        st=blocks.index(marker)
        en=statement_end(blocks,st)
        blocks=blocks[:st]+blocks[en:]
# Remove any remaining Focus app-picker entry specifically from Blocks.
for marker in ('Choose apps to block','show("focus_apps")',
               'cadenceAppEntryCard("Choose apps to block"'):
    while marker in blocks:
        pos=blocks.index(marker)
        st=blocks.rfind("content.addView(",0,pos)
        if st<0: raise RuntimeError("Found Focus picker reference in Blocks without a removable view statement: "+marker)
        en=statement_end(blocks,st)
        blocks=blocks[:st]+blocks[en:]
# Remove now-empty section header if an earlier patch left it behind.
blocks=re.sub(r'(?m)^[ \t]*content\.addView\(section\("CHOOSE DISTRACTING APPS"\)[^;]*;\s*$',"",blocks)
if any(x in blocks for x in ('Choose apps to block','show("focus_apps")','content.addView(navCard("Choose apps"')):
    raise RuntimeError("Unwanted app chooser still present in Blocks renderer")
if not any(x in blocks for x in ('allowance','Allowance','DAILY LIMIT')):
    raise RuntimeError("Daily app allowance UI not found in Blocks; refusing to remove/change anything")
s=s[:a]+blocks+s[b:]

# 2) Rename the second Checklist slide to Progress and remove JEE-only copy.
for old,new in [
    ("Your daily priorities and JEE progress, kept separate.","Your daily priorities and progress, kept separate."),
    ("02  JEE TRACKER","02  PROGRESS"),
    ("TODAY'S JEE RECORD","TODAY'S RECORD"),
    ("WEEKLY & MONTHLY JEE STATISTICS","WEEKLY & MONTHLY STATISTICS"),
]:
    if old not in s: raise RuntimeError("Missing expected Checklist label: "+old)
    s=s.replace(old,new,1)

# 3) Generalise the onboarding goal question: Competitive exams, not JEE/NEET.
old='{"JEE","NEET","School / board exams","College / university","Personal goals"}'
new='{"Competitive exams","School / board exams","College / university","Personal goals"}'
if old not in s: raise RuntimeError("Could not find the exact JEE/NEET onboarding options")
s=s.replace(old,new,1)

# 4) Give the Schedule > Study session presets entry a purpose-built premium tile.
helper=r'''
    private View cadenceSchedulePresetTile(){
        LinearLayout tile=new LinearLayout(this);
        tile.setGravity(Gravity.CENTER_VERTICAL);
        tile.setPadding(dp(15),dp(14),dp(14),dp(14));
        android.graphics.drawable.GradientDrawable surface=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            new int[]{0xff382847,0xff282131,0xff1c1923});
        surface.setCornerRadius(dp(20));
        surface.setStroke(dp(1),0xff795b91);
        tile.setBackground(surface);
        tile.setElevation(dp(4));

        FrameLayout iconWell=new FrameLayout(this);
        android.graphics.drawable.GradientDrawable iconBg=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xff59416e,0xff352642});
        iconBg.setCornerRadius(dp(15));
        iconWell.setBackground(iconBg);
        TextView glyph=txt("◷",23,0xffead9ff,true);
        glyph.setGravity(Gravity.CENTER);
        iconWell.addView(glyph,new FrameLayout.LayoutParams(-1,-1));
        tile.addView(iconWell,m(dp(48),dp(48),0,0,13,0));

        LinearLayout labels=new LinearLayout(this);
        labels.setOrientation(LinearLayout.VERTICAL);
        labels.setGravity(Gravity.CENTER_VERTICAL);
        labels.addView(txt("YOUR FOCUS LIBRARY",8,0xffc9a9e8,true));
        labels.addView(txt("Study session presets",14,0xfff7f0ff,true),m(-1,-2,0,4,0,3));
        labels.addView(txt("Save and reuse your favourite session setups.",9,0xffc2b5ce,false));
        tile.addView(labels,new LinearLayout.LayoutParams(0,-2,1f));

        TextView arrow=txt("↗",18,0xffe3cafa,true);
        arrow.setGravity(Gravity.CENTER);
        tile.addView(arrow,m(dp(30),dp(38),dp(6),0,0,0));
        tile.setOnClickListener(v->{
            tile.animate().cancel();
            tile.setScaleX(.985f);tile.setScaleY(.985f);
            tile.animate().scaleX(1f).scaleY(1f).setDuration(140)
                .setInterpolator(new android.view.animation.OvershootInterpolator(1.08f)).start();
            CadenceUiSounds.play(this,"select");
            show("session_presets");
        });
        return tile;
    }
'''
if "private View cadenceSchedulePresetTile()" not in s:
    pos=s.rfind("}")
    s=s[:pos]+helper+"\n"+s[pos:]
old='content.addView(navCard("Study session presets","Save and reuse focus sessions",()->show("session_presets")),m(-1,-2,0,10,0,0));'
if old not in s: raise RuntimeError("Could not locate the Schedule study-session preset tile")
s=s.replace(old,'content.addView(cadenceSchedulePresetTile(),m(-1,-2,0,10,0,0));',1)

# Structural regression assertions against the final Java source.
a,b=span(s,"    private void renderBlocks()")
blocks=s[a:b]
assert 'Choose apps to block' not in blocks and 'show("focus_apps")' not in blocks
assert 'INDIVIDUAL DAILY ALLOWANCES' in blocks or 'Daily app allowance' in blocks or 'allowancePackages' in blocks or 'dailyLimitMinutes' in blocks
assert 'cadenceSchedulePresetTile()' in s and 'show("session_presets")' in s
assert '02  PROGRESS' in s and 'JEE TRACKER' not in s
assert '{"Competitive exams","School / board exams"' in s
assert '{"JEE","NEET"' not in s
activity.write_text(s,encoding="utf-8")

g=gradle.read_text(encoding="utf-8")
g=re.sub(r'versionCode\s+\d+',"versionCode 103",g,count=1)
g=re.sub(r"""versionName\s+['"][^'"]+['"]""","versionName '2.03'",g,count=1)
gradle.write_text(g,encoding="utf-8")
assert "versionCode 103" in g and "versionName '2.03'" in g
print("PASS v2.03: Blocks Focus/app chooser removed while allowance UI is retained; Schedule preset tile redesigned; Checklist renamed Progress; onboarding uses Competitive exams.")
