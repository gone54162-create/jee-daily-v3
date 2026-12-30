from pathlib import Path
import re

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
            elif ch=="\\": escaped=True
            elif ch=='"': quoted=False
        elif ch=='"': quoted=True
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return a,i+1
    raise RuntimeError("Unclosed method: "+signature)

def replace_method(src, signature, replacement):
    a,b=span(src,signature)
    return src[:a]+replacement+src[b:]

# Remove any legacy Focus app-picker entry from Blocks, regardless of its
# previous card wording. Keep the independent daily-allowance entry.
a,b=span(s,"    private void renderBlocks()")
blocks=s[a:b]
blocks=re.sub(
    r'(?m)^[ \t]*content\.addView\((?:animateBlockCard\()?navCard\(\s*"[^"]*(?:block|focus)[^"]*"[^;]*?show\("focus_apps"\)[^;]*?;\s*\n',
    '',
    blocks,
    flags=re.I
)
blocks=re.sub(
    r'(?m)^[ \t]*content\.addView\(section\("CHOOSE APPS TO BLOCK[^;]*;\s*\n',
    '',
    blocks,
    flags=re.I
)
s=s[:a]+blocks+s[b:]

picker=r'''
    private void renderCadenceAppPicker(boolean focusMode) {
        content.setPadding(dp(18),dp(16),dp(18),dp(24));
        header(focusMode ? "Choose apps to block" : "Daily allowance apps",
            focusMode ? "Restricted only while a Focus session is active."
                      : "Set a separate daily time allowance for selected apps.");

        LinearLayout intro=new LinearLayout(this);
        intro.setOrientation(LinearLayout.VERTICAL);
        intro.setPadding(dp(15),dp(13),dp(15),dp(13));
        android.graphics.drawable.GradientDrawable introBg=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            new int[]{0xff352443,0xff211b2b,0xff1d1a25});
        introBg.setCornerRadius(dp(18));
        introBg.setStroke(dp(1),0xff6b4b83);
        intro.setBackground(introBg);
        intro.setElevation(dp(2));
        TextView eyebrow=txt(focusMode?"FOCUS APP RULES":"DAILY TIME RULES",9,0xffd8b9ff,true);
        intro.addView(eyebrow);
        TextView explanation=txt(focusMode
            ?"Only affects active Focus sessions. Daily allowances remain unchanged."
            :"Independent from Focus blocking. Every selected app keeps its own limit.",
            10,0xffc5b9d2,false);
        explanation.setPadding(0,dp(5),0,0);
        intro.addView(explanation);
        content.addView(intro,m(-1,-2,0,0,0,13));

        final android.content.pm.PackageManager pm=getPackageManager();
        final java.util.ArrayList<android.content.pm.ApplicationInfo> apps=cadenceSelectableApps(pm);
        final java.util.Set<String> chosen=new java.util.LinkedHashSet<>(
            focusMode?CadenceEnforcement.focusSelectedPackages(this):CadenceEnforcement.allowancePackages(this));

        LinearLayout summary=new LinearLayout(this);
        summary.setGravity(Gravity.CENTER_VERTICAL);
        summary.setPadding(dp(2),dp(2),dp(2),dp(8));
        TextView heading=txt("YOUR INSTALLED APPS",9,0xffded1ee,true);
        summary.addView(heading,new LinearLayout.LayoutParams(0,-2,1f));
        final TextView count=txt(chosen.size()+" SELECTED",9,0xffd0adff,true);
        summary.addView(count);
        content.addView(summary,m(-1,-2,0,0,0,3));

        final android.widget.EditText search=new android.widget.EditText(this);
        search.setSingleLine(true);
        search.setTextSize(12);
        search.setTextColor(0xfff7f1ff);
        search.setHintTextColor(0xff93869f);
        search.setHint("Search installed apps");
        search.setPadding(dp(14),0,dp(14),0);
        android.graphics.drawable.GradientDrawable searchBg=new android.graphics.drawable.GradientDrawable();
        searchBg.setColor(0xff211d29);searchBg.setCornerRadius(dp(15));
        searchBg.setStroke(dp(1),0xff493653);
        search.setBackground(searchBg);
        content.addView(search,m(-1,dp(48),0,0,0,11));

        final LinearLayout list=new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        content.addView(list,m(-1,-2,0,0,0,12));

        final java.util.ArrayList<View> rows=new java.util.ArrayList<>();
        final java.util.ArrayList<String> packages=new java.util.ArrayList<>();
        final java.util.ArrayList<String> labels=new java.util.ArrayList<>();
        final java.util.ArrayList<TextView> statuses=new java.util.ArrayList<>();
        final java.util.ArrayList<TextView> checks=new java.util.ArrayList<>();
        final java.util.ArrayList<ImageView> icons=new java.util.ArrayList<>();

        for(android.content.pm.ApplicationInfo info:apps){
            final String pkg=info.packageName;
            final String label=pm.getApplicationLabel(info).toString();
            final boolean selected=chosen.contains(pkg);

            LinearLayout row=new LinearLayout(this);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(12),dp(8),dp(12),dp(8));
            android.graphics.drawable.GradientDrawable rowBg=new android.graphics.drawable.GradientDrawable();
            rowBg.setColor(selected?0xff332641:0xff211e29);
            rowBg.setCornerRadius(dp(16));
            rowBg.setStroke(dp(1),selected?0xff8660a7:0xff38313f);
            row.setBackground(rowBg);
            row.setElevation(dp(selected?3:1));

            ImageView icon=new ImageView(this);
            android.graphics.drawable.GradientDrawable iconBg=new android.graphics.drawable.GradientDrawable();
            iconBg.setColor(0xff302a38);iconBg.setCornerRadius(dp(11));
            icon.setBackground(iconBg);
            icon.setPadding(dp(5),dp(5),dp(5),dp(5));
            row.addView(icon,m(dp(40),dp(40),0,0,11,0));

            LinearLayout textCol=new LinearLayout(this);
            textCol.setOrientation(LinearLayout.VERTICAL);
            textCol.setGravity(Gravity.CENTER_VERTICAL);
            TextView name=txt(label,12,0xfff4effa,true);
            name.setSingleLine(true);
            name.setEllipsize(android.text.TextUtils.TruncateAt.END);
            textCol.addView(name);
            TextView status=txt(focusMode
                ?(selected?"BLOCKED DURING FOCUS":"AVAILABLE DURING FOCUS")
                :(selected?"DAILY LIMIT ENABLED":"NO DAILY LIMIT"),
                8,selected?0xffd4b4ff:0xff938a9d,true);
            status.setPadding(0,dp(4),0,0);
            textCol.addView(status);
            row.addView(textCol,new LinearLayout.LayoutParams(0,-2,1f));

            TextView check=txt(selected?"✓":"＋",17,selected?0xfff2e6ff:0xffb1a6bb,true);
            check.setGravity(Gravity.CENTER);
            android.graphics.drawable.GradientDrawable checkBg=new android.graphics.drawable.GradientDrawable();
            checkBg.setColor(selected?0xff765394:0xff393440);
            checkBg.setCornerRadius(dp(12));
            check.setBackground(checkBg);
            row.addView(check,m(dp(35),dp(35),dp(8),0,0,0));

            if(!focusMode&&selected){
                TextView edit=txt("EDIT",8,0xffdfc5ff,true);
                edit.setPadding(dp(8),dp(10),dp(2),dp(10));
                edit.setOnClickListener(v->showAppAllowanceDialog(pkg));
                row.addView(edit,m(-2,-2,dp(4),0,0,0));
            }

            final int index=rows.size();
            row.setOnClickListener(v->{
                boolean nowSelected;
                if(chosen.contains(pkg)){chosen.remove(pkg);nowSelected=false;}
                else{chosen.add(pkg);nowSelected=true;}
                if(focusMode)CadenceEnforcement.saveFocusSelectedPackages(this,chosen);
                else CadenceEnforcement.saveAllowancePackages(this,chosen);
                count.setText(chosen.size()+" SELECTED");
                status.setText(focusMode
                    ?(nowSelected?"BLOCKED DURING FOCUS":"AVAILABLE DURING FOCUS")
                    :(nowSelected?"DAILY LIMIT ENABLED":"NO DAILY LIMIT"));
                status.setTextColor(nowSelected?0xffd4b4ff:0xff938a9d);
                check.setText(nowSelected?"✓":"＋");
                check.setTextColor(nowSelected?0xfff2e6ff:0xffb1a6bb);
                android.graphics.drawable.GradientDrawable nextBg=new android.graphics.drawable.GradientDrawable();
                nextBg.setColor(nowSelected?0xff332641:0xff211e29);
                nextBg.setCornerRadius(dp(16));
                nextBg.setStroke(dp(1),nowSelected?0xff8660a7:0xff38313f);
                row.setBackground(nextBg);
                android.graphics.drawable.GradientDrawable nextCheck=new android.graphics.drawable.GradientDrawable();
                nextCheck.setColor(nowSelected?0xff765394:0xff393440);
                nextCheck.setCornerRadius(dp(12));
                check.setBackground(nextCheck);
                row.animate().cancel();
                row.setScaleX(0.985f);row.setScaleY(0.985f);
                row.animate().scaleX(1f).scaleY(1f).setDuration(125)
                    .setInterpolator(new android.view.animation.OvershootInterpolator(1.15f)).start();
                CadenceUiSounds.play(this,"select");
            });

            rows.add(row);packages.add(pkg);labels.add(label);
            statuses.add(status);checks.add(check);icons.add(icon);
            list.addView(row,m(-1,dp(64),0,0,0,6));
            if(index<7){
                row.setAlpha(0f);row.setTranslationY(dp(5));
                row.animate().alpha(1f).translationY(0f).setStartDelay(index*16)
                    .setDuration(170).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
            }
        }

        // Load package icons away from the UI thread. Searching and selection only
        // update existing rows; no app labels, icons, or layouts are rebuilt.
        final android.os.Handler main=new android.os.Handler(android.os.Looper.getMainLooper());
        final java.util.concurrent.ExecutorService iconLoader=java.util.concurrent.Executors.newSingleThreadExecutor();
        iconLoader.execute(()->{
            for(int i=0;i<apps.size();i++){
                final int index=i;
                android.graphics.drawable.Drawable drawable=null;
                try{drawable=pm.getApplicationIcon(apps.get(i));}catch(Exception ignored){}
                final android.graphics.drawable.Drawable result=drawable;
                if(result!=null)main.post(()->{if(index<icons.size())icons.get(index).setImageDrawable(result);});
            }
            iconLoader.shutdown();
        });

        search.addTextChangedListener(new android.text.TextWatcher(){
            @Override public void beforeTextChanged(CharSequence value,int start,int before,int count){}
            @Override public void onTextChanged(CharSequence value,int start,int before,int count){
                String q=value.toString().trim().toLowerCase(java.util.Locale.ROOT);
                for(int i=0;i<rows.size();i++){
                    boolean visible=q.isEmpty()||labels.get(i).toLowerCase(java.util.Locale.ROOT).contains(q)
                        ||packages.get(i).toLowerCase(java.util.Locale.ROOT).contains(q);
                    rows.get(i).setVisibility(visible?View.VISIBLE:View.GONE);
                }
            }
            @Override public void afterTextChanged(android.text.Editable value){}
        });

        if(apps.isEmpty()){
            TextView empty=txt("No launchable installed apps were returned by Android.",10,0xffa69bae,false);
            empty.setGravity(Gravity.CENTER);empty.setPadding(dp(14),dp(22),dp(14),dp(22));
            empty.setBackground(bg(0xff211e29,15));list.addView(empty,m(-1,-2,0,0,0,4));
        }

        TextView done=txt("DONE  ↗",10,0xfff4eaff,true);
        done.setGravity(Gravity.CENTER);
        android.graphics.drawable.GradientDrawable doneBg=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
            new int[]{0xff614477,0xff805ca0});
        doneBg.setCornerRadius(dp(16));doneBg.setStroke(dp(1),0xffa47ac8);
        done.setBackground(doneBg);
        done.setOnClickListener(v->{CadenceUiSounds.play(this,"select");show(focusMode?"focus":"blocks");});
        content.addView(done,m(-1,dp(49),0,dp(2),0,0));
    }
'''
s=replace_method(s,"    private void renderCadenceAppPicker(boolean focusMode)",picker)

