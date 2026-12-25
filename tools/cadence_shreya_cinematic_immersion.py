from pathlib import Path

p = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = p.read_text()

# Cinematic story pages must not inherit the ordinary page-help chip or first-visit guide.
old = 'if(!target.equals("active_focus")&&!target.equals("shreya_onboarding")&&!target.equals("shreya_assistant")){'
new = 'if(!target.equals("active_focus")&&!target.equals("shreya_onboarding")&&!target.equals("shreya_story")&&!target.equals("shreya_assistant")){'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("Story guide exclusion anchor missing")

# A cinematic interlude owns the whole screen; restore normal system bars on every other page.
old = '        page=target;\\n        if(!"active_focus".equals(target)&&'
new = '''        page=target;
        if("shreya_story".equals(target)){
            getWindow().setFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN,
                    android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN);
        }else{
            getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_FULLSCREEN);
        }
        if(!"active_focus".equals(target)&&'''
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("Cinematic system-bar lifecycle anchor missing")

# Remove ordinary page gutters and use the available device height for the cinematic plate.
old = 'playCinematicScore();if(cinematicScore!=null){try{cinematicScore.seekTo(Math.min(40000,Math.max(0,getSharedPreferences("cadence_shreya",MODE_PRIVATE).getInt("story_step",0)*8000)));}catch(Exception ignored){}}nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,dp(16));'
new = 'playCinematicScore();if(cinematicScore!=null){try{cinematicScore.seekTo(Math.min(40000,Math.max(0,getSharedPreferences("cadence_shreya",MODE_PRIVATE).getInt("story_step",0)*8000)));}catch(Exception ignored){}}nav.setVisibility(View.GONE);content.removeAllViews();content.setPadding(0,0,0,0);'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("Cinematic content-gutter anchor missing")

old = '        content.addView(stage,m(-1,dp(560),0,0,0,0));'
new = '''        int cinematicHeight=Math.max(dp(560),getResources().getDisplayMetrics().heightPixels-dp(112));
        content.addView(stage,m(-1,cinematicHeight,0,0,0,0));'''
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("Cinematic stage-height anchor missing")

p.write_text(s)
print("Shreya cinematic immersion patch applied.")
