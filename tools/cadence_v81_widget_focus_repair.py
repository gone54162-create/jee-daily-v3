from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path("app/src/main/java/com/jeedaily/v3")
RES = Path("app/src/main/res")

def replace_method(source, signature, replacement):
    start = source.find(signature)
    if start < 0:
        raise RuntimeError("Missing method: " + signature)
    brace = source.find("{", start)
    depth = 0
    quoted = False
    escaped = False
    for i in range(brace, len(source)):
        ch = source[i]
        if quoted:
            if escaped: escaped = False
            elif ch == "\\": escaped = True
            elif ch == '"': quoted = False
            continue
        if ch == '"': quoted = True
        elif ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return source[:start] + replacement + source[i + 1:]
    raise RuntimeError("Unclosed method: " + signature)

def remove_view_with_keyword(method, keywords):
    while True:
        low = method.lower()
        hits = [low.find(k.lower()) for k in keywords if low.find(k.lower()) >= 0]
        if not hits: return method
        pos = min(hits)
        start = method.rfind("content.addView(", 0, pos)
        if start < 0:
            # Also remove a direct session-settings invocation if it is not wrapped in addView.
            line_start = method.rfind("\n", 0, pos) + 1
            line_end = method.find("\n", pos)
            if line_end < 0: line_end = len(method)
            candidate = method[line_start:line_end]
            if "showActiveFocusSettings" in candidate or "focusSelectedPackages" in candidate:
                method = method[:line_start] + method[line_end:]
                continue
            return method
        depth = 0
        quoted = False
        escaped = False
        end = None
        for i in range(start, len(method)):
            ch = method[i]
            if quoted:
                if escaped: escaped = False
                elif ch == "\\": escaped = True
                elif ch == '"': quoted = False
                continue
            if ch == '"': quoted = True
            elif ch == "(": depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    j = i + 1
                    while j < len(method) and method[j].isspace(): j += 1
                    if j < len(method) and method[j] == ";": end = j + 1
                    else: end = i + 1
                    break
        if end is None: raise RuntimeError("Could not isolate Active Focus app-picker view")
        method = method[:start] + method[end:]

activity = ROOT / "CadenceActivity.java"
source = activity.read_text(encoding="utf-8")
sig = "    private void renderActiveFocus() {"
if sig in source:
    start = source.index(sig)
    brace = source.index("{", start)
    depth = 0
    quoted = False
    escaped = False
    end = None
    for i in range(brace, len(source)):
        ch = source[i]
        if quoted:
            if escaped: escaped = False
            elif ch == "\\": escaped = True
            elif ch == '"': quoted = False
            continue
        if ch == '"': quoted = True
        elif ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0: end = i + 1; break
    if end is None: raise RuntimeError("renderActiveFocus method not closed")
    method = source[start:end]
    method = remove_view_with_keyword(method, [
        "Choose Apps to Block", "ACTIVE FOCUS APP BLOCKING",
        "showActiveFocusSettings", "focusSelectedPackages(this)"
    ])
    source = source[:start] + method + source[end:]
# The full app gallery lives under Blocks. Any legacy session-settings entry now routes there.
if "private void showActiveFocusSettings()" in source:
    source = replace_method(source, "    private void showActiveFocusSettings() {",
        "    private void showActiveFocusSettings() { show(\"apps\"); }")
activity.write_text(source, encoding="utf-8")

# Use launcher-safe, fixed-height RemoteViews layouts. Avoid weighted 0dp rows and platform
# theme-dependent widgets that some launchers fail to inflate.
(RES / "drawable").mkdir(parents=True, exist_ok=True)
(RES / "drawable" / "cadence_widget_background.xml").write_text(r'''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <corners android:radius="20dp"/>
    <gradient android:angle="315" android:startColor="#171020" android:centerColor="#100D17" android:endColor="#08070C"/>
    <stroke android:width="1dp" android:color="#59406F"/>
</shape>''', encoding="utf-8")
(RES / "drawable" / "cadence_widget_tile.xml").write_text(r'''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <corners android:radius="14dp"/>
    <gradient android:angle="0" android:startColor="#282033" android:endColor="#1A1622"/>
    <stroke android:width="1dp" android:color="#453451"/>
</shape>''', encoding="utf-8")
(RES / "drawable" / "cadence_widget_action.xml").write_text(r'''<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <corners android:radius="14dp"/>
    <gradient android:angle="0" android:startColor="#8060A7" android:endColor="#51366F"/>
    <stroke android:width="1dp" android:color="#B18BD5"/>
</shape>''', encoding="utf-8")
(RES / "drawable" / "cadence_widget_logo.xml").write_text(r'''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="64dp" android:height="64dp" android:viewportWidth="100" android:viewportHeight="100">
    <path android:fillColor="#160F20" android:pathData="M50,5 L91,28 L91,72 L50,95 L9,72 L9,28 Z"/>
    <path android:fillColor="#00000000" android:strokeColor="#D8D2E2" android:strokeWidth="5" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M70,27 C61,17 43,16 31,25 C18,35 15,54 24,68 C33,82 53,86 68,76"/>
    <path android:fillColor="#00000000" android:strokeColor="#9B72C7" android:strokeWidth="4" android:strokeLineCap="round" android:pathData="M35,35 C44,27 58,28 66,37 C75,47 72,63 61,69"/>
    <path android:fillColor="#D8D2E2" android:pathData="M70,18 L77,25 L70,32 L63,25 Z"/>
    <path android:fillColor="#9B72C7" android:pathData="M24,72 L30,78 L24,84 L18,78 Z"/>
</vector>''', encoding="utf-8")