# Replace both entry cards with one custom glass-purple component.
helper=r'''
    private View cadenceAppEntryCard(String title,String detail,String chip,boolean focusMode,Runnable action){
        LinearLayout card=new LinearLayout(this);
        card.setGravity(Gravity.CENTER_VERTICAL);
        card.setPadding(dp(14),dp(13),dp(13),dp(13));
        android.graphics.drawable.GradientDrawable bgCard=new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
            focusMode?new int[]{0xff392748,0xff27202f,0xff201d28}
                     :new int[]{0xff302641,0xff27202f,0xff201d28});
        bgCard.setCornerRadius(dp(19));
        bgCard.setStroke(dp(1),focusMode?0xff8863a7:0xff755a8c);
        card.setBackground(bgCard);
        card.setElevation(dp(3));

        LinearLayout glyph=new LinearLayout(this);
        glyph.setGravity(Gravity.CENTER);
        TextView symbol=txt(focusMode?"◈":"◷",20,0xffe6cfff,true);
        symbol.setGravity(Gravity.CENTER);
        glyph.addView(symbol);
        glyph.setBackground(bg(0xff4a365c,15));
        card.addView(glyph,m(dp(43),dp(43),0,0,12,0));

        LinearLayout labels=new LinearLayout(this);
        labels.setOrientation(LinearLayout.VERTICAL);
        labels.setGravity(Gravity.CENTER_VERTICAL);
        TextView heading=txt(title,12,0xfff6efff,true);
        labels.addView(heading);
        TextView sub=txt(detail,9,0xffc4b8d0,false);
        sub.setPadding(0,dp(4),0,dp(5));
        labels.addView(sub);
        TextView tag=txt(chip,8,0xffd5b5fa,true);
        labels.addView(tag);
        card.addView(labels,new LinearLayout.LayoutParams(0,-2,1f));
        TextView arrow=txt("›",24,0xffd7b9f5,true);
        arrow.setGravity(Gravity.CENTER);
        card.addView(arrow,m(dp(25),dp(42),dp(5),0,0,0));
        card.setOnClickListener(v->{
            card.animate().cancel();card.setScaleX(0.985f);card.setScaleY(0.985f);
            card.animate().scaleX(1f).scaleY(1f).setDuration(140)
                .setInterpolator(new android.view.animation.OvershootInterpolator(1.1f)).start();
            action.run();
        });
        return card;
    }
'''
if "private View cadenceAppEntryCard(" not in s:
    pos=s.rfind("}")
    s=s[:pos]+helper+"\n"+s[pos:]

