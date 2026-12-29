from pathlib import Path
import re

p=Path("android-project/app/src/main/java/com/jeedaily/v3/CadenceActivity.java")
s=p.read_text()

# Chapter story/cutscene screens are intentionally deferred. On each chapter
# boundary, resume the next QA chapter directly; finish after question 16.
pattern=re.compile(r'show\\("(?:shreya|cadenza)_story"\\)')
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
s,n=pattern.subn(replacement,s)
if n<1:
    raise SystemExit("No chapter story transition found; refusing to leave cinematic cutscenes in the QA flow.")

# Print the live question copy in CI logs so QA can verify that the prompts are
# behaviour-focused rather than generic onboarding preference questions.
p.write_text(s)
print(f"PASS: disabled {n} chapter cutscene transition(s); QA continues directly between chapters.")
for line in s.splitlines():
    if any(token in line.lower() for token in ("what usually","when you","how do you","what happens","what tends","what makes")):
        print("QA COPY:",line.strip())
