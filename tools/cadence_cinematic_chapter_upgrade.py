from pathlib import Path
import re
p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
def replace_method(src, signature, replacement):
    start=src.index(signature); brace=src.index("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
    raise SystemExit("Method boundary missing: "+signature)
# Reuse the nine individually cropped, approved Shreya poses rather than one repeated sprite.
avatar=r'''    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);frame.setClipChildren(false);
        int pose="welcome".equals(mood)?0:"wave".equals(mood)?3:"listen".equals(mood)?2:"thinking".equals(mood)||"curious".equals(mood)?1:"explain".equals(mood)?4:"guide".equals(mood)?5:"point".equals(mood)?6:"celebrate".equals(mood)?8:7;
        int[] ids={R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};
        ImageView character=new ImageView(this);character.setScaleType(ImageView.ScaleType.FIT_CENTER);character.setAdjustViewBounds(true);character.setContentDescription("Shreya "+mood);
        int[] sequence=("welcome".equals(mood)||"wave".equals(mood))?new int[]{0,3,0}:("thinking".equals(mood)||"curious".equals(mood))?new int[]{1,2,1}:("listen".equals(mood))?new int[]{2,1,2}:("explain".equals(mood))?new int[]{4,5,4}:("guide".equals(mood))?new int[]{5,6,5}:("point".equals(mood))?new int[]{6,7,6}:("celebrate".equals(mood))?new int[]{8,3,8}:new int[]{pose,pose};
        android.graphics.drawable.AnimationDrawable expression=new android.graphics.drawable.AnimationDrawable();expression.setOneShot(false);expression.setEnterFadeDuration(220);expression.setExitFadeDuration(220);
        for(int frameIndex:sequence)expression.addFrame(getResources().getDrawable(ids[frameIndex],getTheme()),"celebrate".equals(mood)?520:1050);
        character.setImageDrawable(expression);frame.addView(character,new android.widget.FrameLayout.LayoutParams(-1,-1));character.post(expression::start);
        android.animation.ObjectAnimator bob=android.animation.ObjectAnimator.ofFloat(character,"translationY",0f,-dp("celebrate".equals(mood)?9:4),0f);
        android.animation.ObjectAnimator tilt=android.animation.ObjectAnimator.ofFloat(character,"rotation","thinking".equals(mood)?-3f:-1.5f,"thinking".equals(mood)?3f:1.5f);
        for(android.animation.ObjectAnimator a:new android.animation.ObjectAnimator[]{bob,tilt}){a.setDuration("celebrate".equals(mood)?850:2100);a.setRepeatCount(-1);a.setRepeatMode(android.animation.ValueAnimator.REVERSE);a.setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator());a.start();}
        character.setAlpha(0f);character.setScaleX(.96f);character.setScaleY(.96f);character.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(420).start();return frame;
    }'''
s=replace_method(s,"    private android.widget.FrameLayout shreyaAvatarFrame(",avatar)
# Premium answer cards + deterministic return-to-top after each selection.
scroll='''    private void shreyaScrollToQuestion(){content.post(()->{android.view.ViewParent q=content.getParent();while(q!=null&&!(q instanceof android.widget.ScrollView))q=q.getParent();if(q instanceof android.widget.ScrollView)((android.widget.ScrollView)q).smoothScrollTo(0,0);});}
'''
if "private void shreyaScrollToQuestion()" not in s:
    anchor="    private void shreyaSingleChoices("
    s=s.replace(anchor,scroll+anchor,1)
single=r'''    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        String selected=p.getString(key,"");
        for(String v:choices){
            boolean active=v.equals(selected);TextView t=txt((active?"✓":"○")+"    "+v,13,active?0xfff7efff:0xffddd6e5,true);
            t.setGravity(Gravity.CENTER_VERTICAL);t.setPadding(dp(15),0,dp(13),0);
            android.graphics.drawable.GradientDrawable b=bg(active?0xff3b2e4c:0xff1c1923,15);b.setStroke(dp(active?2:1),active?0xffb995df:0xff393340);t.setBackground(b);
            t.setElevation(dp(active?3:0));t.setOnClickListener(x->{p.edit().putString(key,v).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");shreyaScrollToQuestion();});
            box.addView(t,m(-1,dp(51),0,0,0,8));
        }
    }'''
multi=r'''    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){
        org.json.JSONArray selected;try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception e){selected=new org.json.JSONArray();}
        for(String v:choices){
            boolean active=false;for(int i=0;i<selected.length();i++)if(v.equals(selected.optString(i)))active=true;
            TextView t=txt((active?"✓":"＋")+"    "+v,12,active?0xfff7efff:0xffddd6e5,true);t.setGravity(Gravity.CENTER_VERTICAL);t.setPadding(dp(15),0,dp(13),0);
            android.graphics.drawable.GradientDrawable b=bg(active?0xff3b2e4c:0xff1c1923,15);b.setStroke(dp(active?2:1),active?0xffb995df:0xff393340);t.setBackground(b);t.setElevation(dp(active?3:0));
            t.setOnClickListener(x->{try{org.json.JSONArray old=new org.json.JSONArray(p.getString(key,"[]")),n=new org.json.JSONArray();boolean removed=false;for(int i=0;i<old.length();i++){String q=old.optString(i);if(q.equals(v)){removed=true;continue;}n.put(q);}if(!removed)n.put(v);p.edit().putString(key,n.toString()).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");shreyaScrollToQuestion();}catch(Exception ignored){}});
            box.addView(t,m(-1,dp(49),0,0,0,8));
        }
        box.addView(txt("SELECT ALL THAT APPLY",9,0xffa99ab8,true),m(-1,-2,0,dp(2),0,5));
    }'''
s=replace_method(s,"    private void shreyaSingleChoices(",single)
s=replace_method(s,"    private void shreyaMultiChoices(",multi)
# Add an animated cinematic entrance to every answer-interpretation chapter.
needle='''        content.addView(stage,m(-1,dp(560),0,0,0,0));
        ObjectAnimator zoom=ObjectAnimator.ofFloat(backdrop,"scaleX",1.10f,1.19f);'''
repl='''        content.addView(stage,m(-1,dp(560),0,0,0,0));
        // Full-screen chapter reveal: fade from black, slow camera push, foreground light sweep and staged Shreya entrance.
        View cinematicCurtain=new View(this);cinematicCurtain.setBackgroundColor(0xff030207);stage.addView(cinematicCurtain,new FrameLayout.LayoutParams(-1,-1));
        cinematicCurtain.animate().alpha(0f).setStartDelay(80).setDuration(1150).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();
        android.animation.ObjectAnimator drift=android.animation.ObjectAnimator.ofFloat(backdrop,"translationY",dp(10),-dp(12));drift.setDuration(12500);drift.setRepeatCount(-1);drift.setRepeatMode(android.animation.ValueAnimator.REVERSE);drift.setInterpolator(new AccelerateDecelerateInterpolator());drift.start();
        android.view.View glow=new View(this);android.graphics.drawable.GradientDrawable light=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,new int[]{0x00d6aaff,0x30d6aaff,0x00d6aaff});glow.setBackground(light);FrameLayout.LayoutParams gl=new FrameLayout.LayoutParams(dp(120),-1,Gravity.LEFT);stage.addView(glow,gl);glow.setTranslationX(-dp(150));glow.animate().translationX(getResources().getDisplayMetrics().widthPixels+dp(150)).setStartDelay(450).setDuration(1900).setInterpolator(new android.view.animation.AccelerateDecelerateInterpolator()).start();
        ObjectAnimator zoom=ObjectAnimator.ofFloat(backdrop,"scaleX",1.10f,1.19f);'''
if needle in s: s=s.replace(needle,repl,1) # The onboarding patch may already provide the cinematic entrance.
# Ensure title and Shreya enter with separate timing rather than appearing as a static card.
needle='''TextView words=txt(dialogue[scene[0]],14,0xffe7e0ee,false);words.setGravity(Gravity.CENTER);words.setLineSpacing(dp(4),1.08f);center.addView(words,m(-1,-2,0,0,0,0));stage.addView(center,new FrameLayout.LayoutParams(-1,-1));'''
repl='''TextView words=txt(dialogue[scene[0]],14,0xffe7e0ee,false);words.setGravity(Gravity.CENTER);words.setLineSpacing(dp(4),1.08f);center.addView(words,m(-1,-2,0,0,0,0));stage.addView(center,new FrameLayout.LayoutParams(-1,-1));center.setAlpha(0f);center.setTranslationY(dp(18));center.animate().alpha(1f).translationY(0f).setStartDelay(520).setDuration(850).setInterpolator(new android.view.animation.DecelerateInterpolator()).start();'''
if needle in s: s=s.replace(needle,repl,1) # The lower-third composition animates in as a single cinematic card.
g=Path("app/build.gradle");v=g.read_text();v,n1=re.subn(r"versionCode\s+\d+","versionCode 41",v,count=1);v,n2=re.subn(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.40'",v,count=1)
if n1!=1 or n2!=1: raise SystemExit("Version bump failed")
p.write_text(s);g.write_text(v)
print("Premium chapter motion, nine Shreya poses, answer-card redesign and automatic scroll repair applied.")
