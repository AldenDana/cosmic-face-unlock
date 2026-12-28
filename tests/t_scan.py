"""Automatic scanning, on a simulated clock. World: who is in front of the camera, screen, input."""
import types,numpy as np; from common import *
s=load(FU+"/lib/face-unlock/scan","scan"); F=np.full((48,64,3),120,np.uint8); D=F*0
def sim(who,limit=900,armed=True,sleepy=lambda t:False,screen=lambda t:True,moves=(),busy=lambda t:False,nap=lambda t:0):
    """who(t) -> None | 'me' | 'unsure' (never matches well) | 'other' | 'dark'"""
    w=types.SimpleNamespace(t=0.0,on=0.0,log=[],open=False); mv=sorted(moves)
    class End(Exception): pass
    def adv(d):
        w.t+=d; w.on+=d*w.open
        if w.t>limit: raise End
    class Cam:
        def __init__(c):
            if busy(w.t): raise OSError
            w.open=True
        def read(c): adv(.07); return D if who(w.t)=="dark" else F
        def close(c): w.open=False
    class Check:
        def __init__(c,*a): c.reset()
        def reset(c): c.n=0; c.face=None
        def feed(c,f):
            p=who(w.t)
            if p is None: c.reset(); return "noface"
            if p=="other": c.reset(); return "nomatch"
            c.n+=1; return "match" if p=="unsure" or c.n<5 else "done"
    class View: draw=lambda v,*a:F
    fake=types.SimpleNamespace(Camera=Cam,Check=Check,View=View,DARK=35); eng=types.SimpleNamespace(find=lambda f:None if who(w.t) in(None,"dark") else 1)
    def act():
        hit=False
        while mv and mv[0]<=w.t: mv.pop(0); hit=True
        return hit
    r=s.Scanner(fake,eng,None,lambda:w.t,adv,lambda:screen(w.t),lambda:nap(w.t),act,lambda k,d=b"":w.log.append((round(w.t,1),k,d[:40])),armed,suspending=lambda:sleepy(w.t))
    try: res=r.run()
    except End: res=None
    w.open=False; return res,w
def ok(name,c,w): print("ok  " if c else "FAIL",name,"| t=%.1fs camera on %.0fs"%(w.t,w.on)); bad.append(not c)
bad=[]

r,w=sim(lambda t:"me",30); ok("sitting there: opens at once, no mouse, no key",r is True and w.t<1.5,w)
r,w=sim(lambda t:None if t<25 else "me"); ok("comes back after 25s, touches nothing: unlocks",r is True and 25<w.t<26.5,w)
r,w=sim(lambda t:None if t<600 else "me"); ok("comes back after 10 minutes, touches nothing: unlocks",r is True and 600<w.t<602,w)
r,w=sim(lambda t:None,2000); ok("nobody for 15 minutes: camera off",r is None and 895<w.on<910,w)
r,w=sim(lambda t:None if t<1000 else "me",1100,moves=[1002]); ok("... then the mouse wakes it",r is True and 1002<w.t<1004,w)
r,w=sim(lambda t:"me",screen=lambda t:t>50); ok("screen was off, wakes up: unlocks, camera was off before",r is True and 50<w.t<53 and w.on<3,w)
r,w=sim(lambda t:"me",60,nap=lambda t:0 if t<20 else 3600,sleepy=lambda t:t<20); ok("Suspend pressed while sitting there: stays locked until it wakes up",r is True and 20<w.t<23,w)
r,w=sim(lambda t:"other" if t<12 else None if t<30 else "me"); ok("someone else first, then the owner: unlocks without a key",r is True and 30<w.t<32 and any(x[2]==b"Not recognised" for x in w.log),w)
r,w=sim(lambda t:"other"); ok("someone else for 15 minutes: never unlocks, camera mostly off",r is None and w.on<330,w)
r,w=sim(lambda t:"other",moves=range(0,900,3)); ok("... also when they keep moving the mouse",r is None,w)
r,w=sim(lambda t:"unsure"); ok("a face that never matches well: stays locked",r is None and any(b"straight" in x[2] for x in w.log),w)
r,w=sim(lambda t:"other" if t<600 else "me"); ok("something face-like in view for 10 minutes, then the owner: unlocks without a key",r is True and 600<w.t<622,w)
r,w=sim(lambda t:"other" if t%60<2 else None,890); ok("people passing by do not use up the rounds",r is None and w.on>400,w)
r,w=sim(lambda t:"me",120,busy=lambda t:t<20); ok("camera used by another app: waits, then unlocks",r is True and 20<w.t<23,w)
r,w=sim(lambda t:"dark",70); ok("dark room: says so, stays locked",r is None and any(b"dark" in x[2] for x in w.log),w)
r,w=sim(lambda t:"me",30,armed=False); ok("login page right after a failed session: waits",r is None and w.on==0,w)
r,w=sim(lambda t:"me",30,armed=False,moves=[5]); ok("... until something is touched",r is True and 5<w.t<7,w)
sys.exit(any(bad))
