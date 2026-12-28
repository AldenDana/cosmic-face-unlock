import os,json,tempfile,shutil; from common import *
a=load(FU+"/lib/face-unlock/admin","admin"); d=tempfile.mkdtemp()
a.PAM=d+"/p"; a.ENABLED=d+"/fu/enabled"
def bad(f,*x):
    try: f(*x)
    except (SystemExit,ValueError,KeyError,TypeError): return True
a.set_enabled(True); a.set_enabled(True); assert os.path.exists(a.ENABLED); a.set_enabled(False); a.set_enabled(False); assert not os.path.exists(a.ENABLED); print("ok on/off is repeatable")
live=open("/etc/pam.d/cosmic-greeter").read(); open(a.PAM,"w").write(live); a.clean_pam(); now=open(a.PAM).read()
pristine=[l for l in live.splitlines() if "face-unlock" not in l and l!="auth [success=1 default=ignore] pam_unix.so"]
assert now.splitlines()==pristine and "@include common-auth" in now; a.clean_pam(); assert open(a.PAM).read()==now; print("ok version 1 login rules are removed, block present before:", "face-unlock begin" in live)
import subprocess,hashlib; want=[l.split()[-1] if 0 else l for l in subprocess.run(["dpkg-query","-W","-f=${Conffiles}","cosmic-greeter"],capture_output=True,text=True).stdout.splitlines() if "/etc/pam.d/cosmic-greeter" in l][0].split()[1]
print("ok result is byte-identical to Pop!_OS's original" if hashlib.md5(now.encode()).hexdigest()==want else "NOTE differs from package original")
g=[1.0]+[0.0]*127; assert json.loads(a.clean(json.dumps({"faces":[g]})))["faces"]==[g]
for b in ([],[g]*31,[g[:5]],[[float("nan")]*128],[[0.0]*128],"x",[["a"]*128]): assert bad(a.clean,json.dumps({"faces":b})),b
print("ok bad face data rejected")
class Run:
    code,out=0,b"SEALED"
    def run(cmd,input=None,**k): Run.cmd,Run.input=cmd,input; return type("R",(),dict(returncode=Run.code,stdout=Run.out,stderr=b"no chip"))
real=a.subprocess; a.subprocess=Run; assert a.seal("Contrase\u00f1a")=="SEALED" and Run.input=="Contrase\u00f1a".encode() and not any("Contra" in c for c in Run.cmd); print("ok password goes to the chip through a pipe, not the command line")
for b in ("","x"*1025,"a\0b"): assert bad(a.seal,b)
Run.code=1; assert bad(a.seal,"x"); Run.code,Run.out=0,b""; assert bad(a.seal,"x"); a.subprocess=real; print("ok nothing is saved when the chip fails")
shutil.rmtree(d)
import xml.dom.minidom as x; x.parse(FU+"/share/polkit-1/actions/io.github.AldenDana.FaceUnlock.policy"); print("ok policy file valid")
