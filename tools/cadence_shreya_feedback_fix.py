from pathlib import Path
import re

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# Remove the explicit 01 / 17 question counter; retain the subtle progress rail.
counter='        progressHead.addView(txt(String.format(java.util.Locale.ROOT,"%02d  /  17",step+1),10,0xffe0c8ff,true));\n'
if counter not in s: raise SystemExit("Question counter anchor missing; refusing to guess")
s=s.replace(counter,'',1)
n=1
if n!=1:
    raise SystemExit("Question counter anchor missing; refusing to guess")

def replace_method(src, signature, replacement):
    start=src.find(signature)
    if start<0: raise SystemExit("Missing method: "+signature)
    brace=src.find("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise SystemExit("Unclosed method: "+signature)

choice_methods=r"""
    private void shreyaChoiceCard(LinearLayout box,String label,int index,boolean active,boolean multi,Runnable action){
        LinearLayout row=new LinearLayout(this);row.setOrientation(LinearLayout.HORIZONTAL);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(13),dp(8),dp(13),dp(8));
        row.setTag(label);
        android.graphics.drawable.GradientDrawable shape=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
            new int[]{active?0xff382746:0xff1c1923,active?0xff282034:0xff191720});
        shape.setCornerRadius(dp(16));shape.setStroke(dp(active?2:1),active?0xffbd96ed:0xff393341);row.setBackground(shape);row.setElevation(dp(active?4:1));
        TextView indexView=txt(active?"✓":String.format(java.util.Locale.ROOT,"%02d",index+1),10,active?0xfff5eaff:0xffa99ab9,true);
        indexView.setGravity(Gravity.CENTER);indexView.setBackground(bg(active?0xff76539a:0xff302a38,10));
        row.addView(indexView,m(dp(34),dp(34),0,0,dp(12),0));
        TextView textView=txt(label,13,active?0xfffaf6ff:0xffe0d9e8,true);textView.setGravity(Gravity.CENTER_VERTICAL);textView.setLineSpacing(dp(1),1.0f);
        row.addView(textView,new LinearLayout.LayoutParams(0,-2,1f));
        TextView marker=txt(active?"●":(multi?"＋":"○"),16,active?0xffd9b7ff:0xff81768d,true);marker.setGravity(Gravity.CENTER);
        row.addView(marker,m(dp(28),dp(34),dp(8),0,0,0));
        row.setFocusable(true);row.setClickable(true);row.setContentDescription(label+(active?", selected":", not selected"));
        row.setOnClickListener(v->{CadenceUiSounds.play(this,"select");row.animate().scaleX(.985f).scaleY(.985f).setDuration(65).withEndAction(()->{row.animate().scaleX(1f).scaleY(1f).setDuration(75).start();action.run();}).start();});
        box.addView(row,m(-1,-2,0,0,0,9));
    }
    private void shreyaRefreshChoiceCards(LinearLayout box,android.content.SharedPreferences p,String key,boolean multi){
        org.json.JSONArray selected=null;
        if(multi){try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception ignored){selected=new org.json.JSONArray();}}
        String single=multi?"":p.getString(key,"");
        for(int i=0;i<box.getChildCount();i++){
            View child=box.getChildAt(i);Object tag=child.getTag();
            if(!(child instanceof LinearLayout)||!(tag instanceof String))continue;
            String label=(String)tag;boolean active=multi?false:label.equals(single);
            if(multi)for(int j=0;j<selected.length();j++)if(label.equals(selected.optString(j)))active=true;
            LinearLayout row=(LinearLayout)child;
            android.graphics.drawable.GradientDrawable shape=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                new int[]{active?0xff382746:0xff1c1923,active?0xff282034:0xff191720});
            shape.setCornerRadius(dp(16));shape.setStroke(dp(active?2:1),active?0xffbd96ed:0xff393341);row.setBackground(shape);row.setElevation(dp(active?4:1));
            TextView number=(TextView)row.getChildAt(0),title=(TextView)row.getChildAt(1),marker=(TextView)row.getChildAt(2);
            number.setText(active?"✓":String.format(java.util.Locale.ROOT,"%02d",i));number.setTextColor(active?0xfff5eaff:0xffa99ab9);number.setBackground(bg(active?0xff76539a:0xff302a38,10));
            title.setTextColor(active?0xfffaf6ff:0xffe0d9e8);marker.setText(active?"●":(multi?"＋":"○"));marker.setTextColor(active?0xffd9b7ff:0xff81768d);
            row.setContentDescription(label+(active?", selected":", not selected"));
        }
    }

"""
s=replace_method(s,"    private void shreyaChoiceCard(",choice_methods)
replace_method(s,"    private void shreyaSingleChoices(",r"""
    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        String selected=p.getString(key,"");
        for(int i=0;i<choices.length;i++){final String choice=choices[i];shreyaChoiceCard(box,choice,i,choice.equals(selected),false,()->{p.edit().putString(key,choice).apply();shreyaRefreshChoiceCards(box,p,key,false);});}
    }
""")
replace_method(s,"    private void shreyaMultiChoices(",r"""
    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        org.json.JSONArray selected;try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception e){selected=new org.json.JSONArray();}
        for(int i=0;i<choices.length;i++){final String choice=choices[i];boolean active=false;for(int j=0;j<selected.length();j++)if(choice.equals(selected.optString(j)))active=true;
            shreyaChoiceCard(box,choice,i,active,true,()->{try{org.json.JSONArray old=new org.json.JSONArray(p.getString(key,"[]")),next=new org.json.JSONArray();boolean removed=false;for(int j=0;j<old.length();j++){String value=old.optString(j);if(value.equals(choice)){removed=true;continue;}next.put(value);}if(!removed)next.put(choice);p.edit().putString(key,next.toString()).apply();shreyaRefreshChoiceCards(box,p,key,true);}catch(Exception ignored){}});
        }
    }
""")

# Keep the startup reveal geometric: remove the companion view and its entrance animation,
# without touching Shreya's onboarding/story appearances.
start=s.find("    private void showCadenceSplash()")
if start<0: raise SystemExit("Cadence splash method missing")
brace=s.find("{",start);depth=0;end=None
for i in range(brace,len(s)):
    if s[i]=="{":depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0:end=i+1;break
if end is None: raise SystemExit("Cadence splash method is unclosed")
method=s[start:end]
if "PenroseProgressView" not in method: raise SystemExit("Penrose logo missing from splash")
method=re.sub(r'(?m)^.*splashCompanion.*(?:\\n|$)','',method)
if "splashCompanion" in method: raise SystemExit("Could not fully remove splash companion")
s=s[:start]+method+s[end:]

# Version this repair independently from the first Phase 1 APK.
g=Path("app/build.gradle");v=g.read_text()
v,n1=re.subn(r"versionCode\s+\d+","versionCode 44",v,count=1)
v,n2=re.subn(r"versionName\s+(['\"])[^'\"]+\1","versionName '1.44'",v,count=1)
if n1!=1 or n2!=1: raise SystemExit("Version bump failed")
g.write_text(v)
p.write_text(s)
print("Shreya feedback repair applied: no numeric question counter, in-place answer selection, preserved scroll, Penrose-only launch.")
