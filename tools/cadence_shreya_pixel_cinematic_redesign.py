from pathlib import Path
import sys

root=Path(sys.argv[1])
java=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'
s=java.read_text()

# Recompose onboarding as a full-screen pixel-art scene with compact floating dialogue and QA.
s=s.replace('''        nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,dp(24));''','''        nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,0);''',1)
s=s.replace('''        FrameLayout hero=new FrameLayout(this);hero.setClipChildren(true);ImageView bg=new ImageView(this);''','''        FrameLayout hero=new FrameLayout(this);hero.setClipChildren(true);hero.setBackgroundColor(0xff08070d);ImageView bg=new ImageView(this);''',1)
s=s.replace('''        TextView label=txt("CADENCE  /  PERSONAL JOURNEY",9,0xffe2d5ef,true);''','''        TextView label=txt("CADENCE  /  PERSONAL JOURNEY",9,0xffe2d5ef,true);''',1)
# Dialogue is now a small floating window, not a full-width page heading.
s=s.replace('''        LinearLayout words=new LinearLayout(this);words.setOrientation(LinearLayout.VERTICAL);words.setPadding(dp(23),0,dp(23),dp(24));words.setGravity(Gravity.BOTTOM);
        words.addView(txt(step<=3?"CHAPTER 01  ·  THE BEGINNING":step<=7?"CHAPTER 02  ·  YOUR RHYTHM":step<=10?"CHAPTER 03  ·  THE PATTERN":step<=13?"CHAPTER 04  ·  THE PLAN":"CHAPTER 05  ·  THE FIRST STEP",9,0xffd4bce9,true),m(-1,-2,0,0,0,9));
        TextView title=txt(titles[step],28,0xfffaf7ff,true);title.setLineSpacing(dp(1),1f);words.addView(title,m(-1,-2,0,0,0,9));TextView subtitle=txt(shreyaOnboardingPrompt(step,p),13,0xffe1d9e9,false);subtitle.setLineSpacing(dp(3),1f);words.addView(subtitle,m(-1,-2,0,0,dp(82),0));hero.addView(words,new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
        FrameLayout avatar=shreyaAvatarFrame(mood[step],84,94);FrameLayout.LayoutParams ap=new FrameLayout.LayoutParams(dp(84),dp(94),Gravity.BOTTOM|Gravity.RIGHT);ap.setMargins(0,0,dp(8),dp(12));hero.addView(avatar,ap);avatar.setAlpha(0f);avatar.animate().alpha(1f).translationY(0).setDuration(800).start();content.addView(hero,m(-1,dp(400),0,0,0,0));''','''        LinearLayout words=new LinearLayout(this);words.setOrientation(LinearLayout.VERTICAL);words.setPadding(dp(14),dp(11),dp(14),dp(11));words.setBackground(bg(0xe8171421,16));words.setElevation(dp(10));
        words.addView(txt(step<=3?"CHAPTER 01  ·  THE BEGINNING":step<=7?"CHAPTER 02  ·  YOUR RHYTHM":step<=10?"CHAPTER 03  ·  THE PATTERN":step<=13?"CHAPTER 04  ·  THE PLAN":"CHAPTER 05  ·  THE FIRST STEP",8,0xffd4bce9,true),m(-1,-2,0,0,0,4));
        TextView title=txt(titles[step],17,0xfffaf7ff,true);title.setLineSpacing(0,1f);words.addView(title,m(-1,-2,0,0,0,4));TextView subtitle=txt(shreyaOnboardingPrompt(step,p),11,0xffe1d9e9,false);subtitle.setLineSpacing(dp(2),1f);words.addView(subtitle,m(-1,-2,0,0,0,0));
        FrameLayout.LayoutParams wp=new FrameLayout.LayoutParams(-1,-2,Gravity.TOP);wp.setMargins(dp(14),dp(58),dp(14),0);hero.addView(words,wp);
''',1)
# QA is a compact translucent floating window anchored over the full-screen scene.
s=s.replace('''        LinearLayout lower=new LinearLayout(this);lower.setOrientation(LinearLayout.VERTICAL);lower.setPadding(dp(22),dp(18),dp(22),dp(8));lower.setBackgroundColor(0xff09080e);''','''        LinearLayout lower=new LinearLayout(this);lower.setOrientation(LinearLayout.VERTICAL);lower.setPadding(dp(13),dp(12),dp(13),dp(10));lower.setBackground(bg(0xe915121e,19));lower.setElevation(dp(16));''',1)
s=s.replace('''        lower.addView(progressHead,m(-1,-2,0,0,0,8));''','''        lower.addView(progressHead,m(-1,-2,0,0,0,5));''',1)
s=s.replace('''        lower.addView(progressTrack,m(-1,dp(4),0,0,0,13));''','''        lower.addView(progressTrack,m(-1,dp(3),0,0,0,7));''',1)
s=s.replace('''        LinearLayout footer=new LinearLayout(this);footer.setOrientation(LinearLayout.VERTICAL);Button next=button(step==0?"Enter the story":step==16?"Begin your story":"Continue");''','''        LinearLayout footer=new LinearLayout(this);footer.setOrientation(LinearLayout.VERTICAL);Button next=button(step==0?"Enter the story":step==16?"Begin your story":"Continue");''',1)
s=s.replace('''        lower.addView(footer,m(-1,-2,0,dp(12),0,0));content.addView(lower,m(-1,-2,0,0,0,0));''','''        lower.addView(footer,m(-1,-2,0,dp(7),0,0));
        FrameLayout.LayoutParams qaLp=new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);qaLp.setMargins(dp(10),0,dp(10),dp(10));hero.addView(lower,qaLp);
        // Shreya is a foreground character in every onboarding chapter, never a tiny corner decoration.
        FrameLayout companion=shreyaAvatarFrame(mood[step],156,174);
        companion.setVisibility(View.VISIBLE);companion.setAlpha(1f);companion.setElevation(dp(28));
        companion.setContentDescription("Shreya, your companion");
        FrameLayout.LayoutParams companionLp=new FrameLayout.LayoutParams(dp(156),dp(174),Gravity.LEFT|Gravity.CENTER_VERTICAL);
        companionLp.leftMargin=dp(8);companionLp.topMargin=dp(38);
        hero.addView(companion,companionLp);companion.bringToFront();
        int screenHeight=getResources().getDisplayMetrics().heightPixels;
        content.addView(hero,m(-1,Math.max(dp(620),screenHeight),0,0,0,0));''',1)

# Make the chapter-ending story scenes non-skippable: remove the SKIP CHAPTER control.
s=s.replace('''TextView skip=txt("SKIP CHAPTER",9,0xff8e849a,true);skip.setPadding(dp(14),dp(8),dp(14),dp(8));skip.setOnClickListener(v->{if(chapterIndex<4){int resume=p.getInt("resume_step",chapterIndex==0?4:chapterIndex==1?8:chapterIndex==2?11:14);p.edit().putInt("step",resume).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("shreya_onboarding");}else{p.edit().putBoolean("completed",true).putInt("step",17).remove("story_step").remove("resume_step").apply();stopCinematicScore();show("focus");}});actions.addView(skip);''','',1)
java.write_text(s)
print("Applied full-screen pixel-scene onboarding and compact floating QA window; removed cinematic skip control.")
