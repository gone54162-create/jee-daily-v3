from pathlib import Path

activity=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a); depth=0; quoted=False; escaped=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quoted:
            if escaped: escaped=False
            elif ch=="\\\\": escaped=True
            elif ch=='"': quoted=False
        elif ch=='"': quoted=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return a,i+1
    raise RuntimeError("Unclosed method: "+signature)

def method(src, signature):
    a,b=span(src,signature)
    return src[a:b]

# Remove the stale Focus picker card from Blocks even if its label/action was
# reintroduced by an earlier patch under different surrounding card wording.
a,b=span(s,"    private void renderBlocks()")
blocks=s[a:b]
while "Choose apps to block" in blocks:
    pos=blocks.index("Choose apps to block")
    start=blocks.rfind("content.addView(",0,pos)
    if start<0: start=blocks.rfind("\\n",0,pos)+1
    par=0; quoted=False; escaped=False; end=None
    for i in range(start,len(blocks)):
        ch=blocks[i]
        if quoted:
            if escaped: escaped=False
            elif ch=="\\\\": escaped=True
            elif ch=='"': quoted=False
            continue
        if ch=='"': quoted=True
        elif ch=='(': par+=1
        elif ch==')': par-=1
        elif ch==';' and par==0:
            end=i+1;break
    if end is None: raise RuntimeError("Could not safely remove stale Focus card from Blocks")
    blocks=blocks[:start]+blocks[end:]
s=s[:a]+blocks+s[b:]
a,b=span(s,"    private void renderBlocks()")
if "Choose apps to block" in s[a:b] or 'show("focus_apps")' in s[a:b]:
    raise RuntimeError("Focus chooser still present in Blocks")

# Refined translucent tile surface: visible depth, a quiet violet edge and
# enough contrast for the counters, progress and task controls.
helper='''
    private LinearLayout checklistGlassCard(){
        LinearLayout surface=new LinearLayout(this);
        surface.setOrientation(LinearLayout.VERTICAL);
        android.graphics.drawable.GradientDrawable glass=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            new int[]{0xC9362B43,0xB92A2435,0xB522202D});
        glass.setCornerRadius(dp(19));
        glass.setStroke(dp(1),0x665F4C75);
        surface.setBackground(glass);
        surface.setElevation(dp(2));
        return surface;
    }
'''
if "private LinearLayout checklistGlassCard()" not in s:
    pos=s.rfind("}")
    s=s[:pos]+helper+"\\n"+s[pos:]

# Use glass tiles consistently across the complete Checklist page.
for sig in [
    "    private void renderJeeDaily()",
    "    private View jeeCounterCard(",
    "    private void addJeeWeeklyChart(",
    "    private void addJeeMonthlySummary("
]:
    a,b=span(s,sig)
    chunk=s[a:b].replace("=card();","=checklistGlassCard();")
    s=s[:a]+chunk+s[b:]

# Turn each checkbox into its own light, transparent tile rather than a
# floating control on a large opaque slab.
old='''            checklist.addView(box,m(-1,-2,0,0,0,1));'''
new='''            LinearLayout taskTile=checklistGlassCard();
            taskTile.setOrientation(LinearLayout.HORIZONTAL);
            taskTile.setGravity(Gravity.CENTER_VERTICAL);
            taskTile.setPadding(dp(10),dp(4),dp(10),dp(4));
            taskTile.addView(box,new LinearLayout.LayoutParams(-1,-2));
            checklist.addView(taskTile,m(-1,-2,0,dp(4),0,dp(4)));'''
if old not in s: raise RuntimeError("Checklist task row anchor missing")
s=s.replace(old,new,1)

# Replace heavy black inner surfaces and progress tracks with softer glass tones.
s=s.replace('box.setBackground(bg(0xff393342,11));','box.setBackground(bg(0x99584A68,11));',1)
s=s.replace('0xff393441));','0xff55495f));',2)
s=s.replace('0xff302b38,7','0x99574b62,7')

activity.write_text(s,encoding="utf-8")
print("PASS v96: stale Focus chooser removed from Blocks; Checklist counters, targets, weekly/monthly stats and task rows use translucent purple glass tiles.")
