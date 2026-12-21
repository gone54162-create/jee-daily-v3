from pathlib import Path
import re

manifest = Path("app/src/main/AndroidManifest.xml")

# Edit the manifest structurally so attribute order, whitespace, and extra XML
# attributes cannot cause a sensitive permission to survive cleanup.
import xml.etree.ElementTree as ET
ANDROID = "{http://schemas.android.com/apk/res/android}"
tree = ET.parse(manifest)
root = tree.getroot()
for parent in root.iter():
    for child in list(parent):
        name = child.attrib.get(ANDROID + "name", "")
        if child.tag in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m"):
            if name in (
                "android.permission.QUERY_ALL_PACKAGES",
                "android.permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS",
            ):
                parent.remove(child)
        elif child.tag == "service" and name.endswith(".CadenceNotificationListener"):
            parent.remove(child)
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
tree.write(manifest, encoding="utf-8", xml_declaration=True)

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

# Verify the actual XML declarations, not incidental text or formatting.
root = ET.parse(manifest).getroot()
permissions = {
    node.attrib.get(ANDROID + "name", "")
    for node in root.iter()
    if node.tag in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m")
}
services = {
    node.attrib.get(ANDROID + "name", "")
    for node in root.iter()
    if node.tag == "service"
}
for forbidden in (
    "android.permission.QUERY_ALL_PACKAGES",
    "android.permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS",
):
    if forbidden in permissions:
        raise SystemExit("Unnecessary sensitive capability remains in manifest: " + forbidden)
if any(name.endswith(".CadenceNotificationListener") for name in services):
    raise SystemExit("Notification listener service remains in manifest")
for required in ("android.permission.PACKAGE_USAGE_STATS", "android.permission.SYSTEM_ALERT_WINDOW"):
    if required not in permissions:
        raise SystemExit("Core capability unexpectedly missing: " + required)
if not any(name.endswith(".CadenceAccessibilityService") for name in services):
    raise SystemExit("Core accessibility service unexpectedly missing")
if not any(node.attrib.get(ANDROID + "name", "").endswith(".CadenceDeviceAdminReceiver")
           for node in root.iter() if node.tag == "receiver"):
    raise SystemExit("Core device-admin receiver unexpectedly missing")
if "Notification Access" in activity.read_text():
    raise SystemExit("Notification access is still shown in permission setup")
print("Privacy manifest repair verified")
