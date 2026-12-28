"""Draws docs/scanning.png with a made-up head, so no photo of a real person is needed."""
from common import *; import numpy as np
P=core.Mesh().p
def head(yaw):
    c,s=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,s],[0,1,0]]); q=P@R.T*62+(320,205); im=np.zeros((480,640,3),np.uint8)
    for y in range(480): im[y]=(62-y//14,50-y//16,44-y//18)
    cv2.ellipse(im,(320,560),(215,170),0,0,360,(92,72,60),-1,cv2.LINE_AA); cv2.rectangle(im,(285,300),(355,420),(112,122,150),-1)
    o=int(-s*18); cv2.ellipse(im,(320-o,222),(88,122),0,0,360,(128,140,172),-1,cv2.LINE_AA); cv2.ellipse(im,(320-o,150),(90,62),0,180,360,(48,46,52),-1,cv2.LINE_AA)
    im=cv2.GaussianBlur(im,(0,0),3); m=q[:5]; f=np.zeros(15); f[:4]=(232,95,176,250); f[4:14]=m.ravel(); return im,f
def pic(yaw,state,at,**k):
    v=core.View(280)
    for i in range(30): a=v.draw(*head(yaw),state,at*i/29,**k)
    return a
rows=[("Setting up",[pic(0,"scan",1.7,progress=.45),pic(0,"got",1,progress=1),pic(.3,"scan",1.25,progress=.3,side=1),pic(-.3,"scan",1.5,progress=.7,side=-1)]),
      ("Unlocking",[pic(0,"scan",.12),pic(0,"scan",.9),pic(0,"ok",1),pic(0,"bad",1)])]
bg=np.full((690,1190,3),(34,30,28),np.uint8)
for y,(t,r) in enumerate(rows):
    cv2.putText(bg,t,(14,34+y*345),cv2.FONT_HERSHEY_SIMPLEX,.8,(225,225,225),1,cv2.LINE_AA)
    for x,a in enumerate(r): al=a[...,3:]/255.; q=bg[50+y*345:330+y*345,10+x*295:290+x*295]; q[:]=(q*(1-al)+a[...,2::-1]*al).astype(np.uint8)
cv2.imwrite(sys.argv[1],bg)