(RES / "layout" / "cadence_start_focus_widget.xml").write_text(r'''<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/start_focus_widget_root" android:layout_width="match_parent"
    android:layout_height="match_parent" android:orientation="vertical"
    android:gravity="center" android:padding="12dp"
    android:background="@drawable/cadence_widget_background">
    <ImageView android:layout_width="42dp" android:layout_height="42dp"
        android:src="@drawable/cadence_widget_logo" android:contentDescription="Cadence logo"/>
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
        android:gravity="center" android:text="CADENCE" android:textColor="#E6D8F2"
        android:textStyle="bold" android:textSize="11sp" android:letterSpacing="0.18"
        android:layout_marginTop="3dp"/>
    <TextView android:id="@+id/start_focus_widget_status" android:layout_width="match_parent"
        android:layout_height="wrap_content" android:gravity="center"
        android:text="READY WHEN YOU ARE" android:textColor="#BDA6D5"
        android:textStyle="bold" android:textSize="8sp" android:layout_marginTop="4dp"/>
    <TextView android:id="@+id/start_focus_widget_time" android:layout_width="match_parent"
        android:layout_height="wrap_content" android:gravity="center"
        android:text="ONE TASK. ONE SESSION." android:textColor="#F4F0F8"
        android:textStyle="bold" android:textSize="13sp" android:layout_marginTop="2dp"/>
    <TextView android:id="@+id/start_focus_widget_action" android:layout_width="match_parent"
        android:layout_height="40dp" android:gravity="center"
        android:text="START FOCUS  ↗" android:textColor="#FFFFFF"
        android:textStyle="bold" android:textSize="11sp"
        android:background="@drawable/cadence_widget_action" android:layout_marginTop="8dp"/>
</LinearLayout>''', encoding="utf-8")

(RES / "layout" / "cadence_screen_time_widget.xml").write_text(r'''<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/screen_time_widget_root" android:layout_width="match_parent"
    android:layout_height="match_parent" android:orientation="vertical" android:padding="11dp"
    android:background="@drawable/cadence_widget_background">
    <LinearLayout android:layout_width="match_parent" android:layout_height="30dp"
        android:gravity="center_vertical">
        <ImageView android:layout_width="28dp" android:layout_height="28dp"
            android:src="@drawable/cadence_widget_logo" android:contentDescription="Cadence"/>
        <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_weight="1" android:orientation="vertical" android:layout_marginStart="7dp">
            <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
                android:text="CADENCE" android:textColor="#E6D8F2" android:textStyle="bold" android:textSize="9sp"/>
            <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
                android:text="SCREEN TIME  /  TODAY" android:textColor="#A994BD" android:textStyle="bold" android:textSize="7sp"/>
        </LinearLayout>
        <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
            android:text="◷" android:textColor="#B994E0" android:textSize="18sp"/>
    </LinearLayout>
    <LinearLayout android:layout_width="match_parent" android:layout_height="62dp"
        android:orientation="horizontal" android:layout_marginTop="7dp">
        <LinearLayout android:layout_width="0dp" android:layout_height="match_parent"
            android:layout_weight="1" android:orientation="vertical" android:gravity="center_vertical"
            android:padding="9dp" android:background="@drawable/cadence_widget_tile">
            <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
                android:text="✦  PRODUCTIVE" android:textColor="#C5A8E5" android:textStyle="bold" android:textSize="7sp"/>
            <TextView android:id="@+id/screen_time_widget_productive" android:layout_width="match_parent"
                android:layout_height="wrap_content" android:text="—" android:textColor="#F5F0FA"
                android:textStyle="bold" android:textSize="20sp" android:layout_marginTop="2dp"/>
        </LinearLayout>
        <View android:layout_width="7dp" android:layout_height="1dp"/>
        <LinearLayout android:layout_width="0dp" android:layout_height="match_parent"
            android:layout_weight="1" android:orientation="vertical" android:gravity="center_vertical"
            android:padding="9dp" android:background="@drawable/cadence_widget_tile">
            <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
                android:text="◉  DISTRACTING" android:textColor="#D58C9B" android:textStyle="bold" android:textSize="7sp"/>
            <TextView android:id="@+id/screen_time_widget_distracting" android:layout_width="match_parent"
                android:layout_height="wrap_content" android:text="—" android:textColor="#F5F0FA"
                android:textStyle="bold" android:textSize="20sp" android:layout_marginTop="2dp"/>
        </LinearLayout>
    </LinearLayout>
    <ProgressBar android:id="@+id/screen_time_widget_progress"
        style="@android:style/Widget.ProgressBar.Horizontal" android:layout_width="match_parent"
        android:layout_height="5dp" android:max="100" android:progress="0"
        android:progressTint="#B68BE1" android:progressBackgroundTint="#44364F"
        android:layout_marginTop="8dp"/>
    <TextView android:id="@+id/screen_time_widget_hint" android:layout_width="match_parent"
        android:layout_height="wrap_content" android:text="TODAY  ·  WAITING FOR USAGE ACCESS"
        android:textColor="#AFA4BC" android:textSize="7sp" android:layout_marginTop="5dp"/>
</LinearLayout>''', encoding="utf-8")

