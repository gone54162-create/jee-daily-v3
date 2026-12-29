from pathlib import Path
import re

java=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=java.read_text()
signature="private void renderCadenzaOnboarding()"
start=s.find(signature)
if start<0: raise SystemExit("Four-chapter onboarding method signature missing")
brace=s.find("{",start)
depth=0; end=-1; state="code"; escaped=False; i=brace
while i<len(s):
    ch=s[i]; nxt=s[i+1] if i+1<len(s) else ""
    if state=="string":
        if escaped: escaped=False
        elif ch=="\\": escaped=True
        elif ch=='"': state="code"
    elif state=="char":
        if escaped: escaped=False
        elif ch=="\\": escaped=True
        elif ch=="'": state="code"
    elif state=="line":
        if ch=="\n": state="code"
    elif state=="block":
        if ch=="*" and nxt=="/": state="code"; i+=1
    else:
        if ch=='"': state="string"
        elif ch=="'": state="char"
        elif ch=="/" and nxt=="/": state="line"; i+=1
        elif ch=="/" and nxt=="*": state="block"; i+=1
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0: end=i+1; break
    i+=1
if end<0: raise SystemExit("Could not parse full onboarding method body")
method=s[start:end]

# Preserve the authored scene image ratio.
m=re.search(r"ImageView\s+(\w+)\s*=\s*new ImageView\(this\);",method)
if m:
    name=m.group(1)
    scale=re.search(rf"{re.escape(name)}\.setScaleType\(ImageView\.ScaleType\.(?:CENTER_CROP|FIT_CENTER)\);",method)
    if scale:
        method=method[:scale.start()]+f"{name}.setScaleType(ImageView.ScaleType.FIT_CENTER);"+method[scale.end():]

# Add the approved Shreya PNG as a separate foreground actor, not in the background JPG.
attach=re.search(r"content\.addView\(stage\s*,\s*stageLp\s*\);",method)
if not attach: raise SystemExit("Could not find full stage attachment after parsing method")
actor=r"""
        String shreyaMood=step==0?"welcome":(step%3==0?"wave":step%3==1?"curious":"thinking");
        FrameLayout shreyaActor=shreyaAvatarFrame(shreyaMood,260,300);
        shreyaActor.setVisibility(View.VISIBLE);
        shreyaActor.setAlpha(1f);
        FrameLayout.LayoutParams shreyaActorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        shreyaActorLp.bottomMargin=dp(8);
        stage.addView(shreyaActor,Math.min(1,stage.getChildCount()),shreyaActorLp);
"""
method=method[:attach.start()]+actor+"\n        "+method[attach.start():]
s=s[:start]+method+s[end:]
if "shreyaAvatarFrame(shreyaMood,260,300)" not in method: raise SystemExit("Separate Shreya PNG sprite missing after insertion")
java.write_text(s)
print("PASS: full onboarding method parsed; separate approved Shreya PNG actor inserted into stage.")
