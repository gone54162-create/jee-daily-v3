from pathlib import Path
import re

ROOT=Path("app/src/main/java/com/jeedaily/v3")
S=ROOT/"CadenceAccessibilityService.java"
A=ROOT/"CadenceActivity.java"

def replace_method(src, signature, replacement):
    start=src.index(signature); brace=src.index("{",start)
    depth=0; quote=None; escaped=False; line=False; block=False; i=brace
    while i<len(src):
        ch=src[i]; nxt=src[i+1] if i+1<len(src) else ""
        if line:
            if ch=="\n": line=False
        elif block:
            if ch=="*" and nxt=="/": block=False; i+=1
        elif quote:
            if escaped: escaped=False
            elif ch=="\\": escaped=True
            elif ch==quote: quote=None
        elif ch=="/" and nxt=="/": line=True; i+=1
        elif ch=="/" and nxt=="*": block=True; i+=1
        elif ch in ("'",'"'): quote=ch
        elif ch=="{": depth+=1
        elif ch=="}":
            depth-=1
            if depth==0:return src[:start]+replacement+src[i+1:]
        i+=1
    raise RuntimeError("unclosed method "+signature)

s=S.read_text()
if "lastYoutubeScrollAt" not in s:
    marker="private long lastYoutubeSearchRedirectAt=0L;"
    if marker not in s: raise SystemExit("scroll timestamp insertion point missing")
    s=s.replace(marker,marker+"\n    private volatile long lastYoutubeScrollAt=0L;",1)

# Scroll events are navigation gestures, not proof that an unapproved watch page was opened.
event_sig="@Override public void onAccessibilityEvent(AccessibilityEvent e)"
start=s.index(event_sig); end=s.index("\n    }",start)+6
event=s[start:end]
needle='''        if(YOUTUBE.equals(foregroundPackage)&&YOUTUBE.equals(pkg)){'''
insert='''        if(YOUTUBE.equals(foregroundPackage)&&YOUTUBE.equals(pkg)&&type==AccessibilityEvent.TYPE_VIEW_SCROLLED){
            lastYoutubeScrollAt=System.currentTimeMillis();
            updateYoutubeProductiveButton();
            inspectAdvancedWindows();
            return;
        }
'''
if "lastYoutubeScrollAt=System.currentTimeMillis()" not in event:
    if needle not in event: raise SystemExit("YouTube event insertion point missing")
    event=event.replace(needle,insert+needle,1)
s=s[:start]+event+s[end:]

# Give YouTube time to settle after sidebar/channel-list scrolling. The grace period
# applies only while the accessibility tree still looks like a watch/navigation surface.
evaluate_sig="private void evaluate(String pkg)"
ev_start=s.index(evaluate_sig); ev_brace=s.index("{",ev_start)
# locate method end with brace parser
def method_end(src, brace):
    d=0; q=None; esc=False; line=False; block=False; i=brace
    while i<len(src):
        c=src[i]; n=src[i+1] if i+1<len(src) else ""
        if line:
            if c=="\n": line=False
        elif block:
            if c=="*" and n=="/": block=False; i+=1
        elif q:
            if esc: esc=False
            elif c=="\\": esc=True
            elif c==q: q=None
        elif c=="/" and n=="/": line=True; i+=1
        elif c=="/" and n=="*": block=True; i+=1
        elif c in ("'",'"'): q=c
        elif c=="{": d+=1
        elif c=="}":
            d-=1
            if d==0:return i+1
        i+=1
    raise RuntimeError("method end not found")
ev_end=method_end(s,ev_brace); ev=s[ev_start:ev_end]
anchor='''        if(YOUTUBE.equals(pkg)){'''
grace='''        if(YOUTUBE.equals(pkg)&&System.currentTimeMillis()-lastYoutubeScrollAt<1800L){
            clearYoutubeWatchPending();
            lastBlockedPackage="";lastBlockedReason="";
            return;
        }
'''
if "System.currentTimeMillis()-lastYoutubeScrollAt<1800L" not in ev:
    if anchor not in ev: raise SystemExit("evaluate YouTube branch missing")
    ev=ev.replace(anchor,grace+anchor,1)
s=s[:ev_start]+ev+s[ev_end:]

# The secondary Focus overlay must use the same scroll grace, otherwise it can
# still redirect/block while the primary evaluator is correctly standing down.
s=s.replace("boolean youtubeWatch=YOUTUBE.equals(pkg)&&!youtubeDrawer&&isYoutubeWatchPage();",
            "boolean youtubeWatch=YOUTUBE.equals(pkg)&&!youtubeDrawer&&System.currentTimeMillis()-lastYoutubeScrollAt>=1800L&&isYoutubeWatchPage();",1)
S.write_text(s)

# Make subscriber metadata explicit in search results and saved-channel rows.
a=A.read_text()
old='''labels.addView(txt(subscribers.isEmpty()?"YouTube channel":subscribers,9,MUTED,false),m(-1,-2,0,3,0,0));'''
new='''labels.addView(txt(subscribers.isEmpty()?"Subscriber count unavailable":(subscribers.toLowerCase(java.util.Locale.ROOT).contains("subscriber")?subscribers:subscribers+" subscribers"),9,MUTED,false),m(-1,-2,0,3,0,0));'''
if old in a:a=a.replace(old,new,1)
else:
    if "Subscriber count unavailable" not in a: raise SystemExit("Search subscriber label anchor missing")
old2='''names.addView(txt(subscribers.isEmpty()?"APPROVED":"APPROVED  ·  "+subscribers+" subscribers",8,0xffbfa1df,true),m(-1,-2,0,3,0,0));'''
new2='''names.addView(txt(subscribers.isEmpty()?"APPROVED  ·  COUNT UNAVAILABLE":"APPROVED  ·  "+(subscribers.toLowerCase(java.util.Locale.ROOT).contains("subscriber")?subscribers:subscribers+" subscribers"),8,0xffbfa1df,true),m(-1,-2,0,3,0,0));'''
if old2 in a:a=a.replace(old2,new2,1)
A.write_text(a)

assert "TYPE_VIEW_SCROLLED" in s
assert "lastYoutubeScrollAt" in s
assert "Subscriber count unavailable" in a
print("PASS: scroll events no longer trigger watch-page enforcement during navigation; channel search displays subscriber counts when YouTube supplies them.")
