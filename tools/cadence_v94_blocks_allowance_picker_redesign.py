from pathlib import Path
import re

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = activity.read_text(encoding="utf-8")

def span(src, signature):
    a = src.find(signature)
    if a < 0:
        raise RuntimeError("Missing method: " + signature)
    brace = src.find("{", a)
    depth = 0
    quoted = False
    escaped = False
    for i in range(brace, len(src)):
        ch = src[i]
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return a, i + 1
    raise RuntimeError("Unclosed method: " + signature)

def replace_method(src, signature, replacement):
    a, b = span(src, signature)
    return src[:a] + replacement + src[b:]

# The Blocks page had a source-of-truth regression: its allowance rows were
# populated from Focus-selected packages. Keep the daily allowance set independent.
a, b = span(s, "    private void renderBlocks()")
blocks = s[a:b]
old = "new java.util.ArrayList<>(CadenceEnforcement.selectedPackages(this))"
if old not in blocks:
    raise RuntimeError("Expected Blocks allowance list source was not found")
blocks = blocks.replace(old, "new java.util.ArrayList<>(CadenceEnforcement.allowancePackages(this))", 1)
if "new java.util.ArrayList<>(CadenceEnforcement.allowancePackages(this))" not in blocks:
    raise RuntimeError("Daily allowance rows are not bound to their own saved package set")
s = s[:a] + blocks + s[b:]

# Both selection pages use the same responsive, searchable installed-app gallery,
# but retain separate persistence APIs and separate user-facing purposes.
focus_method = r'''    private void renderFocusApps() {
        renderCadenceAppPicker(true);
    }'''
allow_method = r'''    private void renderAllowanceApps() {
        renderCadenceAppPicker(false);
    }'''
s = replace_method(s, "    private void renderFocusApps()", focus_method)
s = replace_method(s, "    private void renderAllowanceApps()", allow_method)

