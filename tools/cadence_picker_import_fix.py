from pathlib import Path
p=Path('app/src/main/java/com/jeedaily/v3/CadenceActivity.java')
s=p.read_text()
if 'import android.widget.FrameLayout;' not in s:
    anchor='import android.widget.EditText;'
    if anchor not in s: raise SystemExit('Activity import anchor missing')
    s=s.replace(anchor,anchor+'\nimport android.widget.FrameLayout;',1)
p.write_text(s)
print('FrameLayout import verified for custom app selector.')
