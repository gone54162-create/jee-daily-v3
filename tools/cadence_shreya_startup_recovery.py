from pathlib import Path
import re,sys
root=Path(sys.argv[1]); java=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'; s=java.read_text()
pattern=r'''        frame\.postDelayed\(\(\)->\{\s*if\(!isFinishing\(\)\s*&&\s*content==null\)\s*\{\s*boolean done=getSharedPreferences\("cadence_shreya",MODE_PRIVATE\)\.getBoolean\("completed",false\);\s*show\(done\?"focus":"shreya_onboarding"\);\s*\}\s*\},2450L\);'''
replacement='''        // Always replace the splash layer with the first real page.
        frame.postDelayed(()->{
            if(isFinishing())return;
            boolean done=getSharedPreferences("cadence_shreya",MODE_PRIVATE).getBoolean("completed",false);
            try { show(done?"focus":"shreya_onboarding"); }
            catch(Throwable error){ android.util.Log.e("CadenceStartup","First page render failed",error); renderShreyaStartupFallback(error); }
        },2450L);'''
s,n=re.subn(pattern,lambda m:replacement,s,count=1)
if n!=1: raise SystemExit('Could not locate splash callback; no source changed')
anchor='    private void toastOnboarding(String s){'
fallback='''    private void renderShreyaStartupFallback(Throwable error){
        try {
            FrameLayout page=new FrameLayout(this);page.setBackgroundColor(0xff08070d);
            LinearLayout panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setGravity(Gravity.CENTER);panel.setPadding(dp(28),dp(24),dp(28),dp(24));
            TextView title=txt("Shreya is loading",22,0xfff5edff,true);title.setGravity(Gravity.CENTER);panel.addView(title,m(-1,-2,0,0,0,12));
            TextView detail=txt("The first screen could not be drawn. Retry to open your journey.",13,0xffc9bfd4,false);detail.setGravity(Gravity.CENTER);panel.addView(detail,m(-1,-2,0,0,0,18));
            Button retry=button("Retry");retry.setOnClickListener(v->{try{show("shreya_onboarding");}catch(Throwable t){android.util.Log.e("CadenceStartup","Retry failed",t);}});panel.addView(retry,m(-1,dp(50),0,0,0,0));
            page.addView(panel,new FrameLayout.LayoutParams(-1,-2,Gravity.CENTER));setContentView(page);
        }catch(Throwable fallbackError){android.util.Log.e("CadenceStartup","Fallback page failed",fallbackError);}
    }

'''
if 'private void renderShreyaStartupFallback(Throwable error)' not in s:
 if anchor not in s: raise SystemExit('Fallback insertion point missing')
 s=s.replace(anchor,fallback+anchor,1)
java.write_text(s)
print('Startup recovery patch applied.')