# Focus card in the session setup, allowance card on Blocks.
s=re.sub(
    r'animateBlockCard\(navCard\(\s*"Choose apps to block"\s*,\s*"[^"]*"\s*,\s*\(\)->\{dialog\.dismiss\(\);CadenceUiSounds\.play\(this,"select"\);show\("focus_apps"\);\}\s*\),80\)',
    'cadenceAppEntryCard("Choose apps to block","Apps restricted only while Focus is running.","FOCUS ONLY",true,()->{dialog.dismiss();CadenceUiSounds.play(this,"select");show("focus_apps");})',
    s, count=1, flags=re.S
)
s=re.sub(
    r'animateBlockCard\(navCard\(\s*"Choose apps for daily allowances"\s*,\s*"[^"]*"\s*,\s*\(\)->show\("allowance_apps"\)\s*\),80\)',
    'cadenceAppEntryCard("Daily app allowance","Choose apps and set their own daily limits.","DAILY LIMITS",false,()->{CadenceUiSounds.play(this,"select");show("allowance_apps");})',
    s, count=1, flags=re.S
)

# Ensure Focus chooser is not rendered anywhere in Blocks.
_,_,blocks=span(s,"    private void renderBlocks()")
blocks=s[span(s,"    private void renderBlocks()")[0]:span(s,"    private void renderBlocks()")[1]]
assert 'show("focus_apps")' not in blocks, "Focus app picker entry still exists in Blocks"
assert 'cadenceAppEntryCard("Daily app allowance"' in blocks, "Allowance entry card missing from Blocks"
assert 'cadenceAppEntryCard("Choose apps to block"' in s, "Focus entry card not upgraded"
assert 'setVisibility(visible?View.VISIBLE:View.GONE)' in picker
assert 'iconLoader.execute' in picker
assert 'list.removeAllViews()' not in picker
activity.write_text(s,encoding="utf-8")
print("PASS v95: premium purple entry cards; Focus chooser removed from Blocks; app rows are built once, filtered in place and icons load off the UI thread.")