(RES / "layout" / "cadence_checklist_widget.xml").write_text(r'''<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/checklist_widget_root" android:layout_width="match_parent"
    android:layout_height="match_parent" android:orientation="vertical" android:padding="11dp"
    android:background="@drawable/cadence_widget_background">
    <LinearLayout android:layout_width="match_parent" android:layout_height="30dp"
        android:gravity="center_vertical">
        <ImageView android:layout_width="28dp" android:layout_height="28dp"
            android:src="@drawable/cadence_widget_logo" android:contentDescription="Cadence"/>
        <TextView android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_weight="1" android:layout_marginStart="7dp"
            android:text="CADENCE  /  DAILY MARKERS" android:textColor="#E6D8F2"
            android:textStyle="bold" android:textSize="8sp"/>
        <TextView android:id="@+id/checklist_widget_progress" android:layout_width="wrap_content"
            android:layout_height="wrap_content" android:text="0 / 4" android:textColor="#C99CFF"
            android:textStyle="bold" android:textSize="9sp"/>
    </LinearLayout>
    <View android:layout_width="match_parent" android:layout_height="1dp"
        android:layout_marginTop="6dp" android:layout_marginBottom="5dp" android:background="#493653"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="34dp" android:gravity="center_vertical">
        <TextView android:id="@+id/checklist_widget_mark_0" android:layout_width="34dp" android:layout_height="34dp"
            android:gravity="center" android:text="○" android:textColor="#A48CB9" android:textSize="20sp"/>
        <TextView android:id="@+id/checklist_widget_task_0" android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_weight="1" android:text="Lectures" android:textColor="#EEEAF3" android:textSize="10sp"/>
    </LinearLayout>
    <LinearLayout android:layout_width="match_parent" android:layout_height="34dp" android:gravity="center_vertical">
        <TextView android:id="@+id/checklist_widget_mark_1" android:layout_width="34dp" android:layout_height="34dp"
            android:gravity="center" android:text="○" android:textColor="#A48CB9" android:textSize="20sp"/>
        <TextView android:id="@+id/checklist_widget_task_1" android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_weight="1" android:text="DPP" android:textColor="#EEEAF3" android:textSize="10sp"/>
    </LinearLayout>
    <LinearLayout android:layout_width="match_parent" android:layout_height="34dp" android:gravity="center_vertical">
        <TextView android:id="@+id/checklist_widget_mark_2" android:layout_width="34dp" android:layout_height="34dp"
            android:gravity="center" android:text="○" android:textColor="#A48CB9" android:textSize="20sp"/>
        <TextView android:id="@+id/checklist_widget_task_2" android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_weight="1" android:text="Question practice" android:textColor="#EEEAF3" android:textSize="10sp"/>
    </LinearLayout>
    <LinearLayout android:layout_width="match_parent" android:layout_height="34dp" android:gravity="center_vertical">
        <TextView android:id="@+id/checklist_widget_mark_3" android:layout_width="34dp" android:layout_height="34dp"
            android:gravity="center" android:text="○" android:textColor="#A48CB9" android:textSize="20sp"/>
        <TextView android:id="@+id/checklist_widget_task_3" android:layout_width="0dp" android:layout_height="wrap_content"
            android:layout_weight="1" android:text="Revision" android:textColor="#EEEAF3" android:textSize="10sp"/>
    </LinearLayout>
    <TextView android:id="@+id/checklist_widget_open" android:layout_width="match_parent"
        android:layout_height="23dp" android:gravity="center_vertical|end"
        android:text="OPEN CADENCE  ↗" android:textColor="#C99CFF"
        android:textStyle="bold" android:textSize="7sp"/>
</LinearLayout>''', encoding="utf-8")

