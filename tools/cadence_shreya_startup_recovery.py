from pathlib import Path
import re,sys

root=Path(sys.argv[1])
java=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'
s=java.read_text()

# A watchdog is scheduled before the splash is constructed, so even a splash
# rendering exception cannot leave the activity permanently on a blank frame.
if 'private boolean cadenceStartupRouted=false;' not in s:
    anchor='private boolean suppressShreyaGuideOnce=false;'
    if anchor not in s:
        raise SystemExit('Could not find startup field anchor')
    s=s.replace(anchor,anchor+' private boolean cadenceStartupRouted=false;',1)

oncreate=r'(@Override protected void onCreate\(Bundle b\) \{\s*super\.onCreate\(b\);\s*getWindow\(\)\.setStatusBarColor\(BG\);\s*getWindow\(\)\.setNavigationBarColor\(Color\.BLACK\);\s*)showCadenceSplash\(\);(\s*\})'
replacement=r'\1scheduleCadenceStartupWatchdog(); try { showCadenceSplash(); } catch(Throwable error) { android.util.Log.e("CadenceStartup","Splash creation failed",error); routeToCadenceInitialPage(); }\2'
s,n=re.subn(oncreate,replacement,s,count=1)
if n!=1:
    if 'scheduleCadenceStartupWatchdog();' not in s:
        raise SystemExit('Could not patch onCreate startup sequence')

methods='''    private void scheduleCadenceStartupWatchdog(){
        android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper());
        handler.postDelayed(()->{if(!cadenceStartupRouted)routeToCadenceInitialPage();},3200L);
        handler.postDelayed(()->{if(!cadenceStartupRouted)routeToCadenceInitialPage();},5600L);
    }

    private void routeToCadenceInitialPage(){
        if(isFinishing()||cadenceStartupRouted)return;
        android.content.SharedPreferences journey=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
        boolean resetFor155=!journey.getBoolean("qa_launch_reset_v156",false);
        if(resetFor155){
            journey.edit().putBoolean("qa_launch_reset_v156",true)
                .putBoolean("qa_intro_seen_v1",false).putBoolean("completed",false)
                .putInt("step",0).remove("story_step").remove("resume_step").apply();
            android.util.Log.i("CadenceStartup","v1.56 first-run migration: opening Shreya introduction");
        }
        boolean introSeen=journey.getBoolean("qa_intro_seen_v1",false);
        boolean done=journey.getBoolean("completed",false);
        try{
            if(!introSeen){journey.edit().putBoolean("completed",false).putInt("step",0).apply();show("shreya_intro");}
            else show(done?"focus":"shreya_onboarding");
            if(content==null||content.getChildCount()==0)throw new IllegalStateException("Initial page rendered no content");
            cadenceStartupRouted=true;
            android.util.Log.i("CadenceStartup","Initial page rendered: "+(!introSeen?"shreya_intro":(done?"focus":"shreya_onboarding")));
        }catch(Throwable error){
            android.util.Log.e("CadenceStartup","Initial page render failed",error);
            renderCadenceEmergencyScreen(error);
        }
    }

    private void renderCadenceEmergencyScreen(Throwable startupError){
        try{
            android.widget.FrameLayout frame=new android.widget.FrameLayout(this);
            frame.setBackgroundColor(0xff08070d);
            android.widget.LinearLayout panel=new android.widget.LinearLayout(this);
            panel.setOrientation(android.widget.LinearLayout.VERTICAL);
            panel.setGravity(android.view.Gravity.CENTER);
            panel.setPadding(dp(28),dp(24),dp(28),dp(24));
            android.widget.TextView title=new android.widget.TextView(this);
            title.setText("Let’s get Cadence open.");
            title.setTextColor(0xfff5edff);title.setTextSize(23);title.setGravity(android.view.Gravity.CENTER);
            panel.addView(title,new android.widget.LinearLayout.LayoutParams(-1,-2));
            android.widget.TextView detail=new android.widget.TextView(this);
            String diagnostic=startupError==null?"Unknown startup error":startupError.getClass().getName()+": "+String.valueOf(startupError.getMessage());
            android.util.Log.e("CadenceStartup","VISIBLE_DIAGNOSTIC: "+diagnostic,startupError);
            detail.setText("The introduction could not load. You can still try opening Cadence.\\n\\nDiagnostic: "+diagnostic);
            detail.setTextColor(0xffc9bfd4);detail.setTextSize(14);detail.setGravity(android.view.Gravity.CENTER);
            android.widget.LinearLayout.LayoutParams detailLp=new android.widget.LinearLayout.LayoutParams(-1,-2);
            detailLp.topMargin=dp(14);panel.addView(detail,detailLp);
            android.widget.Button open=new android.widget.Button(this);\n            open.setText("Open Cadence");\n            open.setOnClickListener(v->{try{getSharedPreferences("cadence_shreya",MODE_PRIVATE).edit().putBoolean("completed",true).apply();show("focus");}catch(Throwable e){android.util.Log.e("CadenceStartup","Focus fallback failed",e);}});\n            android.widget.LinearLayout.LayoutParams openLp=new android.widget.LinearLayout.LayoutParams(-1,dp(52));\n            openLp.topMargin=dp(20);panel.addView(open,openLp);\n            android.widget.Button retry=new android.widget.Button(this);
            retry.setText("Retry");
            retry.setOnClickListener(v->{cadenceStartupRouted=false;routeToCadenceInitialPage();});
            android.widget.LinearLayout.LayoutParams retryLp=new android.widget.LinearLayout.LayoutParams(-1,dp(52));
            retryLp.topMargin=dp(20);panel.addView(retry,retryLp);
            frame.addView(panel,new android.widget.FrameLayout.LayoutParams(-1,-2,android.view.Gravity.CENTER));
            setContentView(frame);
            cadenceStartupRouted=true;
        }catch(Throwable fallbackError){
            android.util.Log.e("CadenceStartup","Emergency screen failed",fallbackError);
        }
    }

'''
if 'private void scheduleCadenceStartupWatchdog()' not in s:
    anchor='    private void showCadenceSplash() {'
    if anchor not in s: raise SystemExit('Could not find splash method anchor')
    s=s.replace(anchor,methods+anchor,1)

