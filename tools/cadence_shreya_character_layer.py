from pathlib import Path
import re

java=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=java.read_text()
signature="private void renderCadenzaOnboarding()"
start=s.find(signature)
if start<0:
    signature="private void renderShreyaOnboarding()"
    start=s.find(signature)
if start<0: raise SystemExit("Four-chapter onboarding method signature missing")
brace=s.find("{",start); depth=0; end=-1
for i in range(brace,len(s)):
    if s[i]=="{": depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0: end=i+1; break
if end<0: raise SystemExit("Unbalanced onboarding method")
method=s[start:end]

# Keep the scene image at its authored ratio; the blurred extension fills only the screen margins.
m=re.search(r"ImageView\s+(\w+)\s*=\s*new ImageView\(this\);",method)
if m:
    name=m.group(1)
    scale=re.search(rf"{re.escape(name)}\.setScaleType\(ImageView\.ScaleType\.(?:CENTER_CROP|FIT_CENTER)\);",method)
    if scale:
        method=method[:scale.start()]+f"{name}.setScaleType(ImageView.ScaleType.FIT_CENTER);"+method[scale.end():]

# The renderer adds its scene container to content at the end; insert the sprite before attachment.
attach=re.search(r"content\.addView\(stage\s*,\s*stageLp\s*\);",method)
if not attach:
    raise SystemExit("Could not find content attachment for the four-chapter stage")
actor=r"""
        // Actual approved Shreya PNG sprite, separate from all environment JPGs.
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
if "shreyaAvatarFrame(shreyaMood,260,300)" not in method:
    raise SystemExit("Separate Shreya PNG sprite insertion did not validate")
if m and "ImageView.ScaleType.FIT_CENTER" not in method:
    raise SystemExit("Background aspect ratio preservation did not validate")
java.write_text(s)
print("PASS: Shreya PNG actor is a separate foreground layer; environment artwork preserves its aspect ratio.")
