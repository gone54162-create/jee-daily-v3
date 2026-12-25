from pathlib import Path

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# Add a compact, persistent journey progress rail to every onboarding question.
anchor='''        LinearLayout lower=new LinearLayout(this);lower.setOrientation(LinearLayout.VERTICAL);lower.setPadding(dp(22),dp(18),dp(22),dp(8));lower.setBackgroundColor(0xff09080e);'''
insert='''        LinearLayout lower=new LinearLayout(this);lower.setOrientation(LinearLayout.VERTICAL);lower.setPadding(dp(22),dp(18),dp(22),dp(8));lower.setBackgroundColor(0xff09080e);
        LinearLayout progressHead=new LinearLayout(this);progressHead.setGravity(Gravity.CENTER_VERTICAL);progressHead.setOrientation(LinearLayout.HORIZONTAL);
        TextView progressName=txt("YOUR JOURNEY",9,0xffbca9d1,true);progressHead.addView(progressName,new LinearLayout.LayoutParams(0,-2,1f));
        progressHead.addView(txt(String.format(java.util.Locale.ROOT,"%02d  /  17",step+1),10,0xffe0c8ff,true));
        lower.addView(progressHead,m(-1,-2,0,0,0,8));
        FrameLayout progressTrack=new FrameLayout(this);progressTrack.setBackground(bg(0xff292331,8));
        View progressFill=new View(this);progressFill.setBackground(bg(0xffb58ae8,8));
        int progressWidth=Math.max(dp(2),(int)((getResources().getDisplayMetrics().widthPixels-dp(44))*((step+1)/17f)));
        progressTrack.addView(progressFill,new FrameLayout.LayoutParams(progressWidth,dp(4),Gravity.LEFT|Gravity.CENTER_VERTICAL));
        lower.addView(progressTrack,m(-1,dp(4),0,0,0,13));'''
if anchor not in s: raise SystemExit("Onboarding progress insertion anchor missing")
s=s.replace(anchor,insert,1)

start=s.index('    private void shreyaSingleChoices(')
end=s.index('    private void shreyaOptions(',start)
methods=r'''    private void shreyaChoiceCard(LinearLayout box,String label,int index,boolean active,boolean multi,Runnable action){
        LinearLayout row=new LinearLayout(this);row.setOrientation(LinearLayout.HORIZONTAL);row.setGravity(Gravity.CENTER_VERTICAL);row.setPadding(dp(13),dp(8),dp(13),dp(8));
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
    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("CHOOSE ONE",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        String selected=p.getString(key,"");int index=0;
        for(String value:choices){final String choice=value;final int item=index++;boolean active=value.equals(selected);
            shreyaChoiceCard(box,value,item,active,false,()->{p.edit().putString(key,choice).apply();show("shreya_onboarding");shreyaScrollToQuestion();});
        }
    }
    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        box.addView(txt("SELECT ALL THAT APPLY",9,0xffa99ab8,true),m(-1,-2,0,0,0,8));
        org.json.JSONArray selected;try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception e){selected=new org.json.JSONArray();}
        for(int index=0;index<choices.length;index++){final String choice=choices[index];final int item=index;boolean active=false;for(int i=0;i<selected.length();i++)if(choice.equals(selected.optString(i)))active=true;final boolean wasActive=active;
            shreyaChoiceCard(box,choice,item,active,true,()->{try{org.json.JSONArray old=new org.json.JSONArray(p.getString(key,"[]")),next=new org.json.JSONArray();boolean removed=false;for(int i=0;i<old.length();i++){String value=old.optString(i);if(value.equals(choice)){removed=true;continue;}next.put(value);}if(!removed)next.put(choice);p.edit().putString(key,next.toString()).apply();show("shreya_onboarding");shreyaScrollToQuestion();}catch(Exception ignored){}});
        }
    }

'''
s=s[:start]+methods+s[end:]
p.write_text(s)
print("Shreya onboarding: journey progress rail and redesigned animated answer cards applied.")

# Keep this implementation distinguishable from previous installed test builds.
import re
g=Path("app/build.gradle");v=g.read_text()
v,n1=re.subn(r"versionCode\\s+\\d+","versionCode 43",v,count=1)
v,n2=re.subn(r"versionName\\s+['\\"][^'\\"]+['\\"]","versionName '1.43'",v,count=1)
if n1!=1 or n2!=1: raise SystemExit("Shreya UI version bump failed")
g.write_text(v)
