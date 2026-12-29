from pathlib import Path
import re

java=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=java.read_text()

# Select the actual chapter renderer (the clean source can contain legacy methods too).
candidates=list(re.finditer(r"private\s+void\s+\w*(?:Shreya|Cadenza)\w*Onboarding\s*\([^)]*\)\s*\{",s))
chosen=None
for m in candidates:
    brace=s.find("{",m.start())
    depth=0; end=-1
    for i in range(brace,len(s)):
        if s[i]=="{": depth+=1
        elif s[i]=="}":
            depth-=1
            if depth==0: end=i+1; break
    if end<0: continue
    body=s[m.start():end]
    if "moods" in body and "stage.addView(" in body and "FrameLayout stage" in body:
        chosen=(m.start(),end,body)
        break
if chosen is None:
    raise SystemExit("Could not identify the four-chapter onboarding stage renderer")
start,end,method=chosen

# Preserve the full environment artwork in its intended ratio.
m=re.search(r"ImageView\s+(\w+)\s*=\s*new ImageView\(this\);",method)
if m:
    name=m.group(1)
    scale=re.search(rf"{re.escape(name)}\.setScaleType\(ImageView\.ScaleType\.(?:CENTER_CROP|FIT_CENTER)\);",method)
    if scale:
        method=method[:scale.start()]+f"{name}.setScaleType(ImageView.ScaleType.FIT_CENTER);"+method[scale.end():]

# Add the actual transparent Shreya PNG above the first scene/background child.
# This is a separate Android ImageView created by shreyaAvatarFrame(), not part of the JPG.
actor=r"""
        // Separate approved Shreya PNG sprite layer; environment JPGs contain no character.
        FrameLayout shreyaActor=shreyaAvatarFrame(moods[step],260,300);
        shreyaActor.setVisibility(View.VISIBLE);
        shreyaActor.setAlpha(1f);
        shreyaActor.setElevation(dp(5));
        FrameLayout.LayoutParams shreyaActorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        shreyaActorLp.bottomMargin=dp(8);
        stage.addView(shreyaActor,1,shreyaActorLp);
"""
if "shreyaAvatarFrame(moods[step],260,300)" not in method:
    adds=list(re.finditer(r"stage\.addView\([^;]+;",method))
    if not adds: raise SystemExit("No scene child attachment found in onboarding stage")
    # Add after first scene child; subsequent shade, dialogue and answer layers remain above it.
    at=adds[0].end()
    method=method[:at]+"\n"+actor+method[at:]

s=s[:start]+method+s[end:]
if "shreyaAvatarFrame(moods[step],260,300)" not in method:
    raise SystemExit("Separate Shreya PNG layer validation failed")
if "ImageView.ScaleType.FIT_CENTER" not in method:
    raise SystemExit("Full scene aspect-ratio preservation validation failed")
java.write_text(s)
print("PASS: selected actual four-chapter renderer; added separate transparent Shreya PNG actor.")