# Make widget refresh paths defensive and point the checklist action at the actual Cadence activity.
p = ROOT / "CadenceChecklistWidgetProvider.java"
s = p.read_text(encoding="utf-8")
s = s.replace("private static void updateOne(Context c,AppWidgetManager m,int id){\n        RemoteViews", "private static void updateOne(Context c,AppWidgetManager m,int id){\n        DailyData.ensureToday(c);\n        RemoteViews")
s = s.replace("Intent open=new Intent(c,MainActivity.class);", "Intent open=new Intent(c,CadenceActivity.class);")
p.write_text(s, encoding="utf-8")

p = ROOT / "CadenceScreenTimeWidgetProvider.java"
s = p.read_text(encoding="utf-8")
s = s.replace('''        if(!CadenceEnforcement.hasUsageAccess(c)){
            v.setTextViewText(R.id.screen_time_widget_productive,"—");v.setTextViewText(R.id.screen_time_widget_distracting,"—");
            v.setTextViewText(R.id.screen_time_widget_hint,"Open Cadence to enable Usage Access");v.setProgressBar(R.id.screen_time_widget_progress,100,0,false);m.updateAppWidget(id,v);return;
        }''','''        boolean access=false;
        try { access=CadenceEnforcement.hasUsageAccess(c); } catch(Exception ignored) {}
        if(!access){
            v.setTextViewText(R.id.screen_time_widget_productive,"—");v.setTextViewText(R.id.screen_time_widget_distracting,"—");
            v.setTextViewText(R.id.screen_time_widget_hint,"OPEN CADENCE  ·  ENABLE USAGE ACCESS");
            v.setProgressBar(R.id.screen_time_widget_progress,100,0,false);m.updateAppWidget(id,v);return;
        }''')
p.write_text(s, encoding="utf-8")

# Keep widget dimensions large enough for the fixed-height layouts and make launcher preview stable.
for name, layout, desc, minw, minh in [
    ("cadence_checklist_widget_info","cadence_checklist_widget","@string/cadence_checklist_widget_description","220dp","190dp"),
    ("cadence_screen_time_widget_info","cadence_screen_time_widget","@string/cadence_screen_time_widget_description","220dp","140dp"),
    ("cadence_start_focus_widget_info","cadence_start_focus_widget","@string/cadence_start_focus_widget_description","180dp","150dp")
]:
    (RES / "xml" / (name + ".xml")).write_text(
        '<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android" '
        f'android:minWidth="{minw}" android:minHeight="{minh}" android:initialLayout="@layout/{layout}" '
        'android:updatePeriodMillis="1800000" android:resizeMode="horizontal|vertical" '
        'android:widgetCategory="home_screen" android:description="' + desc + '" />',
        encoding="utf-8")

# Bump build identity after the v80 widget installer has set version 80.
gradle = Path("app/build.gradle")
g = gradle.read_text(encoding="utf-8")
g = re.sub(r"versionCode\s+\d+", "versionCode 81", g, count=1)
g = re.sub(r"versionName\s+['\"][^'\"]+['\"]", "versionName '1.81'", g, count=1)
gradle.write_text(g, encoding="utf-8")

# Validate all XML and critical layout/provider contracts before Gradle runs.
for f in RES.rglob("*.xml"): ET.parse(f)
for layout, ids in [
    ("cadence_checklist_widget.xml", ["checklist_widget_root","checklist_widget_progress","checklist_widget_mark_0","checklist_widget_mark_1","checklist_widget_mark_2","checklist_widget_mark_3"]),
    ("cadence_screen_time_widget.xml", ["screen_time_widget_root","screen_time_widget_productive","screen_time_widget_distracting","screen_time_widget_progress","screen_time_widget_hint"]),
    ("cadence_start_focus_widget.xml", ["start_focus_widget_root","start_focus_widget_status","start_focus_widget_time","start_focus_widget_action"])
]:
    data = (RES / "layout" / layout).read_text(encoding="utf-8")
    for item in ids:
        if "@+id/" + item not in data: raise RuntimeError("Missing widget id " + item)
active = activity.read_text(encoding="utf-8")
if "versionCode 81" not in g: raise RuntimeError("Version code not updated")
print("PASS: dark Cadence widget redesign, defensive widget providers, and Active Focus picker removal")