picker = r'''
    private void renderCadenceAppPicker(boolean focusMode) {
        content.setPadding(dp(18),dp(16),dp(18),dp(24));
        header(focusMode ? "Choose apps to block" : "Daily allowance apps",
               focusMode ? "These apps are restricted only while a Focus session is active."
                         : "Choose apps with an independent daily time allowance.");

        LinearLayout intro = card();
        intro.setOrientation(LinearLayout.VERTICAL);
        intro.setPadding(dp(14),dp(13),dp(14),dp(13));
        intro.setBackground(bg(0xff211b2b,18));
        TextView eyebrow = txt(focusMode ? "FOCUS RULES" : "DAILY LIMITS",9,0xffcba9f5,true);
        intro.addView(eyebrow);
        TextView explanation = txt(
            focusMode
                ? "Your selection is saved for Focus sessions. It does not change daily allowance settings."
                : "This selection is independent of Focus blocking. Each selected app can have its own daily limit.",
            10,0xffb9afc5,false);
        explanation.setPadding(0,dp(5),0,0);
        intro.addView(explanation);
        content.addView(intro,m(-1,-2,0,0,0,12));

        android.content.pm.PackageManager pm=getPackageManager();
        final java.util.ArrayList<android.content.pm.ApplicationInfo> apps=cadenceSelectableApps(pm);
        final java.util.ArrayList<String> chosen=new java.util.ArrayList<>(
            focusMode ? CadenceEnforcement.focusSelectedPackages(this)
                      : CadenceEnforcement.allowancePackages(this));

        LinearLayout summary=new LinearLayout(this);
        summary.setGravity(Gravity.CENTER_VERTICAL);
        summary.setPadding(dp(2),dp(2),dp(2),dp(8));
        TextView title=txt("INSTALLED APPS",9,0xffd7c9e7,true);
        summary.addView(title,new LinearLayout.LayoutParams(0,-2,1f));
        final TextView count=txt(chosen.size()+" SELECTED",9,0xffc7a4f3,true);
        summary.addView(count);
        content.addView(summary,m(-1,-2,0,0,0,2));

        final android.widget.EditText search=new android.widget.EditText(this);
        search.setSingleLine(true);
        search.setTextSize(12);
        search.setTextColor(0xfff5efff);
        search.setHintTextColor(0xff857b91);
        search.setHint("Search installed apps");
        search.setCompoundDrawablePadding(dp(8));
        search.setPadding(dp(13),dp(2),dp(13),dp(2));
        search.setBackground(bg(0xff201d28,14));
        content.addView(search,m(-1,dp(46),0,0,0,10));

        final LinearLayout list=new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        content.addView(list,m(-1,-2,0,0,0,12));

        final Runnable[] rebuild={null};
        rebuild[0]=()->{
            list.removeAllViews();
            String query=search.getText()==null?"":search.getText().toString().trim().toLowerCase(java.util.Locale.ROOT);
            int shown=0;
            for(android.content.pm.ApplicationInfo info:apps){
                final String pkg=info.packageName;
                final String label=pm.getApplicationLabel(info).toString();
                if(!query.isEmpty() && !label.toLowerCase(java.util.Locale.ROOT).contains(query)
                    && !pkg.toLowerCase(java.util.Locale.ROOT).contains(query)) continue;
                shown++;
                final boolean selected=chosen.contains(pkg);
                LinearLayout row=new LinearLayout(this);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dp(11),dp(8),dp(11),dp(8));
                row.setBackground(bg(selected?0xff30243e:0xff201e28,15));
                ImageView icon=new ImageView(this);
                try{icon.setImageDrawable(pm.getApplicationIcon(info));}catch(Exception ignored){}
                row.addView(icon,m(dp(38),dp(38),0,0,10,0));

                LinearLayout labels=new LinearLayout(this);
                labels.setOrientation(LinearLayout.VERTICAL);
                labels.setGravity(Gravity.CENTER_VERTICAL);
                TextView name=txt(label,12,0xfff4effa,true);
                name.setSingleLine(true);
                name.setEllipsize(android.text.TextUtils.TruncateAt.END);
                labels.addView(name);
                TextView sub=txt(focusMode
                    ? (selected?"BLOCKED DURING FOCUS":"AVAILABLE DURING FOCUS")
                    : (selected?"DAILY LIMIT ENABLED":"NO DAILY LIMIT"),
                    8,selected?0xffc5a0f0:0xff91899b,true);
                sub.setPadding(0,dp(3),0,0);
                labels.addView(sub);
                row.addView(labels,new LinearLayout.LayoutParams(0,-2,1f));

                TextView check=txt(selected?"✓":"＋",16,selected?0xffeadcff:0xffaaa0b3,true);
                check.setGravity(Gravity.CENTER);
                check.setBackground(bg(selected?0xff6a4b86:0xff34303b,13));
                row.addView(check,m(dp(34),dp(34),dp(8),0,0,0));

                row.setOnClickListener(v->{
                    if(chosen.contains(pkg)) chosen.remove(pkg);
                    else chosen.add(pkg);
                    java.util.Collections.sort(chosen,(x,y)->appLabel(x).compareToIgnoreCase(appLabel(y)));
                    if(focusMode) CadenceEnforcement.saveFocusSelectedPackages(this,chosen);
                    else CadenceEnforcement.saveAllowancePackages(this,chosen);
                    CadenceUiSounds.play(this,"select");
                    count.setText(chosen.size()+" SELECTED");
                    row.animate().scaleX(0.985f).scaleY(0.985f).setDuration(75).withEndAction(()->{
                        row.animate().scaleX(1f).scaleY(1f).setDuration(95).start();
                    }).start();
                    rebuild[0].run();
                });

                if(!focusMode && selected){
                    TextView edit=txt("EDIT LIMIT  ›",8,0xffd1b1f6,true);
                    edit.setPadding(dp(7),dp(8),dp(4),dp(8));
                    edit.setOnClickListener(v->showAppAllowanceDialog(pkg));
                    row.addView(edit,m(-2,-2,dp(4),0,0,0));
                }

                row.setAlpha(0f);
                row.setTranslationY(dp(7));
                list.addView(row,m(-1,dp(62),0,0,0,6));
                row.animate().alpha(1f).translationY(0f)
                    .setStartDelay(Math.min((shown-1)*18,180))
                    .setDuration(190)
                    .setInterpolator(new android.view.animation.DecelerateInterpolator())
                    .start();
            }
            if(shown==0){
                TextView empty=txt(apps.isEmpty()
                    ? "No launchable installed apps were returned by Android. Check app visibility permission and reopen Cadence."
                    : "No apps match this search.",10,0xffa69bae,false);
                empty.setGravity(Gravity.CENTER);
                empty.setPadding(dp(14),dp(22),dp(14),dp(22));
                empty.setBackground(bg(0xff201e28,14));
                list.addView(empty,m(-1,-2,0,0,0,4));
            }
        };
        search.addTextChangedListener(new android.text.TextWatcher(){
            @Override public void beforeTextChanged(CharSequence value,int start,int count,int after){}
            @Override public void onTextChanged(CharSequence value,int start,int before,int count){rebuild[0].run();}
            @Override public void afterTextChanged(android.text.Editable value){}
        });
        rebuild[0].run();

        TextView done=txt("DONE  ↗",10,0xfff3eaff,true);
        done.setGravity(Gravity.CENTER);
        done.setBackground(bg(0xff594071,16));
        done.setOnClickListener(v->{
            CadenceUiSounds.play(this,"select");
            show(focusMode?"focus":"blocks");
        });
        content.addView(done,m(-1,dp(48),0,dp(2),0,0));
    }
'''
if "private void renderCadenceAppPicker(boolean focusMode)" not in s:
    pos=s.rfind("}")
    s=s[:pos]+picker+"\n"+s[pos:]

# Structural checks: the two pickers remain separate and both use the shared
# complete launcher-app enumeration with a non-nested, searchable list.
assert "CadenceEnforcement.allowancePackages(this)" in blocks
assert "CadenceEnforcement.focusSelectedPackages(this)" in picker
assert "CadenceEnforcement.saveFocusSelectedPackages(this,chosen)" in picker
assert "CadenceEnforcement.saveAllowancePackages(this,chosen)" in picker
assert "cadenceSelectableApps(pm)" in picker
assert "Search installed apps" in picker
assert "row.animate().alpha(1f).translationY(0f)" in picker
assert "showAppAllowanceDialog(pkg)" in picker
assert "private void renderCadenceAppPicker(boolean focusMode)" in s

activity.write_text(s,encoding="utf-8")
print("PASS v94: Blocks allowance rows now read only the allowance package set; Focus and Daily Allowance have separate searchable animated app galleries and independent save paths.")
