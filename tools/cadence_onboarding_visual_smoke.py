#!/usr/bin/env python3
"""Emulator smoke test: launch onboarding and capture intro + first question."""
import subprocess, time, re
from pathlib import Path
import xml.etree.ElementTree as ET

OUT=Path("visual-checks"); OUT.mkdir(exist_ok=True)
PKG="com.jeedaily.v3"
def adb(*args):
    return subprocess.run(["adb",*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout
def dump():
    adb("shell","uiautomator","dump","/sdcard/cadence-ui.xml")
    adb("pull","/sdcard/cadence-ui.xml",str(OUT/"current.xml"))
    return ET.parse(OUT/"current.xml").getroot()
def find(root,needle):
    for node in root.iter("node"):
        value=(node.attrib.get("text","")+" "+node.attrib.get("content-desc","")).strip()
        match=re.search(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",node.attrib.get("bounds",""))
        if needle.lower() in value.lower() and match:
            x1,y1,x2,y2=map(int,match.groups())
            if x2>x1 and y2>y1: return ((x1+x2)//2,(y1+y2)//2,value)
    return None
def capture(name):
    adb("shell","screencap","-p",f"/sdcard/{name}.png")
    adb("pull","/sdcard/"+name+".png",str(OUT/(name+".png")))
adb("install","-r","android-project/app/build/outputs/apk/debug/app-debug.apk")
adb("shell","pm","clear",PKG)
adb("shell","monkey","-p",PKG,"1")
time.sleep(7)
root=dump()
assert find(root,"CADENCE"),"Onboarding brand not visible at launch"
start=find(root,"Let's begin")
assert start,"Intro CTA missing"
assert not find(root,"Need a hand?"),"Generic assistant UI leaked into onboarding"
capture("01-intro")
x,y,_=start
adb("shell","input","tap",str(x),str(y))
time.sleep(2)
root=dump()
assert find(root,"What are you moving towards?"),"First question did not appear"
assert find(root,"CHOOSE ONE"),"Scene-integrated answer list heading missing"
assert find(root,"JEE"),"First answer option missing"
assert find(root,"QUESTION 2 OF 17"),"Question progress is incorrect"
assert not find(root,"Need a hand?"),"Generic assistant UI leaked into first question"
capture("02-first-question")
print("PASS: first-launch and first-question UI are visible; screenshots saved.")
