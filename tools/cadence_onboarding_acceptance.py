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
  m=re.match(r"\\[(\\d+),(\\d+)\\]\\[(\\d+),(\\d+)\\]",n.attrib.get("bounds",""))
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
 raise RuntimeError("Missing visible UI text: "+q)
def capture(name):
 adb("shell","screencap","-p","/sdcard/"+name+".png");adb("pull","/sdcard/"+name+".png",OUT+"/"+name+".png")
adb("shell","pm","clear","com.jeedaily.v3");time.sleep(2);adb("shell","monkey","-p","com.jeedaily.v3","1");time.sleep(5)
steps=[(None,"Enter the story"),("JEE","Continue"),("4–6 hours","Continue"),("Short-form videos","Continue"),("Study or coursework","Continue"),("Good days and difficult days","Continue"),("1 hour","Continue"),("Lectures + practice questions","Continue"),("Physics","Continue"),("A protected focus session","Continue"),(None,"Continue"),("Protect one study window","Continue"),("This feels realistic","Continue"),("I'll focus on showing up","Continue"),("Evening","Continue"),(None,"Continue"),(None,"Begin your story")]
for i,(choice,button) in enumerate(steps):
 if choice:tap(choice)
 tap(button);time.sleep(.7);print("QUESTION",i+1,"OK")
chapters=["CHAPTER 01","CHAPTER 02","CHAPTER 03","CHAPTER 04","CHAPTER 05"]
for i,ch in enumerate(chapters):
 if not hit(ch):raise RuntimeError("Story chapter missing: "+ch)
 capture("story-chapter-"+str(i+1));print("VISIBLE",ch)
 tap("Continue the story" if i<4 else "Enter Cadence");time.sleep(1.5)
time.sleep(3);capture("cadence-after-onboarding")
log=adb("logcat","-d","-t","12000");open(OUT+"/logcat-acceptance.txt","w").write(log)
if "FATAL EXCEPTION" in log or "ANR in com.jeedaily.v3" in log:raise RuntimeError("Crash/ANR during onboarding acceptance")
print("ACCEPTANCE PASS: all 17 questions, five story chapters, final Cadence screen.")
