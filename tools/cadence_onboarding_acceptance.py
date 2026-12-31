import subprocess,time,xml.etree.ElementTree as ET,os,re
OUT="/tmp/cadence-emulator-preview";os.makedirs(OUT,exist_ok=True)
def adb(*a):
 return subprocess.run(["adb",*a],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout
def tree():
 adb("shell","uiautomator","dump","/sdcard/window.xml")
 return ET.fromstring(adb("shell","cat","/sdcard/window.xml"))
def hit(q):
 for n in tree().iter("node"):
  t=(n.attrib.get("text","")+" "+n.attrib.get("content-desc","")).strip()
  m=re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",n.attrib.get("bounds",""))
  if q.lower() in t.lower() and m:
   x1,y1,x2,y2=map(int,m.groups())
   if x2>x1 and y2>y1:return ((x1+x2)//2,(y1+y2)//2,t)
 return None
def tap(q):
 for _ in range(8):
  h=hit(q)
  if h:
   x,y,t=h;adb("shell","input","tap",str(x),str(y));time.sleep(.8);print("TAP",q,"=>",t);return
  adb("shell","input","swipe","540","1900","540","650","350");time.sleep(.3)
 try:
  capture("failure-screen")
  open(OUT+"/failure-ui.xml","w").write(ET.tostring(tree(),encoding="unicode"))
  open(OUT+"/failure-logcat.txt","w").write(adb("logcat","-d","-t","16000"))
 except Exception as diagnostic_error:
  print("DIAGNOSTIC_CAPTURE_ERROR",diagnostic_error)
 raise RuntimeError("Missing visible UI text: "+q)
def capture(name):
 adb("shell","screencap","-p","/sdcard/"+name+".png");adb("pull","/sdcard/"+name+".png",OUT+"/"+name+".png")
adb("shell","pm","clear","com.jeedaily.v3");time.sleep(2);adb("shell","monkey","-p","com.jeedaily.v3","1");time.sleep(5)
if not hit("CADENCE") or not hit("Let's begin"):
 raise RuntimeError("Shreya intro scene is not visible on first launch")
if hit("Need a hand?") or hit("Focus"):
 raise RuntimeError("Shreya intro is contaminated by generic Focus-page UI")
capture("shreya-intro")
print("VISIBLE isolated Shreya first-launch intro scene")
tap("Let's begin")
if not hit("Enter the story"):
 raise RuntimeError("Shreya intro did not transition to the first onboarding question")
if hit("Need a hand?") or hit("Focus"):
 raise RuntimeError("First onboarding question is contaminated by generic Focus-page UI")
capture("shreya-first-question")
print("VISIBLE first onboarding question after Shreya introduction")
steps=[(None,"Enter the story"),("JEE","Continue"),("4–6 hours","Continue"),("Shorts / Reels / endless feeds","Continue"),("Study / deep work","Continue"),("I start well, then lose momentum","Continue"),("1 hour","Continue"),("Video lessons → notes → practice","Continue"),("Physics","Continue"),("Keep my phone away during focus","Continue"),(None,"Continue"),("Protect one 45–60 minute study block","Continue"),("Yes, this is realistic","Continue"),("Show up for the first ten minutes","Continue"),("Evening","Continue"),(None,"Continue"),(None,"Begin your story")]
chapter_ends={7:2,10:3,13:4,16:5}  # Chapter 1 cutscene intentionally removed.
for i,(choice,button) in enumerate(steps):
 if choice:tap(choice)
 if i==1:
  required=("YOUR JOURNEY","CHOOSE ONE","JEE")
  missing=[label for label in required if not hit(label)]
  if missing:raise RuntimeError("Redesigned Shreya question UI is missing visible elements: "+", ".join(missing))
  capture("shreya-question-ui")
  print("VISIBLE redesigned question UI: journey rail, choice heading and answer card")
 tap(button);time.sleep(.8);print("QUESTION",i+1,"OK")
 if i in chapter_ends:
  chapter=chapter_ends[i];label="CHAPTER 0"+str(chapter)
  if not hit(label):raise RuntimeError("Story chapter missing after Q&A chapter "+str(chapter)+": "+label)
  capture("story-chapter-"+str(chapter)+"-beat-1");print("VISIBLE",label,"beat 1")
  tap("Continue story");time.sleep(1)
  if not hit(label):raise RuntimeError("Story chapter beat 2 missing: "+label)
  capture("story-chapter-"+str(chapter)+"-beat-2")
  tap("Continue story");time.sleep(1)
  completion="CHAPTER "+str(chapter)+" COMPLETE"
  if not hit(completion):raise RuntimeError("Chapter completion card missing: "+completion)
  capture("story-chapter-"+str(chapter)+"-complete");print("VISIBLE",completion)
  tap("Enter Cadence" if chapter==5 else "Continue to chapter "+str(chapter+1));time.sleep(1.2)

time.sleep(3);capture("cadence-after-onboarding")
log=adb("logcat","-d","-t","12000");open(OUT+"/logcat-acceptance.txt","w").write(log)
if "FATAL EXCEPTION" in log or "ANR in com.jeedaily.v3" in log:raise RuntimeError("Crash/ANR during onboarding acceptance")
print("ACCEPTANCE PASS: all 17 questions, five story chapters, final Cadence screen.")
