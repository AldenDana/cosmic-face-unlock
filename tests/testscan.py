"""Real scanner with photos as the camera, for the nested lock screen test. SCAN_WHO=me|other"""
import json,time; from common import *
s=load(FU+"/lib/face-unlock/scan","scan"); e=core.Engine(); me=[cv2.resize(i,(480,480)) for i in person("George_W_Bush",40)]; oth=[cv2.resize(i,(480,480)) for i in person("Tony_Blair",20)]
t=core.check_template(json.load(open(os.environ["OUT"]+"/t.json"))); t0=time.time(); blank=me[0]*0+90; who=open(os.environ["OUT"]+"/who").read().strip()
class Cam:
    i=0
    def read(c):
        time.sleep(.07); c.i+=1; el=time.time()-t0
        if el<4: return blank
        if who=="me" and el>16: return me[(c.i//3)%len(me)]
        return me[1] if who=="me" else oth[(c.i//3)%len(oth)]
    def close(c): pass
core.Camera=Cam; os.set_blocking(0,False); s.LEFT=.5
sys.exit(0 if s.Scanner(core,e,t).run() else 1)
