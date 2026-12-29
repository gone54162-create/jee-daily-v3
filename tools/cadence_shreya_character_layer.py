from pathlib import Path
import re

java=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=java.read_text()
signatures=["private void renderShreyaOnboarding()","private void renderCadenzaOnboarding()"]
start=next((s.find(sig) for sig in signatures if s.find(sig)>=0),-1)
if start<0: raise SystemExit("Onboarding renderer not found")
brace=s.find("{",start); depth=0; end=-1
for i in range(brace,len(s)):
    if s[i]=="{": depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0: end=i+1; break
if end<0: raise SystemExit("Unbalanced onboarding renderer")
method=s[start:end]

# Preserve the full 9:16 environment artwork. It is now character-free.
# Only the environment ImageView is changed; the sprite remains its own PNG.
m=re.search(r"ImageView\s+(\w+)\s*=\s*new ImageView\(this\);",method)
if not m: raise SystemExit("Onboarding environment ImageView not found")
image_view=m.group(1)
scale=re.search(rf"{re.escape(image_view)}\.setScaleType\(ImageView\.ScaleType\.(?:CENTER_CROP|FIT_CENTER)\);",method)
if scale:
    method=method[:scale.start()]+f"{image_view}.setScaleType(ImageView.ScaleType.FIT_CENTER);"+method[scale.end():]

# Add Shreya as a separate transparent sprite layer inside the full-screen scene.
# Insert at child index 1: above the environment image, below the dialogue/header layers.
anchor="content.addView(stage,stageLp);"
if method.count(anchor)!=1: raise SystemExit("Final onboarding stage attachment anchor missing")
actor=r"""
        // Shreya is the approved transparent PNG sprite, never baked into the background JPG.
        FrameLayout shreyaActor=shreyaAvatarFrame(moods[step],260,300);
        shreyaActor.setVisibility(View.VISIBLE);
        shreyaActor.setAlpha(1f);
        shreyaActor.setElevation(dp(5));
        FrameLayout.LayoutParams shreyaActorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        shreyaActorLp.bottomMargin=dp(8);
        stage.addView(shreyaActor,Math.min(1,stage.getChildCount()),shreyaActorLp);
"""
method=method.replace(anchor,actor+"\n        "+anchor,1)
s=s[:start]+method+s[end:]

if "shreyaAvatarFrame(moods[step],260,300)" not in method:
    raise SystemExit("Separate Shreya PNG actor layer was not inserted")
if "ImageView.ScaleType.FIT_CENTER" not in method:
    raise SystemExit("Full-scene background fit was not applied")
java.write_text(s)
print("PASS: environment-only scene FIT_CENTER plus separate approved Shreya PNG sprite layer.")
