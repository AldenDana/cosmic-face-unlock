import os,sys,glob,cv2
from importlib.machinery import SourceFileLoader
from importlib.util import spec_from_loader,module_from_spec
FU=os.environ["FU"]; sys.path.insert(0,FU+"/lib/face-unlock"); sys.dont_write_bytecode=True
import core
def load(path,name):
    l=SourceFileLoader(name,path); m=module_from_spec(spec_from_loader(name,l)); l.exec_module(m); return m
def person(n,k=60): return [cv2.imread(f) for f in sorted(glob.glob(f"{os.environ['LFW']}/{n}/*.jpg"))[:k]]
def enrol(e,imgs):
    j=core.Enrol(e,gap=0,hold=0)
    for _ in range(8):
        for i in imgs:
            j.feed(i)
            if j.finished: return j
    return j
class FakeCam:
    frames=[]
    def __init__(s): s.i=0
    def read(s): f=FakeCam.frames[s.i%len(FakeCam.frames)]; s.i+=1; return f
    def close(s): pass
