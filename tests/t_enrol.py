"""Guided setup on a simulated clock: order of the views, ring, green pause, hints, wrong person."""
import numpy as np; from common import *
base=np.random.default_rng(1).normal(size=128); base/=np.linalg.norm(base); T=[0.0]; pose=[0.0]; who=[base]
class E:
    def find(s,f): return None if pose[0] is None else np.array([200,150,200,240,250,240,350,240,300+100*(pose[0] or 0),300,260,350,340,350,.9],float)
    def embed(s,f,a): return who[0]
F=np.full((480,640,3),120,np.uint8)
def run(p,sec):
    pose[0]=p; h=[]
    for _ in range(int(sec/.07)): T[0]+=.07; h.append(j.feed(F))
    return h
def ok(n,c): print("ok  " if c else "FAIL",n); bad.append(not c)
bad=[]; j=core.Enrol(E(),clock=lambda:T[0])
ok("starts straight, ring empty",j.side==0 and j.progress==0 and j.state=="scan")
ok("a side view does not count as straight",run(.25,1)[-1]=="Face the camera" and j.count==0)
run(0,.8); ok("ring fills gradually",0<j.progress<1)
while j.state=="scan": run(0,.07)
ok("full ring goes green and pauses",j.state=="got" and j.progress==1 and j.text=="Got it"); run(0,.6); ok("still green after 0.6s",j.state=="got")
run(0,.6); ok("then asks for the left, ring empty again",j.side==1 and j.progress==0 and "left" in j.text and j.state=="scan" and "sound" in j.tip)
h=run(0,3); ok("looking straight does not count, no nagging in the first 2s",h[10] is None and h[-1]=="A tiny bit further" and j.count==0)
ok("the other side does not count",run(-.25,1)[-1]=="The other way" and j.count==0)
ok("too far, or face lost: told to turn back",all("turn back" in run(p,.3)[-1] for p in (.6,None)) and j.count==0)
keep=who[0]; o=np.random.default_rng(2).normal(size=128); who[0]=o/np.linalg.norm(o); ok("another person cannot be mixed in","different" in run(.25,.5)[-1] and j.count==0); who[0]=keep
run(.10,1.6); ok("a small turn (0.10) is enough, takes under 2s",j.state=="got" and "look back" in j.text)
run(.10,1.6); ok("waits while the user still looks away",j.state=="got"); run(.01,.1); ok("looks back: the right side is asked",j.side==-1 and "right" in j.text and j.count==0)
run(-.10,1.6); ok("finished: 24 samples, tick",j.finished and j.state=="ok" and len(core.check_template(j.data()))==24)
j=core.Enrol(E(),clock=lambda:T[0]); run(.06,2.8); run(.12,3); ok("camera off to one side: turn is measured from the own straight view",j.side==1 and j.count==0); run(.17,1.6); ok("... and counts from there",j.state=="got")
run(.17,4.2); ok("never looks back: goes on after 4s",j.side==-1)
sys.exit(any(bad))
