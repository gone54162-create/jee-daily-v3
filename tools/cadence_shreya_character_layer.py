from pathlib import Path
import re
p=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
m=re.search(r"private\s+void\s+render(?:Cadenza|Shreya)Onboarding\s*\([^)]*\)\s*\{",s)
if not m: raise SystemExit("Shreya/Cadenza onboarding method declaration missing")
start=m.start(); brace=s.find("{",m.start())
depth=0; state="code"; esc=False; i=brace; end=-1
while i<len(s):
    ch=s[i]; nx=s[i+1] if i+1<len(s) else ""
    if state=="str":
        if esc: esc=False
        elif ch=="\\": esc=True
        elif ch=='"': state="code"
    elif state=="char":
        if esc: esc=False
        elif ch=="\\": esc=True
        elif ch=="'": state="code"
    elif state=="line":
        if ch=="\n": state="code"
    elif state=="block":
        if ch=="*" and nx=="/": state="code"; i+=1
    else:
        if ch=='"': state="str"
        elif ch=="'": state="char"
        elif ch=="/" and nx=="/": state="line"; i+=1
        elif ch=="/" and nx=="*": state="block"; i+=1
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0: end=i+1; break
    i+=1
if end<0: raise SystemExit("Could not parse onboarding method")
method=s[start:end]
attach=re.search(r"content\\.addView\\(stage\\s*,\\s*(?:new\\s+)?(?:FrameLayout|LinearLayout)\\.LayoutParams\\([^;]*\\)\\s*\\);|content\\.addView\\(stage\\s*,\\s*stageLp\\s*\\);",method)
if not attach: raise SystemExit("Could not find actual full-screen onboarding stage attachment")
actor=r"""
        String shreyaMood=step==0?"welcome":(step%3==0?"wave":step%3==1?"curious":"thinking");
        FrameLayout shreyaActor=shreyaAvatarFrame(shreyaMood,260,300);
        shreyaActor.setVisibility(View.VISIBLE);
        shreyaActor.setAlpha(1f);
        FrameLayout.LayoutParams shreyaActorLp=new FrameLayout.LayoutParams(dp(260),dp(300),Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        shreyaActorLp.bottomMargin=dp(8);
        stage.addView(shreyaActor,Math.min(1,stage.getChildCount()),shreyaActorLp);
"""
if "shreyaAvatarFrame(shreyaMood,260,300)" not in method:
    method=method[:attach.start()]+actor+"\n        "+method[attach.start():]
im=re.search(r"ImageView\s+(\w+)\s*=\s*new ImageView\(this\);",method)
if im:
    name=im.group(1)
    sc=re.search(rf"{re.escape(name)}\.setScaleType\(ImageView\.ScaleType\.CENTER_CROP\);",method)
    if sc: method=method[:sc.start()]+f"{name}.setScaleType(ImageView.ScaleType.FIT_CENTER);"+method[sc.end():]
s=s[:start]+method+s[end:]
if "shreyaAvatarFrame(shreyaMood,260,300)" not in method: raise SystemExit("Shreya PNG actor layer missing")
p.write_text(s)
print("PASS: separate Shreya PNG actor inserted into actual onboarding renderer.")
