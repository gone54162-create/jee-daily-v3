from pathlib import Path
import re

ROOT=Path("app/src/main")
changed=[]
# Change only user-facing display strings; keep internal shreya_* identifiers and stored preference keys stable.
for base in (ROOT/"java", ROOT/"res"):
    if not base.exists(): continue
    for p in base.rglob("*"):
        if not p.is_file() or p.suffix not in {".java",".xml"}: continue
        try: old=p.read_text()
        except UnicodeDecodeError: continue
        new=old.replace("Shreya","Cadenza").replace("SHREYA","CADENZA")
        if new!=old:
            p.write_text(new)
            changed.append(str(p))
# Ensure the new companion identity is present in the generated app label as well.
strings=ROOT/"res/values/strings.xml"
if strings.exists():
    s=strings.read_text()
    s=re.sub(r'(<string name="app_name">).*?(</string>)',r'\\1Cadence\\2',s,count=1)
    strings.write_text(s)
print("Cadenza user-facing rename applied to "+str(len(changed))+" source/resource files")
print("\\n".join(changed))
