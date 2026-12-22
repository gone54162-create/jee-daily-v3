from pathlib import Path
import xml.etree.ElementTree as ET
import re

manifest = Path("app/src/main/AndroidManifest.xml")
activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
gradle = Path("app/build.gradle")

ANDROID = "{http://schemas.android.com/apk/res/android}"
tree = ET.parse(manifest)
root = tree.getroot()

# SYSTEM_ALERT_WINDOW is redundant: Cadence's in-app blocking panel is an
# Accessibility overlay (TYPE_ACCESSIBILITY_OVERLAY), not TYPE_APPLICATION_OVERLAY.
# The Device Admin receiver only powered an uninstall-warning toggle; it did not
# provide a real uninstall lock because this app is not provisioned as Device Owner.
for parent in root.iter():
    for child in list(parent):
        name = child.attrib.get(ANDROID + "name", "")
        if child.tag in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m"):
            if name == "android.permission.SYSTEM_ALERT_WINDOW":
                parent.remove(child)
        elif child.tag == "receiver" and name.endswith(".CadenceDeviceAdminReceiver"):
            parent.remove(child)

# Deduplicate the launcher package-visibility query while preserving its narrow scope.
for queries in [n for n in list(root) if n.tag == "queries"]:
    seen = set()
    for child in list(queries):
        signature = ET.tostring(child, encoding="unicode")
        if signature in seen:
            queries.remove(child)
        else:
            seen.add(signature)

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
tree.write(manifest, encoding="utf-8", xml_declaration=True)

s = activity.read_text(encoding="utf-8")

# Remove the misleading draw-over-other-apps step. Cadence uses the accessibility
# overlay API and should not request general-purpose overlay authority.
old = '        addPermissionStep("2 · Display over other apps","Allows Cadence to show its blocking screen above a selected app when Android permits it.",hasOverlayPermission(),"ALLOWED",()->openOverlaySettings());\n'
if old not in s:
    raise SystemExit("Expected overlay permission card was not found")
s = s.replace(old, "", 1)
s = s.replace('        addPermissionStep("3 · Accessibility"', '        addPermissionStep("2 · Accessibility"', 1)

# Remove dead overlay permission helpers so the app cannot launch the overlay settings page.
start = s.find('    private boolean hasOverlayPermission(){')
if start < 0:
    raise SystemExit("Overlay permission helper was not found")
end = s.find('    private boolean hasNotificationAccess(){', start)
if end < 0:
    raise SystemExit("Overlay helper end anchor was not found")
s = s[:start] + s[end:]

# Remove optional Device Admin anti-deactivation tile. It was not a true uninstall
# protection feature and added an unnecessary privileged component.
old = '        addAdvancedProtectionTile("Protect Cadence from uninstallation","Not supported by standard app permissions; Android keeps control of app removal.","advanced_protect_uninstall",false);\n'
if old not in s:
    raise SystemExit("Device Admin tile anchor was not found")
s = s.replace(old, "", 1)
s = s.replace('Optional Device Admin adds a warning before deactivation, but only Device Owner can hard-block uninstall.',
              'Android remains in control of app removal and system restrictions.', 1)
s = s.replace('Five guided permission steps and live status checks',
              'Two essential access steps and live status checks', 1)

activity.write_text(s, encoding="utf-8")

# Bump the package version for the next installable test build.
g = gradle.read_text(encoding="utf-8")
g, n1 = re.subn(r'versionCode\\s+33', 'versionCode 34', g, count=1)
g, n2 = re.subn(r"versionName\\s+'1\\.32'", "versionName '1.33'", g, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("Could not safely advance the expected Cadence package version")
gradle.write_text(g, encoding="utf-8")

# Structural verification of the final merged-manifest input and UI.
root = ET.parse(manifest).getroot()
permissions = {
    n.attrib.get(ANDROID + "name", "")
    for n in root.iter()
    if n.tag in ("uses-permission", "uses-permission-sdk-23", "uses-permission-sdk-m")
}
receivers = {
    n.attrib.get(ANDROID + "name", "")
    for n in root.iter() if n.tag == "receiver"
}
services = {
    n.attrib.get(ANDROID + "name", "")
    for n in root.iter() if n.tag == "service"
}
if "android.permission.SYSTEM_ALERT_WINDOW" in permissions:
    raise SystemExit("SYSTEM_ALERT_WINDOW still declared")
if any(x.endswith(".CadenceDeviceAdminReceiver") for x in receivers):
    raise SystemExit("Device Admin receiver still registered")
if not any(x.endswith(".CadenceAccessibilityService") for x in services):
    raise SystemExit("Core app-blocking Accessibility service was removed")
if "Display over other apps" in activity.read_text(encoding="utf-8"):
    raise SystemExit("Redundant overlay permission step remains")
if 'addAdvancedProtectionTile("Protect Cadence from uninstallation"' in activity.read_text(encoding="utf-8"):
    raise SystemExit("Device Admin UI remains")
if "android.permission.PACKAGE_USAGE_STATS" not in permissions:
    raise SystemExit("Core usage access declaration unexpectedly missing")
print("Cadence privilege-surface repair verified")
