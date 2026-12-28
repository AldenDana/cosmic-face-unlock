import numpy as np,time; from common import *
e=core.Engine(); out=os.environ["OUT"]; P=[f for f in person("George_W_Bush",60)]
def big(i): return cv2.resize(i,(640,640))[80:560]
P=[(f,e.find(f)) for f in map(big,P)]; P=[x for x in P if x[1] is not None]; t=[core.turn(a) for _,a in P]
front,left,right=P[int(np.argmin(np.abs(t)))],P[int(np.argmax(t))],P[int(np.argmin(t))]; print("turns used: %.2f %.2f %.2f"%(core.turn(front[1]),max(t),min(t)))
def pic(x,state,at,n=280,**k):
    v=core.View(n)
    for i in range(30): a=v.draw(*x,state,at*i/29,**k)
    return a
rows=[[pic(front,"scan",.15),pic(front,"scan",.9),pic(left,"scan",2.1),pic(right,"scan",2.3),pic(front,"ok",1),pic(front,"bad",1)],
      [pic(front,"scan",1.7,progress=.45),pic(front,"got",1,progress=1),pic(left,"scan",1.2,progress=.25,side=1),pic(right,"scan",1.5,progress=.7,side=-1),pic(front,"ok",1,progress=1),pic((front[0],None),"scan",1,progress=0)]]
bg=np.full((600,1760,3),(40,36,34),np.float32)
for y,r in enumerate(rows):
    for x,a in enumerate(r): al=a[...,3:]/255.; q=bg[10+y*295:290+y*295,10+x*290:290+x*290]; q[:]=q*(1-al)+a[...,2::-1]*al
cv2.imwrite(out+"/view.png",bg)
for n in (280,360): v=core.View(n); t0=time.time(); [v.draw(*front,progress=.5) for _ in range(40)]; print("drawing %d px takes %.1f ms"%(n,(time.time()-t0)*25))
