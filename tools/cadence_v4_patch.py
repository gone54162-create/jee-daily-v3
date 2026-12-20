from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(".")
PKG = ROOT / "app/src/main/java/com/jeedaily/v3"
PKG.mkdir(parents=True, exist_ok=True)
ANDROID = "{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android", ANDROID[1:-1])

(PKG / "CadenceStore.java").write_text(r'''package com.jeedaily.v3;

import android.content.Context;
import android.content.SharedPreferences;

final class CadenceStore {
    private static final String PREFS = "cadence_v4";
    private CadenceStore() {}
    private static SharedPreferences p(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }
    static int limitMinutes(Context c) { return p(c).getInt("youtube_limit_minutes", 240); }
    static void setLimitMinutes(Context c, int value) {
        p(c).edit().putInt("youtube_limit_minutes", Math.max(1, Math.min(value, 1440))).apply();
    }
    static long focusEnd(Context c) { return p(c).getLong("focus_end", 0L); }
    static void startFocus(Context c, int minutes) {
        p(c).edit().putLong("focus_end", System.currentTimeMillis() + minutes * 60_000L)
            .putInt("focus_duration", minutes).apply();
    }
    static void stopFocus(Context c) { p(c).edit().remove("focus_end").apply(); }
    static boolean focusActive(Context c) { return focusEnd(c) > System.currentTimeMillis(); }
}
''', encoding="utf-8")

