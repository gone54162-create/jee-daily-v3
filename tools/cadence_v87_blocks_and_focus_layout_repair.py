from pathlib import Path

ROOT=Path("app/src/main/java/com/jeedaily/v3")
activity=ROOT/"CadenceActivity.java"
s=activity.read_text(encoding="utf-8")

def span(src, signature):
    a=src.find(signature)
    if a<0: raise RuntimeError("Missing method: "+signature)
    brace=src.find("{",a); depth=0; quote=False; esc=False
    for i in range(brace,len(src)):
        ch=src[i]
        if quote:
            if esc: esc=False
            elif ch=="\\": esc=True
            elif ch=='"': quote=False
            continue
        if ch=='"': quote=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return a,i+1
    raise RuntimeError("Unclosed method: "+signature)

def method(src, signature):
    a,b=span(src,signature)
    return a,b,src[a:b]

# Regression repair: the v85 global first-occurrence replacement accidentally
# changed the general Blocks app-category page to read the daily-allowance set.
# Restore each page's own independent source of truth by method scope.
a,b,block=method(s,"    private void renderApps()")
block=block.replace("CadenceEnforcement.allowancePackages(this)","CadenceEnforcement.selectedPackages(this)")
if "CadenceEnforcement.selectedPackages(this)" not in block:
    raise RuntimeError("Blocks page does not read its own selected app set")
s=s[:a]+block+s[b:]

a,b,allow=method(s,"    private void renderAllowanceApps()")
allow=allow.replace("CadenceEnforcement.selectedPackages(this)","CadenceEnforcement.allowancePackages(this)")
if "CadenceEnforcement.allowancePackages(this)" not in allow:
    raise RuntimeError("Daily allowance page does not read its own app set")
if "CadenceEnforcement.saveAllowancePackages(this" not in allow:
    raise RuntimeError("Daily allowance page save path missing")
s=s[:a]+allow+s[b:]

# Replace the ineffective weighted spacer: content is hosted in a ScrollView whose
# child is measured as wrap-content, so weight=1 collapses to zero. Compute the exact
# remaining viewport height after layout and assign that height to the spacer.
a,b,focus=method(s,"    private void renderActiveFocus()")
if "focusBottomSpacer" not in focus:
    raise RuntimeError("Focus spacer missing")
focus=focus.replace(
'''content.addView(focusBottomSpacer,new LinearLayout.LayoutParams(1,0,1f));''',
'''content.addView(focusBottomSpacer,new LinearLayout.LayoutParams(1,0));''')
if "content.post(() -> {" not in focus:
    # Insert after the final active-focus control/listener setup, before method close.
    insert='''        content.post(() -> {
            int viewport=0;
            android.view.ViewParent parent=content.getParent();
            while(parent instanceof View){
                if(parent instanceof android.widget.ScrollView){viewport=((View)parent).getHeight();break;}
                parent=parent.getParent();
            }
            if(viewport<=0)viewport=getWindow().getDecorView().getHeight();
            int occupied=content.getPaddingTop()+content.getPaddingBottom();
            for(int i=0;i<content.getChildCount();i++){
                View child=content.getChildAt(i);
                if(child==focusBottomSpacer||child.getVisibility()==View.GONE)continue;
                occupied+=child.getMeasuredHeight();
                android.view.ViewGroup.LayoutParams raw=child.getLayoutParams();
                if(raw instanceof LinearLayout.LayoutParams){
                    LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)raw;
                    occupied+=lp.topMargin+lp.bottomMargin;
                }
            }
            int remaining=Math.max(0,viewport-occupied);
            focusBottomSpacer.setLayoutParams(new LinearLayout.LayoutParams(1,remaining));
            content.requestLayout();
        });
'''
    focus=focus[:focus.rfind("    }")]+insert+focus[focus.rfind("    }"):]
s=s[:a]+focus+s[b:]

# Assertions protect the exact regression and layout geometry.
a,b,block=method(s,"    private void renderApps()")
assert "CadenceEnforcement.selectedPackages(this)" in block
assert "CadenceEnforcement.allowancePackages(this)" not in block
a,b,allow=method(s,"    private void renderAllowanceApps()")
assert "CadenceEnforcement.allowancePackages(this)" in allow
a,b,focus=method(s,"    private void renderActiveFocus()")
assert "focusBottomSpacer.setLayoutParams(new LinearLayout.LayoutParams(1,remaining))" in focus
assert focus.index("focusBottomSpacer") < focus.index("LinearLayout tools=") < focus.index("LinearLayout actions=")
activity.write_text(s,encoding="utf-8")
print("PASS v87: Blocks categories restored to selectedPackages; daily allowances remain isolated; Active Focus spacer now measures actual viewport and anchors controls at bottom")
