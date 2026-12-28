"""One steady view must be enough for the owner and never for others.
LFW = folder of public photos. A photo held for 8 frames counts as one attempt."""
import time,random; from common import *
e=core.Engine(); cv2.setNumThreads(1); t0=time.time(); L=os.environ["LFW"]
names=sorted(os.listdir(L)); many=[n for n in names if len(os.listdir(f"{L}/{n}"))>=50]
T={}; held={}
for n in many:
    if len(T)>=6 or time.time()-t0>40: break
    im=person(n,70); j=enrol(e,im[::2])
    if j.finished: T[n]=core.check_template(j.data()); held[n]=im[1::2]
    else: print("not enough different views in the photos of",n)
def attempt(v,t):
    c=core.Check(e,t); c.e=type("X",(),dict(find=lambda s,f:v[0],embed=lambda s,f,a:v[1]))()
    return any(c.feed(None)=="done" for _ in range(8))
def seen(im): f=e.find(im); return None if f is None else (f,e.embed(im,f))
own=tot=0
for n in T:
    for v in filter(None,map(seen,held[n])):
        if abs(core.turn(v[0]))<.10: own+=attempt(v,T[n]); tot+=1
random.seed(4); o=[n for n in names if n not in T]; random.shuffle(o); bad=people=0; top=[]
for n in o:
    if time.time()-t0>float(os.environ.get("SECS",100)): break
    v=seen(person(n,1)[0])
    if v is None: continue
    people+=1
    for t in T.values(): bad+=attempt(v,t); top.append(float((t@v[1]).max()))
print(f"profiles: {len(T)}; owner, front view: {own} of {tot} photos accepted ({100*own/tot:.0f}%)")
print(f"others: {bad} of {people*len(T)} attempts accepted ({people} people); highest score {max(top):.2f}, needed {core.MATCH}")
sys.exit(not T or own<.9*tot or bad/len(top)>1e-3)
