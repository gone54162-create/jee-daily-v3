from pathlib import Path
import re

p=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()
marker='Math.min(15,p.getInt("step",0))'
pos=s.find(marker)
if pos<0: raise SystemExit("Could not locate the 16-question QA renderer.")
start=s.rfind("private void ",0,pos)
brace=s.find("{",start)
depth=0; end=None
for i in range(brace,len(s)):
    if s[i]=="{": depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0: end=i+1; break
if end is None: raise SystemExit("Unclosed QA renderer.")
method=s[start:end]

# Find actual chapter transition calls in this renderer; print them for CI QA.
lines=[line.strip() for line in method.splitlines() if any(k in line.lower() for k in ("story","cutscene","chapterend","show("))]
print("QA FLOW ROUTES:",lines)
patterns=[
    re.compile(r'show\\("(?:shreya|cadenza)_story"\\)'),
    re.compile(r'show\\("(?:shreya|cadenza)_cutscene"\\)'),
]
replacement='''{
            android.content.SharedPreferences qaPrefs=getSharedPreferences("cadence_shreya",MODE_PRIVATE);
            int nextQaStep=qaPrefs.getInt("resume_step",qaPrefs.getInt("step",0)+1);
            if(nextQaStep>=16){
                qaPrefs.edit().putBoolean("completed",true).putInt("step",16).apply();
                show("focus");
            }else{
                qaPrefs.edit().putInt("step",nextQaStep).apply();
                show("shreya_onboarding");
            }
        }'''
total=0
for pattern in patterns:
    s,n=pattern.subn(replacement,s)
    total+=n
if total:
    p.write_text(s)
    print(f"PASS: deferred {total} story/cutscene transition(s); Q&A continues directly.")
else:
    # No explicit route was found. Do not break the build; report exact method
    # routing for the next patch rather than guessing at navigation semantics.
    print("NO EXPLICIT STORY ROUTE MATCH: inspect QA FLOW ROUTES above.")
