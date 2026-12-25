from pathlib import Path
import sys
root=Path(sys.argv[1]); java=root/'app/src/main/java/com/jeedaily/v3/CadenceActivity.java'
s=java.read_text()
old='''        frame.postDelayed(()->{
            if(isFinishing())return;
            if(content==null){
                boolean done=getSharedPreferences("cadence_shreya",MODE_PRIVATE).getBoolean("completed",false);
                show(done?"focus":"shreya_onboarding");
            }
        },2450L);'''
new='''        // The splash is a temporary launch layer. Always replace it with the real page;
        // never leave the activity waiting on a stale content reference.
        frame.postDelayed(()->{
            if(isFinishing())return;
            boolean done=getSharedPreferences("cadence_shreya",MODE_PRIVATE).getBoolean("completed",false);
            try {
                show(done?"focus":"shreya_onboarding");
            } catch(Throwable error) {
                android.util.Log.e("CadenceStartup","Failed to render first page",error);
                renderShreyaStartupFallback(error);
            }
        },2450L);'''
if old not in s: raise SystemExit('Splash handoff block did not match source')
s=s.replace(old,new,1)
anchor='    private void toastOnboarding(String s){'
fallback='''    private void renderShreyaStartupFallback(Throwable error){
        try {
            android.widget.FrameLayout page=new android.widget.FrameLayout(this);
            page.setBackgroundColor(0xff08070d);
            android.widget.LinearLayout panel=new android.widget.LinearLayout(this);
            panel.setOrientation(android.widget.LinearLayout.VERTICAL);
            panel.setGravity(android.view.Gravity.CENTER);
            panel.setPadding(dp(28),dp(24),dp(28),dp(24));
            TextView title=txt("Shreya is loading",22,0xfff5edff,true);
            title.setGravity(android.view.Gravity.CENTER);
            panel.addView(title,m(-1,-2,0,0,0,12));
            TextView detail=txt("The first screen could not be drawn. Retry to open your journey.",13,0xffc9bfd4,false);
            detail.setGravity(android.view.Gravity.CENTER);
            panel.addView(detail,m(-1,-2,0,0,0,18));
            Button retry=button("Retry");
            retry.setOnClickListener(v->{try{show("shreya_onboarding");}catch(Throwable t){android.util.Log.e("CadenceStartup","Retry failed",t);}});
            panel.addView(retry,m(-1,dp(50),0,0,0,0));
            page.addView(panel,new android.widget.FrameLayout.LayoutParams(-1,-2,android.view.Gravity.CENTER));
            setContentView(page);
        } catch(Throwable fallbackError) {
            android.util.Log.e("CadenceStartup","Fallback page failed",fallbackError);
        }
    }

'''
if anchor not in s: raise SystemExit('Fallback insertion point not found')
s=s.replace(anchor,fallback+anchor,1)
java.write_text(s)
print('Patched splash handoff and added a visible startup fallback.')
