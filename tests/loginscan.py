"""Runs the login scanner for t_serve and the sealed login test: fd 3 = listening socket, photos as the camera.
loginscan.py <run dir> <me|other|late>"""
import json,sys,time; from common import *
run,who=sys.argv[1:3]; s=load(FU+"/lib/face-unlock/scan","scan"); s.RUN=run; s.ENABLED=run+"/on"; s.screen_on=lambda:True
s.WAIT=float(os.environ.get("WAIT",s.WAIT)); big=lambda n:[cv2.resize(i,(480,480)) for i in person(n,12)]
me,oth=big("George_W_Bush"),big("Tony_Blair"); blank=me[0]*0+90; t0=time.time(); log=lambda *a:print(*a,file=sys.stderr,flush=True)
class Cam:
    def __init__(c): c.i=0; log("camera on")
    def read(c):
        time.sleep(.06); c.i+=1
        if who=="late": return blank if time.time()-t0<6 else me[1]
        return me[1] if who=="me" else oth[(c.i//4)%len(oth)]
    def close(c): log("camera off")
F=os.environ["OUT"]+"/t.json"
if not os.path.exists(F): j=enrol(core.Engine(),person("George_W_Bush")[::2]); json.dump(j.data(),open(F,"w"))
core.Camera=Cam; T=core.check_template(json.load(open(F))); core.load_template=lambda u:T
sys.modules["core"]=core; init=core.Engine.warm_up
def warm(e): init(e); log("loaded")
core.Engine.warm_up=warm
sys.exit(s.login())