(PKG / "CadenceActivity.java").write_text(r'''package com.jeedaily.v3;

import android.app.Activity;
import android.app.AppOpsManager;
import android.app.usage.UsageStats;
import android.app.usage.UsageStatsManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.Calendar;
import java.util.Map;

public class CadenceActivity extends Activity {
    private static final int BG = Color.rgb(8, 9, 13);
    private static final int PANEL = Color.rgb(19, 21, 29);
    private static final int WHITE = Color.rgb(241, 243, 248);
    private static final int MUTED = Color.rgb(145, 151, 166);
    private static final int ACCENT = Color.rgb(166, 139, 255);
    private static final String YOUTUBE = "com.google.android.youtube";
    private final Handler handler = new Handler();
    private LinearLayout root;
    private TextView statusText;
    private Runnable ticker;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        renderHome();
    }

    @Override protected void onResume() {
        super.onResume();
        if (root != null) renderHome();
    }

    @Override protected void onDestroy() {
        super.onDestroy();
        if (ticker != null) handler.removeCallbacks(ticker);
    }

    private void base(String title, String subtitle) {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(BG);
        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(20), dp(24), dp(20), dp(28));
        scroll.addView(root);
        setContentView(scroll);
        TextView brand = label("CADENCE", 11, ACCENT, true);
        root.addView(brand, lp(-1, -2, 0, 0, 0, 12));
        root.addView(label(title, 29, WHITE, true), lp(-1, -2, 0, 0, 0, 5));
        root.addView(label(subtitle, 13, MUTED, false), lp(-1, -2, 0, 0, 0, 22));
    }

    private void renderHome() {
        base("Own your attention.", "A quieter system for deliberate work.");
        card("TODAY");
        LinearLayout summary = verticalCard();
        summary.addView(label("YOUTUBE USAGE", 10, MUTED, true));
        summary.addView(label(formatMinutes(todayYoutubeMinutes()) + " / " +
                CadenceStore.limitMinutes(this) + " min", 25, WHITE, true),
                lp(-1, -2, 0, 8, 0, 4));
        summary.addView(label("Daily allowance configured · monitoring depends on Usage Access.",
                11, MUTED, false));
        root.addView(summary, lp(-1, -2, 0, 0, 0, 12));

        LinearLayout focus = verticalCard();
        focus.addView(label("FOCUS SESSION", 10, MUTED, true));
        statusText = label(focusStatus(), 23, WHITE, true);
        focus.addView(statusText, lp(-1, -2, 0, 8, 0, 5));
        focus.addView(label("Sessions are currently timer-based; app blocking is a separate enforcement phase.",
                11, MUTED, false));
        Button focusButton = actionButton(CadenceStore.focusActive(this) ? "End session" : "Start 25-minute focus");
        focusButton.setOnClickListener(v -> {
            if (CadenceStore.focusActive(this)) CadenceStore.stopFocus(this);
            else CadenceStore.startFocus(this, 25);
            renderHome();
        });
        focus.addView(focusButton, lp(-1, dp(46), 0, 14, 0, 0));
        root.addView(focus, lp(-1, -2, 0, 0, 0, 12));

        root.addView(navButton("App limits", "Configure a daily YouTube allowance", this::renderLimits),
                lp(-1, -2, 0, 0, 0, 9));
        root.addView(navButton("Permissions", "Check the access this app needs", this::renderPermissions),
                lp(-1, -2, 0, 0, 0, 9));
        root.addView(navButton("Insights", "Usage totals and consistency", this::renderInsights),
                lp(-1, -2, 0, 0, 0, 9));
        root.addView(label("CADENCE · PRIVATE BY DESIGN", 9, MUTED, true),
                lp(-1, -2, 0, 0, 0, 18));
        startTicker();
    }

    private void card(String ignored) { }

    private void renderLimits() {
        base("App limits", "Set a daily allowance. Enforcement will only be shown as active when its required service is implemented and enabled.");
        LinearLayout box = verticalCard();
        box.addView(label("YOUTUBE DAILY ALLOWANCE", 10, MUTED, true));
        EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setTextColor(WHITE);
        input.setHintTextColor(MUTED);
        input.setHint("Minutes per day");
        input.setInputType(2);
        input.setText(String.valueOf(CadenceStore.limitMinutes(this)));
        input.setTextSize(22);
        box.addView(input, lp(-1, dp(58), 0, 8, 0, 10));
        box.addView(label("Current usage today: " + formatMinutes(todayYoutubeMinutes()),
                12, MUTED, false));
        Button save = actionButton("Save allowance");
        save.setOnClickListener(v -> {
            try {
                int value = Integer.parseInt(input.getText().toString().trim());
                if (value < 1 || value > 1440) throw new NumberFormatException();
                CadenceStore.setLimitMinutes(this, value);
                ((InputMethodManager)getSystemService(INPUT_METHOD_SERVICE))
                    .hideSoftInputFromWindow(input.getWindowToken(), 0);
                renderLimits();
            } catch (NumberFormatException ex) {
                input.setError("Enter a value from 1 to 1440 minutes");
            }
        });
        box.addView(save, lp(-1, dp(46), 0, 14, 0, 0));
        root.addView(box, lp(-1, -2, 0, 0, 0, 14));
        root.addView(note("This phase stores your limit and reads usage when Usage Access is granted. It does not yet block YouTube. We will not label a configured limit as enforced."),
                lp(-1, -2, 0, 0, 0, 14));
        root.addView(actionButton("Back to dashboard"), lp(-1, dp(46), 0, 0, 0, 0));
        root.getChildAt(root.getChildCount()-1).setOnClickListener(v -> renderHome());
    }

    private void renderPermissions() {
        base("Permission health", "Access is requested only when a feature needs it.");
        boolean usage = hasUsageAccess();
        LinearLayout box = verticalCard();
        box.addView(permissionRow("Usage access", usage,
                "Reads app usage totals so daily limits can be measured."));
        Button settings = actionButton(usage ? "Open usage access settings" : "Grant usage access");
        settings.setOnClickListener(v -> {
            try { startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS)); }
            catch (Exception e) { startActivity(new Intent(Settings.ACTION_SETTINGS)); }
        });
        box.addView(settings, lp(-1, dp(46), 0, 14, 0, 0));
        root.addView(box, lp(-1, -2, 0, 0, 0, 14));
        root.addView(note("Accessibility access is not requested in this build because the enforcement service is not yet included. When it is added, Cadence will explain the exact purpose before opening Settings."),
                lp(-1, -2, 0, 0, 0, 14));
        Button back = actionButton("Back to dashboard");
        back.setOnClickListener(v -> renderHome());
        root.addView(back, lp(-1, dp(46), 0, 0, 0, 0));
    }

    private void renderInsights() {
        base("Usage insights", "A simple, local snapshot. More detailed history comes later.");
        LinearLayout box = verticalCard();
        box.addView(label("YOUTUBE · TODAY", 10, MUTED, true));
        box.addView(label(formatMinutes(todayYoutubeMinutes()), 28, WHITE, true),
                lp(-1, -2, 0, 8, 0, 4));
        box.addView(label("Configured daily allowance: " + CadenceStore.limitMinutes(this) + " min",
                12, MUTED, false));
        root.addView(box, lp(-1, -2, 0, 0, 0, 14));
        Button back = actionButton("Back to dashboard");
        back.setOnClickListener(v -> renderHome());
        root.addView(back, lp(-1, dp(46), 0, 0, 0, 0));
    }

    private View navButton(String title, String detail, Runnable action) {
        LinearLayout row = verticalCard();
        row.addView(label(title, 16, WHITE, true));
        row.addView(label(detail, 11, MUTED, false), lp(-1, -2, 0, 5, 0, 0));
        row.setOnClickListener(v -> action.run());
        return row;
    }

    private View permissionRow(String title, boolean ready, String detail) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.VERTICAL);
        row.addView(label(title + " · " + (ready ? "READY" : "NEEDS SETUP"),
                14, ready ? ACCENT : WHITE, true));
        row.addView(label(detail, 11, MUTED, false), lp(-1, -2, 0, 5, 0, 0));
        return row;
    }

    private TextView note(String value) {
        TextView t = label(value, 12, MUTED, false);
        t.setPadding(dp(14), dp(14), dp(14), dp(14));
        t.setBackground(background(PANEL, 14));
        return t;
    }

    private LinearLayout verticalCard() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(16), dp(16), dp(16), dp(16));
        box.setBackground(background(PANEL, 16));
        return box;
    }

    private Button actionButton(String text) {
        Button b = new Button(this);
        b.setText(text);
        b.setTextColor(Color.rgb(15, 13, 22));
        b.setTextSize(13);
        b.setAllCaps(false);
        b.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        b.setBackground(background(ACCENT, 13));
        return b;
    }

    private TextView label(String text, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(text);
        t.setTextSize(size);
        t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private GradientDrawable background(int color, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radius));
        return d;
    }

    private LinearLayout.LayoutParams lp(int w, int h, int l, int top, int r, int bottom) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(w, h);
        p.setMargins(dp(l), dp(top), dp(r), dp(bottom));
        return p;
    }

    private int dp(float v) {
        return (int)(v * getResources().getDisplayMetrics().density + 0.5f);
    }

    private boolean hasUsageAccess() {
        try {
            AppOpsManager ops = (AppOpsManager)getSystemService(Context.APP_OPS_SERVICE);
            int mode;
            if (Build.VERSION.SDK_INT >= 29)
                mode = ops.unsafeCheckOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,
                        android.os.Process.myUid(), getPackageName());
            else
                mode = ops.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS,
                        android.os.Process.myUid(), getPackageName());
            return mode == AppOpsManager.MODE_ALLOWED;
        } catch (Exception e) { return false; }
    }

    private long todayYoutubeMinutes() {
        if (!hasUsageAccess()) return 0L;
        try {
            Calendar c = Calendar.getInstance();
            c.set(Calendar.HOUR_OF_DAY, 0);
            c.set(Calendar.MINUTE, 0);
            c.set(Calendar.SECOND, 0);
            c.set(Calendar.MILLISECOND, 0);
            UsageStatsManager manager = (UsageStatsManager)getSystemService(USAGE_STATS_SERVICE);
            Map<String, UsageStats> stats = manager.queryAndAggregateUsageStats(
                    c.getTimeInMillis(), System.currentTimeMillis());
            UsageStats youtube = stats.get(YOUTUBE);
            return youtube == null ? 0L : youtube.getTotalTimeInForeground() / 60000L;
        } catch (Exception e) { return 0L; }
    }

    private String formatMinutes(long minutes) {
        return minutes >= 60 ? (minutes / 60) + "h " + (minutes % 60) + "m" : minutes + "m";
    }

    private String focusStatus() {
        long remaining = CadenceStore.focusEnd(this) - System.currentTimeMillis();
        if (remaining <= 0) return "Ready when you are.";
        long minutes = (remaining + 59999L) / 60000L;
        return minutes + " min remaining";
    }

    private void startTicker() {
        if (ticker != null) handler.removeCallbacks(ticker);
        ticker = new Runnable() {
            @Override public void run() {
                if (statusText != null && CadenceStore.focusActive(CadenceActivity.this)) {
                    statusText.setText(focusStatus());
                    handler.postDelayed(this, 15000L);
                } else if (statusText != null) statusText.setText("Ready when you are.");
            }
        };
        handler.post(ticker);
    }
}
''', encoding="utf-8")

