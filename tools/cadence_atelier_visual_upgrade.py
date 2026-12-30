from pathlib import Path
import re

activity = Path("app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s = activity.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one match, found {count}")
    s = s.replace(old, new, 1)

# Replace the oversized dashboard gradient with a quieter, solid plum surface.
once(
'''hero.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
            new int[]{0xff49335d,0xff30243f,0xff211a2b}));''',
'''hero.setBackground(bg(0xff29242f,20));''',
"focus hero surface")

# Keep the schedule creation action distinct without a glossy gradient.
once(
'''create.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{0xff453254,0xff2b2238}));''',
'''create.setBackground(bg(0xff302a38,18));''',
"schedule create surface")

# Background choices become restrained colour studies, not symbolic/AI-looking artwork.
old='''android.graphics.drawable.GradientDrawable art=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{top[ix],bottom[ix]});
                art.setCornerRadius(dp(12));preview.setBackground(art);
                TextView symbol=txt(new String[]{"✦","≈","❋","☼","◌","✧"}[ix],29,0xfff2e6ff,true);
                symbol.setGravity(Gravity.CENTER);preview.addView(symbol,new android.widget.FrameLayout.LayoutParams(-1,-1));'''
new='''preview.setBackground(bg(bottom[ix],12));
                View colourMark=new View(this);
                colourMark.setBackground(bg(top[ix],3));
                android.widget.FrameLayout.LayoutParams markParams=new android.widget.FrameLayout.LayoutParams(dp(34),dp(3),Gravity.BOTTOM|Gravity.LEFT);
                markParams.setMargins(dp(12),0,0,dp(12));
                preview.addView(colourMark,markParams);'''
if old in s: once(old,new,"background swatches")

# Sound choices use quiet colour blocks and native playback state, not decorative glyph art.
old='''art.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{soundTop[ix],soundBottom[ix]}));
                TextView glyph=txt(glyphs[ix],27,0xfff3e7ff,true);glyph.setGravity(Gravity.CENTER);
                art.addView(glyph,new android.widget.FrameLayout.LayoutParams(-1,-1));'''
new='''art.setBackground(bg(soundBottom[ix],12));
                View tone=new View(this);
                tone.setBackground(bg(soundTop[ix],3));
                android.widget.FrameLayout.LayoutParams toneParams=new android.widget.FrameLayout.LayoutParams(dp(42),dp(3),Gravity.BOTTOM|Gravity.LEFT);
                toneParams.setMargins(dp(11),0,0,dp(11));
                art.addView(tone,toneParams);'''
if old in s: once(old,new,"sound swatches")

# Unify the main cards and selected states around charcoal/plum with lavender used sparingly.
palette = {
    "0xff49335d":"0xff29242f",
    "0xff30243f":"0xff24212a",
    "0xff211a2b":"0xff1d1b22",
    "0xff453254":"0xff302a38",
    "0xff2b2238":"0xff25212c",
    "0xff59406e":"0xff493c57",
    "0xff9b72c3":"0xffad94c7",
    "0xffc6a0ed":"0xffc0a9d8",
    "0xff3b2c4c":"0xff34303b",
    "0xff382b48":"0xff302b36",
    "0xff30263f":"0xff292630",
    "0xff292033":"0xff27232d",
    "0xff30243b":"0xff2b2731",
}
for old, new in palette.items():
    s = s.replace(old, new)

# Remove ornamental sparkle language while retaining useful native symbols and labels.
for old, new in {
    "✦":"•",
    "✧":"",
}.items():
    s = s.replace(old,new)

activity.write_text(s, encoding="utf-8")
print("Cadence Atelier visual pass applied: restrained surfaces, quiet colour swatches, and reduced decorative glyphs.")
