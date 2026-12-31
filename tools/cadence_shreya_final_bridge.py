from pathlib import Path
import sys

root = Path(sys.argv[1])
java = root / "app/src/main/java/com/jeedaily/v3/CadenceActivity.java"
source = java.read_text(encoding="utf-8")

def method_bounds(text, signature):
    start = text.find(signature)
    if start < 0:
        raise SystemExit("Missing Java method: " + signature)
    brace = text.find("{", start)
    depth = 0
    quoted = False
    escaped = False
    for i in range(brace, len(text)):
        ch = text[i]
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\\\":
                escaped = True
            elif ch == '"':
                quoted = False
            continue
        if ch == '"':
            quoted = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return start, i + 1
    raise SystemExit("Unbalanced Java method: " + signature)

# Route only the normal completion action from the final story chapter into the bridge.
start, end = method_bounds(source, "    private void renderShreyaStory()")
story = source[start:end]
old = 'CadenceUiSounds.play(this,"complete");show("focus");'
if story.count(old) != 1:
    raise SystemExit("Expected exactly one final-story completion action; found " + str(story.count(old)))
story = story.replace(old, 'CadenceUiSounds.play(this,"complete");showShreyaFinalBridge();', 1)
source = source[:start] + story + source[end:]

bridge = r"""
    // A short, dedicated hand-off from the completed onboarding story into the real app.
    private void showShreyaFinalBridge(){
        nav.setVisibility(View.GONE);
        content.removeAllViews();
        content.setPadding(0,0,0,0);

        FrameLayout stage = new FrameLayout(this);
        stage.setClipChildren(true);
        stage.setBackgroundColor(0xff08070d);

        ImageView sunrise = new ImageView(this);
        sunrise.setScaleType(ImageView.ScaleType.CENTER_CROP);
        int bgId = getResources().getIdentifier("cadence_scene_5","drawable",getPackageName());
        if(bgId != 0) sunrise.setImageResource(bgId);
        else sunrise.setBackgroundColor(0xff171323);
        stage.addView(sunrise,new FrameLayout.LayoutParams(-1,-1));

        View atmosphere = new View(this);
        atmosphere.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x2806040b,0x38080612,0x9c090711,0xf508070d}));
        stage.addView(atmosphere,new FrameLayout.LayoutParams(-1,-1));

        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.VERTICAL);
        header.setPadding(dp(22),dp(24),dp(22),0);
        header.addView(txt("CADENCE   /   A NEW CHAPTER",9,0xffe6d9f2,true));
        stage.addView(header,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));

        FrameLayout shreya = shreyaAvatarFrame("celebrate",280,320);
        FrameLayout.LayoutParams actorLp = new FrameLayout.LayoutParams(dp(280),dp(320),
            Gravity.CENTER_HORIZONTAL|Gravity.CENTER_VERTICAL);
        actorLp.topMargin = -dp(54);
        stage.addView(shreya,actorLp);
        shreya.setAlpha(0f);
        shreya.setScaleX(.82f);
        shreya.setScaleY(.82f);
        shreya.setTranslationY(dp(24));
        shreya.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f)
            .setStartDelay(220).setDuration(850)
            .setInterpolator(new android.view.animation.DecelerateInterpolator(1.2f)).start();

        LinearLayout message = new LinearLayout(this);
        message.setOrientation(LinearLayout.VERTICAL);
        message.setGravity(Gravity.CENTER);
        message.setPadding(dp(22),dp(20),dp(22),dp(16));
        android.graphics.drawable.GradientDrawable panel = new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0xe9221b2e,0xf00d0b14});
        panel.setCornerRadius(dp(24));
        panel.setStroke(dp(1),0x997f5ca8);
        message.setBackground(panel);
        message.setElevation(dp(12));

        TextView heading = txt("Your journey begins.",25,0xfffffaff,true);
        heading.setGravity(Gravity.CENTER);
        heading.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);
        message.addView(heading,m(-1,-2,0,0,0,9));

        TextView sub = txt("Small steps. Better days. A stronger you.",13,0xffd9cde5,false);
        sub.setGravity(Gravity.CENTER);
        sub.setTextAlignment(View.TEXT_ALIGNMENT_CENTER);
        sub.setLineSpacing(dp(2),1f);
        message.addView(sub,m(-1,-2,0,0,0,16));

        Button enter = button("Enter Cadence   ✦");
        enter.setOnClickListener(v->{
            android.content.SharedPreferences p=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
            p.edit().putBoolean("completed",true).putInt("step",17)
                .remove("story_step").remove("resume_step").apply();
            stopCinematicScore();
            CadenceUiSounds.play(this,"complete");
            show("focus");
        });
        message.addView(enter,m(-1,dp(50),0,0,0,0));

        FrameLayout.LayoutParams messageLp = new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM);
        messageLp.setMargins(dp(16),0,dp(16),dp(26));
        stage.addView(message,messageLp);
        message.setAlpha(0f);
        message.setTranslationY(dp(24));
        message.animate().alpha(1f).translationY(0f)
            .setStartDelay(480).setDuration(650)
            .setInterpolator(new android.view.animation.DecelerateInterpolator(1.15f)).start();

        content.addView(stage,m(-1,getResources().getDisplayMetrics().heightPixels,0,0,0,0));
    }

"""
anchor = "    private void toastOnboarding("
if source.count(anchor) != 1:
    raise SystemExit("Could not locate unique onboarding helper insertion point")
source = source.replace(anchor, bridge + anchor, 1)

if "showShreyaFinalBridge();" not in source or 'Your journey begins.' not in source or 'Enter Cadence' not in source:
    raise SystemExit("Final bridge validation failed")
java.write_text(source,encoding="utf-8")
print("PASS: final story completion now opens the Shreya journey bridge; the dashboard opens only after Enter Cadence.")
