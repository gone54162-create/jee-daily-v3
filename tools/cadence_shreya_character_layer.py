from pathlib import Path
import re

p=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# The four-chapter generator normalizes the stage attachment to this exact
# statement. Patch the complete source, not a fragile parsed-method slice.
anchor="content.addView(stage,stageLp);"
if s.count(anchor) != 1:
    candidates=[line.strip() for line in s.splitlines() if "addView(stage" in line]
    raise SystemExit("Expected exactly one generated stage attachment; found %d. Candidates: %r" % (s.count(anchor),candidates))

actor="""        android.content.SharedPreferences shreyaPrefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        int shreyaStep=Math.max(0,Math.min(16,shreyaPrefs.getInt("step",0)));
        String[] shreyaMoods={"welcome","wave","curious","thinking","explain","thinking","guide","curious","point","listen","thinking","guide","explain","celebrate","curious","explain","celebrate"};
        FrameLayout shreyaActor=shreyaAvatarFrame(shreyaMoods[shreyaStep],260,300);
        shreyaActor.setVisibility(View.VISIBLE);
        shreyaActor.setAlpha(1f);
        FrameLayout.LayoutParams shreyaActorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        shreyaActorLp.bottomMargin=dp(8);
        stage.addView(shreyaActor,shreyaActorLp);
"""
s=s.replace(anchor,actor+"\n        "+anchor,1)

# Keep the full scene artwork visible without center-cropping.
s=s.replace("ImageView.ScaleType.CENTER_CROP","ImageView.ScaleType.FIT_CENTER",1)

if "shreyaAvatarFrame(shreyaMoods[shreyaStep],260,300)" not in s:
    raise SystemExit("Separate Shreya PNG actor layer missing after patch")
if "ImageView.ScaleType.FIT_CENTER" not in s:
    raise SystemExit("FIT_CENTER scene scaling missing after patch")
p.write_text(s)
print("PASS: separate Shreya PNG actor inserted before the generated full-screen stage attachment.")
