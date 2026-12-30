from pathlib import Path
import re
from PIL import Image

def replace_method(src, signature, replacement):
    start=src.index(signature); brace=src.index("{",start); depth=0
    for i in range(brace,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0: return src[:start]+replacement+src[i+1:]
    raise SystemExit("Missing method boundary: "+signature)

atlas=Path("tools/shreya-approved-3x3.png")
im=Image.open(atlas).convert("RGBA")
if im.size!=(1254,1254): raise SystemExit("Approved Shreya atlas dimensions changed")
res=Path("app/src/main/res/drawable-nodpi")
for i in range(9):
    r,c=divmod(i,3)
    im.crop((c*418,r*418,(c+1)*418,(r+1)*418)).save(res/f"shreya_pose_{i}.png",optimize=True)

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
avatar=r'''    private android.widget.FrameLayout shreyaAvatarFrame(String mood,int widthDp,int heightDp){
        android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
        int pose="welcome".equals(mood)?0:"wave".equals(mood)?3:"listen".equals(mood)?2:"thinking".equals(mood)||"curious".equals(mood)?1:"explain".equals(mood)?4:"guide".equals(mood)?5:"point".equals(mood)?6:"celebrate".equals(mood)?8:7;
        int[] ids={R.drawable.shreya_pose_0,R.drawable.shreya_pose_1,R.drawable.shreya_pose_2,R.drawable.shreya_pose_3,R.drawable.shreya_pose_4,R.drawable.shreya_pose_5,R.drawable.shreya_pose_6,R.drawable.shreya_pose_7,R.drawable.shreya_pose_8};
        ImageView image=new ImageView(this);image.setImageResource(ids[pose]);image.setScaleType(ImageView.ScaleType.FIT_CENTER);image.setAdjustViewBounds(true);image.setContentDescription("Shreya "+mood);
        frame.addView(image,new android.widget.FrameLayout.LayoutParams(-1,-1));
        image.setAlpha(0f);image.setScaleX(.97f);image.setScaleY(.97f);image.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(220).start();return frame;
    }'''
s=replace_method(s,"    private android.widget.FrameLayout shreyaAvatarFrame(",avatar)

onboard=r'''    private void renderShreyaOnboarding(){
        nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(dp(18),dp(10),dp(18),dp(20));
        android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        final int total=17;int step=Math.max(0,Math.min(16,p.getInt("step",0)));String goal=p.getString("goal","JEE");
        String[] title={"Welcome to Cadence","What are you working towards?","Your usual phone time","What pulls you away?","What gets interrupted?","Your current rhythm","A realistic focus target","How do you prepare?","Your areas of focus","A moment to reflect","Put the estimate in perspective","Choose one first change","Your first daily target","A commitment that holds","When do you prefer to focus?","Connect useful data","Your starting point"};
        String[] line={"I'm Shreya. Let's build a setup around your real routine—not an imaginary perfect day.","Choose the main goal. Cadence will adapt the next questions.","An estimate is enough. You can refine it later.","Select every distraction that genuinely applies. Short-form video is separate from long-form viewing.","What tends to get displaced when your phone takes over?","Which description feels closest to an ordinary week?","Choose a target you can repeat. Consistency beats an impressive number you cannot sustain.","What best describes the way you study or work?","Choose the areas you want Cadence to keep in view.","The point is not to judge the past; it is to notice the pattern you want to change.","Your phone-time answer is an estimate, not proof that all of that time is wasted.","Start with one change you can actually test—not ten rules at once.","Set a first target for a normal day. You can adjust it later.","Choose the kind of commitment that feels honest today.","Pick a window that usually works. Your schedule remains editable.","Usage Access can show app foreground-time totals. It does not read messages or what you watch. You can skip it.","Your setup is ready. These are starting preferences, not a diagnosis."};
        String[] mood={"welcome","wave","curious","thinking","explain","thinking","guide","curious","point","listen","thinking","guide","explain","celebrate","curious","explain","celebrate"};
        LinearLayout box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);
        LinearLayout top=new LinearLayout(this);top.setGravity(Gravity.CENTER_VERTICAL);top.addView(txt("CADENCE",10,0xffd6c7ed,true),new LinearLayout.LayoutParams(0,-2,1));top.addView(txt((step+1)+" / "+total,10,0xffa99ab8,true));box.addView(top,m(-1,-2,0,0,0,8));
        android.widget.ProgressBar bar=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);bar.setMax(total);bar.setProgress(step+1);bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffb69acb));box.addView(bar,m(-1,dp(3),0,0,0,14));
        if(step==0||step==9||step==11||step==16){LinearLayout hero=new LinearLayout(this);hero.setGravity(Gravity.CENTER_VERTICAL);hero.setPadding(dp(12),dp(10),dp(12),dp(10));hero.setBackground(bg(0xff17151d,18));android.widget.FrameLayout art=shreyaAvatarFrame(mood[step],step==0?112:82,step==0?118:88);hero.addView(art,new LinearLayout.LayoutParams(dp(step==0?112:82),dp(step==0?118:88)));TextView quote=txt(line[step],12,0xffd7d0df,false);quote.setLineSpacing(dp(2),1f);hero.addView(quote,new LinearLayout.LayoutParams(0,-2,1));box.addView(hero,m(-1,-2,0,0,0,13));}
        TextView h=txt(title[step],24,0xfff4f0f7,true);box.addView(h,m(-1,-2,0,0,0,6));if(step!=0&&step!=9&&step!=11&&step!=16){TextView d=txt(line[step],12,0xffbdb5c8,false);d.setLineSpacing(dp(2),1f);box.addView(d,m(-1,-2,0,0,0,13));}
        if(step==0){box.addView(txt("A few thoughtful questions. A practical first plan. You stay in control of every permission and limit.",13,0xffc9c1d2,false),m(-1,-2,0,0,0,14));}
        if(step==1)shreyaSingleChoices(box,p,"goal",new String[]{"JEE","NEET","School / board exams","College / university","General productivity"});
        if(step==2)shreyaSingleChoices(box,p,"phone_time",new String[]{"Under 2 hours","2–4 hours","4–6 hours","6–8 hours","Over 8 hours","Not sure"});
        if(step==3)shreyaMultiChoices(box,p,"distractions",new String[]{"Short-form videos (Shorts / Reels)","Social media feeds","Long-form video / streaming","Games","Messaging / notifications","Browsing / other apps"});
        if(step==4)shreyaMultiChoices(box,p,"interrupted",new String[]{"Study or coursework","Sleep / winding down","Exercise or movement","Family / offline time","Personal projects","Nothing specific"});
        if(step==5)shreyaSingleChoices(box,p,"rhythm",new String[]{"Mostly consistent","Good days and difficult days","Often start late","Frequent interruptions","Still finding a routine"});
        if(step==6)shreyaSingleChoices(box,p,"focus_target",new String[]{"30 minutes","1 hour","2 hours","3 hours","4 hours","5+ hours","Not sure yet"});
        if(step==7)shreyaSingleChoices(box,p,"prep_style",new String[]{"Lectures + practice questions","Textbooks + problem solving","Revision + mock tests","Projects / independent work","A mix depending on the day"});
        if(step==8)shreyaMultiChoices(box,p,"subjects",goal.equals("JEE")?new String[]{"Physics","Chemistry","Mathematics"}:goal.equals("NEET")?new String[]{"Physics","Chemistry","Biology"}:new String[]{"Maths / quantitative work","Science","Languages / writing","Projects","Exam preparation","Other"});
        if(step==9){LinearLayout scene=new LinearLayout(this);scene.setOrientation(LinearLayout.VERTICAL);scene.setPadding(dp(15),dp(14),dp(15),dp(14));scene.setBackground(bg(0xff1d1923,17));scene.addView(txt("THE NEXT HOUR",9,0xffc7b5d9,true));scene.addView(txt("You sit down with one clear task. Your phone is nearby. A notification appears.",15,0xfff1edf5,true),m(-1,-2,0,dp(7),0,6));scene.addView(txt("What would make it easier to return?",12,0xffbdb5c8,false));box.addView(scene,m(-1,-2,0,0,0,10));shreyaSingleChoices(box,p,"return_support",new String[]{"A protected focus session","Fewer notifications","A clear first step","A short planned break","A gentle reminder"});}
        if(step==10){LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(15),dp(14),dp(15),dp(14));c.setBackground(bg(0xff1d1923,16));c.addView(txt("YOUR ESTIMATE",9,0xffc7b5d9,true));c.addView(txt("You estimated "+p.getString("phone_time","unknown").toLowerCase(java.util.Locale.ROOT)+" of phone use per day. That includes useful, social and relaxing time too. Cadence will only call a reduction real when measured data supports it.",13,0xffe1dbe8,false),m(-1,-2,0,dp(7),0,0));box.addView(c,m(-1,-2,0,0,0,10));}
        if(step==11){box.addView(txt("Pick one friction point to work on first. You can change the plan after you see how it feels in real life.",13,0xffc9c1d2,false),m(-1,-2,0,0,0,12));shreyaSingleChoices(box,p,"first_change",new String[]{"Protect one study window","Set a boundary for short-form apps","Reduce interruptions","Make starting easier","Track my routine for a week first"});}
        if(step==12){LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(15),dp(14),dp(15),dp(14));c.setBackground(bg(0xff1d1923,16));c.addView(txt("FIRST DAILY TARGET",9,0xffc7b5d9,true));c.addView(txt(p.getString("focus_target","1 hour")+" of focused work",21,0xfff4f0f7,true),m(-1,-2,0,dp(6),0,5));c.addView(txt("Start with one session. Add more only when the routine feels repeatable.",11,0xffbdb5c8,false));box.addView(c,m(-1,-2,0,0,0,10));shreyaSingleChoices(box,p,"target_confirm",new String[]{"This feels realistic","Make it a little easier","I'll choose later"});}
        if(step==13)shreyaSingleChoices(box,p,"commitment",new String[]{"I'll focus on showing up","I'll review progress weekly","I'll adjust without giving up","I'll start small and build gradually"});
        if(step==14)shreyaSingleChoices(box,p,"schedule_pref",new String[]{"Early morning","Late morning / afternoon","Evening","Night","Different every day"});
        if(step==15){boolean allowed=shreyaUsageAllowed();LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(15),dp(14),dp(15),dp(14));c.setBackground(bg(0xff1d1923,16));c.addView(txt(allowed?"USAGE ACCESS CONNECTED":"OPTIONAL CONNECTION",9,allowed?0xffa9d5b8:0xffc7b5d9,true));c.addView(txt(allowed?"Cadence can compare your estimate with Android foreground-time totals.":"Connect Android Usage Access to see app foreground-time totals. Cadence cannot read messages or the content you watch.",12,0xffd7d0df,false),m(-1,-2,0,dp(7),0,0));box.addView(c,m(-1,-2,0,0,0,10));Button b=button(allowed?"Review permission":"Open Usage Access settings");b.setOnClickListener(v->{try{startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}});box.addView(b,m(-1,dp(44),0,0,0,7));}
        if(step==16){LinearLayout c=new LinearLayout(this);c.setOrientation(LinearLayout.VERTICAL);c.setPadding(dp(15),dp(14),dp(15),dp(14));c.setBackground(bg(0xff1d1923,16));c.addView(txt("YOUR STARTING SETUP",9,0xffc7b5d9,true));TextView t=txt("Goal: "+goal+"\nPhone estimate: "+p.getString("phone_time","Not answered")+"\nFirst focus target: "+p.getString("focus_target","1 hour")+"\nFirst change: "+p.getString("first_change","Not selected")+"\nPreferred window: "+p.getString("schedule_pref","Not selected"),13,0xffe1dbe8,false);t.setLineSpacing(dp(4),1f);c.addView(t,m(-1,-2,0,dp(8),0,0));box.addView(c,m(-1,-2,0,0,0,12));box.addView(txt("You can edit these choices later. Cadence will not block apps unless you choose to configure blocking.",11,0xffbdb5c8,false));}
        LinearLayout footer=new LinearLayout(this);footer.setOrientation(LinearLayout.VERTICAL);Button next=button(step==0?"Begin":step==16?"Start Cadence":"Continue");next.setOnClickListener(v->{
            if(step==3&&!shreyaHasMulti(p,"distractions")||step==4&&!shreyaHasMulti(p,"interrupted")||step==8&&!shreyaHasMulti(p,"subjects")){toastOnboarding("Choose at least one answer.");return;}
            String required=step==9?"return_support":step==11?"first_change":step==12?"target_confirm":step==13?"commitment":step==14?"schedule_pref":"";if(!required.isEmpty()&&!p.contains(required)){toastOnboarding("Choose an answer before continuing.");return;}
            CadenceUiSounds.play(this,step==16?"complete":"select");if(step==16){p.edit().putBoolean("completed",true).putInt("step",17).apply();show("focus");}else{p.edit().putInt("step",step+1).apply();show("shreya_onboarding");}
        });footer.addView(next,m(-1,dp(49),0,0,0,5));if(step>0){TextView back=txt("‹  Back",11,0xffbdb5c8,true);back.setGravity(Gravity.CENTER);back.setPadding(0,dp(10),0,dp(7));back.setOnClickListener(v->{p.edit().putInt("step",step-1).apply();CadenceUiSounds.play(this,"back");show("shreya_onboarding");});footer.addView(back);}box.addView(footer,m(-1,-2,0,dp(12),0,0));content.addView(box,m(-1,-2,0,0,0,0));
    }
    private void toastOnboarding(String s){android.widget.Toast.makeText(this,s,android.widget.Toast.LENGTH_SHORT).show();}
    private boolean shreyaHasMulti(android.content.SharedPreferences p,String k){try{return new org.json.JSONArray(p.getString(k,"[]")).length()>0;}catch(Exception e){return false;}}
    private void shreyaSingleChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){String selected=p.getString(key,"");for(String v:choices){boolean active=v.equals(selected);TextView t=txt((active?"✓  ":"○  ")+v,13,active?0xfff4edf9:0xffddd6e5,true);t.setGravity(Gravity.CENTER_VERTICAL);t.setPadding(dp(14),0,dp(12),0);android.graphics.drawable.GradientDrawable b=bg(active?0xff332b3d:0xff1b1921,14);b.setStroke(dp(1),active?0xff9c82b5:0xff393340);t.setBackground(b);t.setOnClickListener(x->{p.edit().putString(key,v).apply();CadenceUiSounds.play(this,"select");show("shreya_onboarding");});box.addView(t,m(-1,dp(47),0,0,0,7));}}
    private void shreyaMultiChoices(LinearLayout box,android.content.SharedPreferences p,String key,String[] choices){org.json.JSONArray selected;try{selected=new org.json.JSONArray(p.getString(key,"[]"));}catch(Exception e){selected=new org.json.JSONArray();}for(String v:choices){boolean active=false;for(int i=0;i<selected.length();i++)if(v.equals(selected.optString(i)))active=true;final boolean chosen=active;TextView t=txt((active?"✓  ":"＋  ")+v,12,active?0xfff4edf9:0xffddd6e5,true);t.setGravity(Gravity.CENTER_VERTICAL);t.setPadding(dp(14),0,dp(12),0);android.graphics.drawable.GradientDrawable b=bg(active?0xff332b3d:0xff1b1921,14);b.setStroke(dp(1),active?0xff9c82b5:0xff393340);t.setBackground(b);t.setOnClickListener(x->{try{org.json.JSONArray old=new org.json.JSONArray(p.getString(key,"[]")),n=new org.json.JSONArray();boolean removed=false;for(int i=0;i<old.length();i++){String q=old.optString(i);if(q.equals(v)){removed=true;continue;}n.put(q);}if(!removed)n.put(v);p.edit().putString(key,n.toString()).apply();show("shreya_onboarding");}catch(Exception ignored){}});box.addView(t,m(-1,dp(45),0,0,0,7));}box.addView(txt("Select all that apply.",9,0xff938a9d,false),m(-1,-2,0,0,0,5));}
'''
s=replace_method(s,"    private void renderShreyaOnboarding(){",onboard)

# Rebuild the companion page as a restrained chat workspace, retain the existing analytics tabs and memory.
assistant=r'''    private void renderShreyaAssistant(){
        nav.setVisibility(View.GONE);content.setPadding(dp(16),dp(12),dp(16),dp(20));
        LinearLayout page=new LinearLayout(this);page.setOrientation(LinearLayout.VERTICAL);
        LinearLayout hero=new LinearLayout(this);hero.setGravity(Gravity.CENTER_VERTICAL);hero.setPadding(dp(13),dp(11),dp(13),dp(11));hero.setBackground(bg(0xff17151d,18));
        android.widget.FrameLayout art=shreyaAvatarFrame("listen",88,96);hero.addView(art,new LinearLayout.LayoutParams(dp(88),dp(96)));
        LinearLayout intro=new LinearLayout(this);intro.setOrientation(LinearLayout.VERTICAL);intro.setPadding(dp(10),0,0,0);
        intro.addView(txt("SHREYA  ·  CADENCE COMPANION",9,0xffc7b5d9,true),m(-1,-2,0,0,0,5));
        intro.addView(txt("Let's make the next step clear.",17,0xfff4f0f7,true),m(-1,-2,0,0,0,5));
        TextView desc=txt("Ask about your routine, focus data or app settings. Advice is based on the information Cadence actually has.",11,0xffbdb5c8,false);desc.setLineSpacing(dp(2),1f);intro.addView(desc,m(-1,-2,0,0,0,7));
        TextView voice=txt("▶  PLAY SHREYA'S INTRO",9,0xffc7b5d9,true);voice.setOnClickListener(v->speakShreya("Hi, I'm Shreya. What would you like to work through?"));intro.addView(voice);hero.addView(intro,new LinearLayout.LayoutParams(0,-2,1));page.addView(hero,m(-1,-2,0,0,0,12));
        LinearLayout convo=new LinearLayout(this);convo.setOrientation(LinearLayout.VERTICAL);convo.setPadding(dp(13),dp(13),dp(13),dp(13));convo.setBackground(bg(0xff1b1921,17));
        LinearLayout hd=new LinearLayout(this);hd.setGravity(Gravity.CENTER_VERTICAL);hd.addView(txt("CONVERSATION",10,0xffd6c7ed,true),new LinearLayout.LayoutParams(0,-2,1));TextView clear=txt("CLEAR",9,0xffa99ab8,true);hd.addView(clear);clear.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Clear conversation?").setMessage("This removes the locally saved conversation. Your onboarding answers and notes stay unchanged.").setNegativeButton("Cancel",null).setPositiveButton("Clear",(d,w)->{shreyaClearConversation();show("shreya_assistant");}).show());convo.addView(hd,m(-1,-2,0,0,0,10));
        try{org.json.JSONArray a=new org.json.JSONArray(shreyaData().getString("conversation","[]"));for(int i=Math.max(0,a.length()-12);i<a.length();i++){org.json.JSONObject item=a.getJSONObject(i);boolean user="user".equals(item.optString("role"));LinearLayout bubble=new LinearLayout(this);bubble.setOrientation(LinearLayout.VERTICAL);bubble.setPadding(dp(11),dp(9),dp(11),dp(9));bubble.setBackground(bg(user?0xff31283b:0xff24212b,14));bubble.addView(txt(user?"YOU":"SHREYA",8,user?0xffc7b5d9:0xffbba5d2,true),m(-1,-2,0,0,0,4));TextView body=txt(item.optString("text"),12,0xffe5deeb,false);body.setLineSpacing(dp(2),1f);bubble.addView(body);LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(user?dp(260):-1,-2);lp.gravity=user?Gravity.RIGHT:Gravity.LEFT;lp.bottomMargin=dp(7);convo.addView(bubble,lp);}}catch(Exception ignored){}
        if(convo.getChildCount()==1)convo.addView(txt("I'm here. Tell me what feels difficult, or ask me to help you choose one next action.",12,0xffc9c1d2,false));
        page.addView(convo,m(-1,-2,0,0,0,10));
        EditText input=new EditText(this);input.setMinLines(1);input.setMaxLines(4);input.setHint("Message Shreya in English or Hinglish…");input.setTextColor(WHITE);input.setHintTextColor(MUTED);input.setTextSize(14);input.setPadding(dp(13),dp(12),dp(13),dp(12));input.setBackground(bg(0xff1b1921,14));page.addView(input,m(-1,-2,0,0,0,8));
        LinearLayout actions=new LinearLayout(this);Button send=button("Send message"),mic=button("Speak");actions.addView(send,new LinearLayout.LayoutParams(0,dp(45),1));actions.addView(mic,new LinearLayout.LayoutParams(0,dp(45),1));page.addView(actions,m(-1,-2,0,0,0,12));
        LinearLayout memory=new LinearLayout(this);memory.setOrientation(LinearLayout.VERTICAL);memory.setPadding(dp(14),dp(13),dp(14),dp(13));memory.setBackground(bg(0xff17151d,17));
        LinearLayout mh=new LinearLayout(this);mh.setGravity(Gravity.CENTER_VERTICAL);mh.addView(txt("YOUR NOTES & CONTEXT",10,0xffd6c7ed,true),new LinearLayout.LayoutParams(0,-2,1));TextView reset=txt("CLEAR NOTES",8,0xffa99ab8,true);mh.addView(reset);reset.setOnClickListener(v->new android.app.AlertDialog.Builder(this).setTitle("Clear saved notes?").setMessage("This clears only the notes you entered for Shreya.").setNegativeButton("Cancel",null).setPositiveButton("Clear",(d,w)->{shreyaClearMemory();show("shreya_assistant");}).show());memory.addView(mh,m(-1,-2,0,0,0,7));
        memory.addView(txt("Edit what Shreya should keep in mind. Saved locally on this device.",10,0xffbdb5c8,false),m(-1,-2,0,0,0,8));
        EditText notes=new EditText(this);notes.setMinLines(3);notes.setMaxLines(5);notes.setGravity(Gravity.TOP|Gravity.START);notes.setText(shreyaMemory());notes.setHint("Goals, preferences and useful context…");notes.setTextColor(WHITE);notes.setHintTextColor(MUTED);notes.setTextSize(13);notes.setPadding(dp(12),dp(10),dp(12),dp(10));notes.setBackground(bg(0xff211e28,12));memory.addView(notes,m(-1,-2,0,0,0,6));
        TextView saved=txt("✓  SAVED ON THIS DEVICE",8,0xffa99ab8,true);memory.addView(saved);notes.addTextChangedListener(new android.text.TextWatcher(){public void beforeTextChanged(CharSequence s,int st,int c,int a){}public void onTextChanged(CharSequence s,int st,int before,int count){shreyaData().edit().putString("user_memory",s.toString()).apply();saved.setText("✓  SAVED AUTOMATICALLY");}public void afterTextChanged(android.text.Editable e){}});
        page.addView(memory,m(-1,-2,0,0,0,12));renderShreyaAnalysis(page);
        TextView privacy=txt("Conversation and notes are stored locally. Android Usage Access is separate and optional.",9,MUTED,false);privacy.setGravity(Gravity.CENTER);page.addView(privacy,m(-1,-2,0,0,0,8));
        send.setOnClickListener(v->{String q=input.getText().toString().trim();if(q.isEmpty())return;String a=shreyaLocalReply(q);shreyaSaveTurn(q,a);speakShreya(a);show("shreya_assistant");});
        mic.setOnClickListener(v->startShreyaListening(input,new TextView(this),mic));
        TextView back=txt("‹  Back to Cadence",11,MUTED,true);back.setGravity(Gravity.CENTER);back.setPadding(0,dp(13),0,dp(8));back.setOnClickListener(v->show("focus"));page.addView(back,m(-1,-2,0,0,0,2));
        content.addView(page,m(-1,-2,0,0,0,0));
    }'''
s=replace_method(s,"    private void renderShreyaAssistant(){",assistant)

# Point the existing analytics views at the new onboarding answer keys; retain fallback for older installs.
s=s.replace('String phone=a.getString("phone_time","Not answered"),pull=a.getString("distraction","Not answered"),window=a.getString("distraction_time","Not answered");','String phone=a.getString("phone_time","Not answered"),pull=a.getString("distractions",a.getString("distraction","Not answered")),window=a.getString("schedule_pref",a.getString("distraction_time","Not answered"));',1)
s=s.replace('String goal=a.getString("study_goal","Not answered"),pattern=a.getString("phone_pattern","Not answered"),recovery=a.getString("return_time","Not answered");','String goal=a.getString("focus_target",a.getString("study_goal","Not answered")),pattern=a.getString("first_change",a.getString("phone_pattern","Not answered")),recovery=a.getString("return_support",a.getString("return_time","Not answered"));',1)
p.write_text(s)
g=Path("app/build.gradle");v=g.read_text();v,n1=re.subn(r"versionCode\s+\d+","versionCode 38",v,count=1);v,n2=re.subn(r"versionName\s+['\"][^'\"]+['\"]","versionName '1.37'",v,count=1)
if n1!=1 or n2!=1: raise SystemExit("Version bump failed")
g.write_text(v)
for token in ["private void renderShreyaOnboarding(){","private void renderShreyaAssistant(){","THE NEXT HOUR","YOUR STARTING SETUP","renderShreyaAnalysis(page)"]:
    if token not in p.read_text(): raise SystemExit("Acceptance check failed: "+token)
for i in range(9):
    if not (res/f"shreya_pose_{i}.png").exists(): raise SystemExit("Missing pose "+str(i))
print("Cadence premium Shreya redesign applied: 17 onboarding steps, companion workspace, five analytics tabs, nine approved poses.")