manifest = ROOT / "app/src/main/AndroidManifest.xml"
tree = ET.parse(manifest)
root = tree.getroot()
app = root.find("application")
if app is None:
    raise SystemExit("AndroidManifest.xml has no application element")

# Usage access is a special app-op, not a runtime permission dialog.
if not any(x.get(ANDROID + "name") == "android.permission.PACKAGE_USAGE_STATS"
           for x in root.findall("uses-permission")):
    ET.SubElement(root, "uses-permission", {ANDROID + "name": "android.permission.PACKAGE_USAGE_STATS"})

app.set(ANDROID + "label", "Cadence")
launcher = None
for activity in app.findall("activity"):
    for filt in list(activity.findall("intent-filter")):
        actions = [x.get(ANDROID + "name") for x in filt.findall("action")]
        cats = [x.get(ANDROID + "name") for x in filt.findall("category")]
        if "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in cats:
            launcher = activity
            activity.remove(filt)
            break

if launcher is None:
    raise SystemExit("Could not find existing launcher activity in manifest")
launcher.set(ANDROID + "exported", "false")

new = ET.SubElement(app, "activity", {
    ANDROID + "name": ".CadenceActivity",
    ANDROID + "exported": "true",
    ANDROID + "label": "Cadence",
    ANDROID + "configChanges": "orientation|screenSize|keyboardHidden"
})
filt = ET.SubElement(new, "intent-filter")
ET.SubElement(filt, "action", {ANDROID + "name": "android.intent.action.MAIN"})
ET.SubElement(filt, "category", {ANDROID + "name": "android.intent.category.LAUNCHER"})

tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Cadence V4 shell and contextual Usage Access setup applied.")
