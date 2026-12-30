from pathlib import Path

p=Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
old='''        addPermissionStep("4 · Accessibility","Lets Cadence detect selected apps, supported short-form feeds and multi-window changes during Focus.",hasAccessibilityAccess(),"ENABLED",()->openAccessibilitySettings());
        addPermissionStep("5 · Notification Access","Allows Cadence to receive notification events. Cadence does not read or store notification text.",hasNotificationAccess(),"ENABLED",()->openNotificationSettings());'''
new='''        addPermissionStep("4 · Accessibility","Lets Cadence detect selected apps, supported short-form feeds and multi-window changes during Focus.",hasAccessibilityAccess(),"ENABLED",()->beginRestrictedPermissionSetup("accessibility"));
        addPermissionStep("5 · Notification Access","Allows Cadence to receive notification events. Cadence does not read or store notification text.",hasNotificationAccess(),"ENABLED",()->beginRestrictedPermissionSetup("notifications"));'''
if old not in s:
    raise SystemExit("Permission action anchors missing")
s=s.replace(old,new,1)

start=s.index("        if(Build.VERSION.SDK_INT>=33 && !hasAccessibilityAccess()) {",s.index("    private void renderPermissions()"))
end=s.index('        content.addView(backButton("Back to Blocks","blocks"));',start)
s=s[:start]+'''        if(Build.VERSION.SDK_INT>=33 && (!hasAccessibilityAccess() || !hasNotificationAccess())) {
            content.addView(note("If Android blocks Accessibility or Notification Access as a restricted setting, Cadence will first open its App info page. Tap ⋮ → Allow restricted settings → confirm. When you return, Cadence opens the requested permission screen automatically."),m(-1,-2,0,0,0,8));
        }
'''+s[end:]

start=s.index("        @Override protected void onResume()")
end=s.index("    @Override protected void onNewIntent",start)
s=s[:start]+'''        @Override protected void onResume() {
        super.onResume();
        if(content!=null)show(page);
        if(CadenceStore.sessionRunning(this)) restoreSelectedFocusSound();
        else CadenceFocusAudio.stop();
        String pending=getSharedPreferences("cadence_permission_flow",MODE_PRIVATE).getString("pending_target","");
        if(!pending.isEmpty()){
            getSharedPreferences("cadence_permission_flow",MODE_PRIVATE).edit().remove("pending_target").apply();
            if("accessibility".equals(pending))openAccessibilitySettings();
            else if("notifications".equals(pending))openNotificationSettings();
        }
    }

'''+s[end:]

needle='    private void openAccessibilitySettings(){try{startActivity(new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS));}catch(Exception e){startActivity(new Intent(Settings.ACTION_SETTINGS));}}'
helper='''    private void beginRestrictedPermissionSetup(String target){
        boolean granted="accessibility".equals(target)?hasAccessibilityAccess():hasNotificationAccess();
        if(granted){
            if("accessibility".equals(target))openAccessibilitySettings();
            else openNotificationSettings();
            return;
        }
        if(Build.VERSION.SDK_INT>=33){
            new android.app.AlertDialog.Builder(this)
                .setTitle("First allow Cadence in App info")
                .setMessage("Android may block this sensitive permission until Restricted settings are allowed.\\\\n\\\\n1. Open Cadence App info.\\\\n2. Tap the ⋮ menu in the top-right.\\\\n3. Choose Allow restricted settings and confirm.\\\\n4. Return to Cadence. The requested permission screen will open automatically.\\\\n\\\\nAndroid requires this one-time approval; Cadence cannot grant it itself.")
                .setNegativeButton("Cancel",null)
                .setPositiveButton("Open App info",(dialog,which)->{
                    getSharedPreferences("cadence_permission_flow",MODE_PRIVATE).edit().putString("pending_target",target).apply();
                    openCadenceAppInfo();
                }).show();
        }else if("accessibility".equals(target))openAccessibilitySettings();
        else openNotificationSettings();
    }
'''+needle
if needle not in s:
    raise SystemExit("Accessibility settings helper missing")
s=s.replace(needle,helper,1)
p.write_text(s)
