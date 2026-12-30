from pathlib import Path
import re

activity=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
gradle=Path("app/build.gradle")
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
    par=brace=bracket=0; quoted=False; escaped=False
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
    raise RuntimeError("Could not find Java statement end")

# FIX 1: remove the exact "PERSONALISE YOUR BLOCK LIST" Focus-picker tile
# from the Blocks renderer. It was created as blockActionCard(... show("apps"))
# by the earlier UI repair, so previous patches searching for navCard/focus_apps
# could not see it. Do not touch the Daily App Allowance card or Focus setup.
a,b=span(s,"    private void renderBlocks()")
blocks=s[a:b]
markers=('blockActionCard("Choose apps"',
         '"PERSONALISE YOUR BLOCK LIST"',
         '"Pick the apps Cadence should restrict during Focus."')
removed=0
while markers[0] in blocks:
    pos=blocks.index(markers[0])
    start=blocks.rfind("content.addView(",0,pos)
    if start<0: raise RuntimeError("Found Blocks focus tile without a content.addView statement")
    end=statement_end(blocks,start)
    statement=blocks[start:end]
    if markers[1] not in statement and markers[2] not in statement:
        raise RuntimeError("Refusing to remove a different Choose apps card from Blocks")
    blocks=blocks[:start]+blocks[end:]
    removed+=1
if removed!=1:
    raise RuntimeError("Expected exactly one PERSONALISE YOUR BLOCK LIST tile in Blocks; removed "+str(removed))
if any(x in blocks for x in markers):
    raise RuntimeError("Focus block-list tile still exists in renderBlocks")
if not any(x in blocks for x in ('Daily app allowance','Choose apps for daily allowances','allowance_apps')):
    raise RuntimeError("Daily App Allowance entry missing; refusing to build")
# The unrelated SHORT-FORM FEEDS and advanced protection sections remain intact.
assert 'SHORT-FORM FEEDS' in blocks
s=s[:a]+blocks+s[b:]

# FIX 2: remember the active Checklist slide when a counter refreshes the page.
# Counter +/- callbacks intentionally refresh the page to recalculate target
# progress and weekly/monthly stats; preserve ViewFlipper's selected child.
field="    private int checklistActiveSlide = 0;\n"
if field not in s:
    class_marker="public class CadenceActivity extends Activity {\n"
    if class_marker not in s: raise RuntimeError("CadenceActivity class declaration missing")
    s=s.replace(class_marker,class_marker+field,1)

a,b=span(s,"    private void renderJeeDaily()")
render=s[a:b]
old_daily='Runnable selectDaily=()->{slides.setDisplayedChild(0);'
old_jee='Runnable selectJee=()->{slides.setDisplayedChild(1);'
if old_daily not in render or old_jee not in render:
    raise RuntimeError("Checklist slide selector callbacks not found")
render=render.replace(old_daily,'Runnable selectDaily=()->{checklistActiveSlide=0;slides.setDisplayedChild(0);',1)
render=render.replace(old_jee,'Runnable selectJee=()->{checklistActiveSlide=1;slides.setDisplayedChild(1);',1)
old_tail='dailyTab.setOnClickListener(v->selectDaily.run());jeeTab.setOnClickListener(v->selectJee.run());dailyTab.setBackground(bg(0xff382747,12));'
new_tail='dailyTab.setOnClickListener(v->selectDaily.run());jeeTab.setOnClickListener(v->selectJee.run());if(checklistActiveSlide==1)selectJee.run();else selectDaily.run();'
if old_tail not in render:
    raise RuntimeError("Checklist tab initialization anchor missing")
render=render.replace(old_tail,new_tail,1)
s=s[:a]+render+s[b:]

# Regression checks: the Blocks tile is gone, allowance and Shorts remain;
# all tab/swipe paths update state and the render restores the saved slide.
a,b=span(s,"    private void renderBlocks()")
blocks=s[a:b]
assert 'blockActionCard("Choose apps"' not in blocks
assert '"PERSONALISE YOUR BLOCK LIST"' not in blocks
assert 'Daily app allowance' in blocks or 'allowance_apps' in blocks
assert 'SHORT-FORM FEEDS' in blocks
a,b=span(s,"    private void renderJeeDaily()")
render=s[a:b]
assert 'checklistActiveSlide=0;slides.setDisplayedChild(0)' in render
assert 'checklistActiveSlide=1;slides.setDisplayedChild(1)' in render
assert 'if(checklistActiveSlide==1)selectJee.run();else selectDaily.run();' in render
assert 'slides.setOnTouchListener' in render
assert 'show("jee_daily")' in s[s.find("private View jeeCounterCard"):s.find("private Button jeeStepButton")]
activity.write_text(s,encoding="utf-8")

g=gradle.read_text(encoding="utf-8")
g=re.sub(r'versionCode\s+\d+',"versionCode 104",g,count=1)
g=re.sub(r"""versionName\s+['"][^'"]+['"]""","versionName '2.04'",g,count=1)
gradle.write_text(g,encoding="utf-8")
assert "versionCode 104" in g and "versionName '2.04'" in g
print("PASS v2.04: exact PERSONALISE YOUR BLOCK LIST card removed only from Blocks; Daily App Allowance and Shorts retained; Checklist slide state restored after counter refresh.")
