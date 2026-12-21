from pathlib import Path
import re

manifest = Path("app/src/main/AndroidManifest.xml")
m = manifest.read_text()

# Keep the narrow launcher-intent query used by the app picker, not broad package visibility.
m = re.sub(r'\\s*<uses-permission android:name="android.permission.QUERY_ALL_PACKAGES"\\s*/>', '', m)
m = re.sub(r'\\s*<uses-permission android:name="android.permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS"\\s*/>', '', m)
m = re.sub(r'\\s*<service android:name="\\.CadenceNotificationListener".*?</service>', '', m, flags=re.S)
manifest.write_text(m)

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = activity.read_text()
old = '        addPermissionStep("5 · Notification Access","Allows Cadence to receive notification events. Cadence does not read or store notification text.",hasNotificationAccess(),"ENABLED",()->beginRestrictedPermissionSetup("notifications"));\n'
if old not in s:
    raise SystemExit("Notification access permission card anchor missing")
s = s.replace(old, "", 1)
s = s.replace('if(Build.VERSION.SDK_INT>=33 && (!hasAccessibilityAccess() || !hasNotificationAccess())) {',
              'if(Build.VERSION.SDK_INT>=33 && !hasAccessibilityAccess()) {', 1)
s = s.replace('If Android blocks Accessibility or Notification Access as a restricted setting, Cadence will first open its App info page.',
              'If Android blocks Accessibility as a restricted setting, Cadence will first open its App info page.', 1)
s = s.replace('Enable the five access steps Cadence uses for monitoring and blocking.',
              'Enable the access steps Cadence needs for app monitoring and blocking.', 1)
# Remove the battery-exemption card: Cadence must work without asking for exemption from Android battery safeguards.
old = '        addPermissionStep("2 · Background operation","Requests Android\'s battery-optimisation exemption using an in-app system consent prompt, helping Cadence stay active during Focus.",hasBackgroundPermission(),"ALLOWED",()->requestBackgroundPermission());\n'
if old not in s:
    raise SystemExit("Battery exemption permission card anchor missing")
s = s.replace(old, "", 1)
s = s.replace('        addPermissionStep("3 · Display over other apps"', '        addPermissionStep("2 · Display over other apps"', 1)
s = s.replace('        addPermissionStep("4 · Accessibility"', '        addPermissionStep("3 · Accessibility"', 1)
s = s.replace('        content.addView(note("Return to this page after granting access. Cadence re-checks every status on resume. Background exemption improves reliability but cannot override every manufacturer battery or auto-start rule."),m(-1,-2,0,8,0,8));',
              '        content.addView(note("Return to this page after granting access. Cadence re-checks every status on resume. Android or your phone manufacturer may still limit background activity."),m(-1,-2,0,8,0,8));', 1)
activity.write_text(s)

# Verify the reduced manifest surface and preserve essential app-blocking services.
m = manifest.read_text()
for forbidden in ("QUERY_ALL_PACKAGES", "REQUEST_IGNORE_BATTERY_OPTIMIZATIONS", "CadenceNotificationListener"):
    if forbidden in m:
        raise SystemExit("Unnecessary sensitive capability remains in manifest: " + forbidden)
for required in ("PACKAGE_USAGE_STATS", "SYSTEM_ALERT_WINDOW", "CadenceAccessibilityService", "CadenceDeviceAdminReceiver"):
    if required not in m:
        raise SystemExit("Core capability unexpectedly missing: " + required)
if "Notification Access" in activity.read_text():
    raise SystemExit("Notification access is still shown in permission setup")
print("Privacy manifest repair verified")
