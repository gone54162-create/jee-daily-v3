from pathlib import Path
import re

java = Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = java.read_text()

# The character is a separate transparent PNG sprite from the approved Shreya atlas.
# Never use a storyboard/composite JPG as the source of Shreya.
marker = "        // SHREYA_ONBOARDING_FOREGROUND_LAYER"
if marker in s:
    start=s.index(marker)
    end_marker=".setInterpolator(new android.view.animation.DecelerateInterpolator(1.25f)).start();"
    end=s.index(end_marker,start)+len(end_marker)
    s=s[:start]+s[end:]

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

# Scene art is environment-only. Use the entire portrait composition; cropping is reserved
# only for the non-character environment and is not used for Shreya.
if "ImageView backdrop=new ImageView(this);" not in method:
    raise SystemExit("Onboarding background ImageView anchor missing")
method=method.replace("backdrop.setScaleType(ImageView.ScaleType.CENTER_CROP);",
                      "backdrop.setScaleType(ImageView.ScaleType.FIT_CENTER);",1)
anchor="stage.addView(backdrop,new FrameLayout.LayoutParams(-1,-1));"
if method.count(anchor)!=1: raise SystemExit("Backdrop attachment anchor missing or ambiguous")
actor=r"""
        // Separate transparent sprite: actual approved Shreya PNG, not a character baked into the background.
        FrameLayout shreyaActor=shreyaAvatarFrame(moods[step],260,300);
        shreyaActor.setVisibility(View.VISIBLE);
        shreyaActor.setAlpha(1f);
        shreyaActor.setElevation(dp(5));
        FrameLayout.LayoutParams shreyaActorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        shreyaActorLp.bottomMargin=dp(205);
        stage.addView(shreyaActor,shreyaActorLp);
"""
method=method.replace(anchor,anchor+"\n"+actor,1)
method=method.replace("// Shreya is composited into the scene artwork at the room's floor plane.",
                      "// Shreya is a separate transparent PNG actor layer above the environment.")
s=s[:start]+method+s[end:]

if "shreyaAvatarFrame(moods[step],260,300)" not in method:
    raise SystemExit("Separate Shreya PNG actor layer was not inserted")
if "ImageView.ScaleType.FIT_CENTER" not in method:
    raise SystemExit("Full-scene background fit was not applied")
if "SHREYA_ONBOARDING_FOREGROUND_LAYER" in s:
    raise SystemExit("Obsolete foreground sprite layer remains")
java.write_text(s)
print("PASS: environment-only background plus separate approved Shreya PNG actor layer.")