# Replace the single splash callback with the same idempotent route used by
# the watchdog. Do not gate the handoff on the content field being null.
pattern=r'''        frame\.postDelayed\(\(\)->\{\s*if\(!isFinishing\(\)\s*&&\s*content==null\)\s*\{\s*boolean done=getSharedPreferences\("cadence_shreya",MODE_PRIVATE\)\.getBoolean\("completed",false\);\s*show\(done\?"focus":"shreya_onboarding"\);\s*\}\s*\},2450L\);'''
replacement='''        frame.postDelayed(()->routeToCadenceInitialPage(),2450L);'''
s,n=re.subn(pattern,lambda m:replacement,s,count=1)
if n==0 and 'frame.postDelayed(()->routeToCadenceInitialPage(),2450L);' not in s:
    raise SystemExit('Could not patch splash handoff callback')

# The intro is a full-screen onboarding route, not a normal Cadence page.
# Do not prepend the generic companion chip or page-guide card to it.
old_guide='if(!target.equals("active_focus")&&!target.equals("shreya_onboarding")&&!target.equals("shreya_story")&&!target.equals("shreya_assistant")){'
new_guide='if(!target.equals("active_focus")&&!target.equals("shreya_intro")&&!target.equals("shreya_onboarding")&&!target.equals("shreya_story")&&!target.equals("shreya_assistant")){'
if old_guide in s:
    s=s.replace(old_guide,new_guide,1)
elif new_guide not in s:
    raise SystemExit('Could not isolate Shreya intro from generic page-guide injection')

# Keep lifecycle resume from rebuilding a Shreya route while its cinematic handoff is active.
resume_old='if(content!=null){suppressShreyaGuideOnce=true;show(page);}'
resume_new='if(content!=null&&(page==null||!page.startsWith("shreya_"))){suppressShreyaGuideOnce=true;show(page);}'
if resume_old in s:
    s=s.replace(resume_old,resume_new,1)
elif resume_new not in s:
    raise SystemExit('Could not protect Shreya routes from onResume rebuild')

java.write_text(s)
print('Startup watchdog and native emergency recovery applied.')
