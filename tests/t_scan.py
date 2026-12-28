"""Automatic scanning, on a simulated clock. World: who is in front of the camera, screen, input."""
import types,numpy as np; from common import *
s=load(FU+"/lib/face-unlock/scan","scan"); F=np.full((48,64,3),120,np.uint8); D=F*0
def sim(who,limit=900,armed=False,screen=lambda t:True,moves=(),busy=lambda t:False,nap=lambda t:0):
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
    r=s.Scanner(fake,eng,None,lambda:w.t,adv,lambda:screen(w.t),lambda:nap(w.t),act,lambda k,d=b"":w.log.append((round(w.t,1),k,d[:40])),armed)
    try: res=r.run()
    except End: res=None
    w.open=False; return res,w
def ok(name,c,w): print("ok  " if c else "FAIL",name,"| t=%.1fs camera on %.0fs"%(w.t,w.on)); bad.append(not c)
bad=[]
r,w=sim(lambda t:"me",30); ok("locked while sitting there: does not unlock by itself",r is None and not w.log,w)
r,w=sim(lambda t:"me",30,moves=[.3,1.2]); ok("the lock shortcut itself does not trigger it",r is None,w)
r,w=sim(lambda t:"me",30,moves=[6]); ok("still there, moves the mouse after 6s: unlocks",r is True and 6<w.t<7.5,w)
r,w=sim(lambda t:None if 3<t<25 else "me"); ok("walks away, comes back: unlocks with no key",r is True and 25<w.t<28,w)
r,w=sim(lambda t:None if 3<t<400 else "me",moves=[]); ok("away long: camera goes off after a minute, stays locked",r is None and w.on<70,w)
r,w=sim(lambda t:None if 3<t<400 else "me",moves=[402]); ok("away long, touches the mouse: unlocks",r is True and 402<w.t<405,w)
r,w=sim(lambda t:"me",screen=lambda t:t>50); ok("screen was off, wakes up: unlocks, camera was off before",r is True and 50<w.t<53 and w.on<3,w)
r,w=sim(lambda t:"me",60,nap=lambda t:0 if t<20 else 3600); ok("resume from sleep: unlocks",r is True and 20<w.t<23,w)
r,w=sim(lambda t:None if 2<t<10 else "other",120); ok("someone else: stays locked, then camera off",r is None and any(x[2]==b"Not recognised" for x in w.log) and w.on<25,w)
r,w=sim(lambda t:None if 2<t<10 else "other",900,moves=range(10,900,3)); ok("someone else keeps trying: gives up after 5 rounds",r is False and w.t<80,w)
r,w=sim(lambda t:None if 2<t<10 else "unsure",120); ok("a face that never matches well: stays locked, then camera off",r is None and any(b"straight" in x[2] for x in w.log) and w.on<40,w)
r,w=sim(lambda t:None if 2<t<10 else "unsure",900,moves=range(10,900,3)); ok("an unclear face keeps trying: gives up after 5 rounds",r is False and w.t<150,w)
r,w=sim(lambda t:None if 2<t<10 else "me",120,busy=lambda t:t<20); ok("camera used by another app: waits, no crash",r is None or r is True,w)
r,w=sim(lambda t:"dark",70,moves=[5]); ok("dark room: says so, stays locked",r is None and any(b"dark" in x[2] for x in w.log),w)
r,w=sim(lambda t:"me",30,armed=True); ok("login page after switching on: signs in at once",r is True and w.t<2,w)
sys.exit(any(bad))
