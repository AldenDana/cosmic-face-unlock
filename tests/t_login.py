"""Login page parts that need no root: tickets, the choice between the two login screens, the PAM file."""
import os,subprocess,tempfile,time,types; from common import *
bad=[]
def ok(n,c): print("ok  " if c else "FAIL",n); bad.append(not c)
d=tempfile.mkdtemp(); t=load(FU+"/lib/face-unlock/login-ticket","ticket"); t.RUN=d; t.ENABLED=d+"/on"; open(d+"/on","w").close()
def put(at,user="me"): open(f"{d}/ticket-{user}","w").write(str(at))
ok("no ticket: password",not t.check("me",100)); put(100); ok("fresh ticket works",t.check("me",103)); ok("only once",not t.check("me",103))
put(100); ok("too old",not t.check("me",116)); ok("... and gone",not os.path.exists(d+"/ticket-me")); put(100); ok("from the future",not t.check("me",99))
put(100); ok("not for another user",not t.check("you",101)); ok("strange names",not t.check("../ticket-me",101) and not t.check("",101) and not t.check(None,101))
os.unlink(d+"/ticket-me"); os.symlink(d+"/on",d+"/ticket-me"); ok("links are refused",not t.check("me",101)); os.unlink(d+"/ticket-me"); put("x"); ok("rubbish is refused",not t.check("me",101))
os.unlink(d+"/on"); put(100); ok("switched off: password",not t.check("me",101))
# which login screen starts
b=d+"/bin"; os.makedirs(b); os.makedirs(d+"/lib/session"); open(b+"/greetd","w").write('#!/bin/sh\necho "$2"\n'); os.chmod(b+"/greetd",0o755)
def greeter(code): p=d+"/lib/session/cosmic-greeter"; open(p,"w").write(f"#!/bin/sh\nexit {code}\n"); os.chmod(p,0o755)
def start(o="/etc/greetd/cosmic-greeter.toml"): return subprocess.run(["sh",FU+"/lib/face-unlock/login-service"],env=dict(PATH=b+":/usr/bin:/bin",FACE_UNLOCK_LIB=d+"/lib",FACE_UNLOCK_RUN=d+"/run",FACE_UNLOCK_GREETD=o),capture_output=True,text=True).stdout.strip()
greeter(0); ours=d+"/run/greetd.toml"; ok("starts the face login screen",start()==ours); x=open(ours).read(); y=open("/etc/greetd/cosmic-greeter.toml").read()
ok("only two lines differ from Pop!_OS's settings",sum(p!=q for p,q in zip(x.splitlines(),y.splitlines()))==2 and len(x.splitlines())==len(y.splitlines()))
ok("second start within a minute still allowed",start()==ours); ok("third one: original login screen",start().startswith("/etc/greetd")); os.unlink(d+"/run/starts")
greeter(1); ok("broken program: original login screen",start().startswith("/etc/greetd")); os.unlink(d+"/run/starts"); greeter(0)
o=d+"/other.toml"; open(o,"w").write('[general]\nservice = "x"\n[default_session]\ncommand = "agreety"\n'); ok("unknown settings are left alone",start(o)==o)
# closing the login page
S=d+"/s"; os.makedirs(S+"/session"); import shutil,signal; shutil.copy(FU+"/lib/face-unlock/login-page",S)
def put_sh(p,t): open(p,"w").write("#!/bin/sh\n"+t+"\n"); os.chmod(p,0o755)
os.chmod(S+"/login-page",0o755); put_sh(S+"/session/cosmic-greeter","sleep 0.3; exit ${PAGE:-0}")
def close(comp,page="0",sig=None):
    put_sh(b+"/cosmic-comp",comp); r=d+"/rt"; os.makedirs(r,exist_ok=True); t0=time.time()
    p=subprocess.Popen(["sh",FU+"/lib/face-unlock/login-screen"],env=dict(PATH=b+":/usr/bin:/bin",FACE_UNLOCK_LIB=S,XDG_RUNTIME_DIR=r,PAGE=page))
    if sig: time.sleep(.15); p.send_signal(sig)
    try: p.wait(8)
    except subprocess.TimeoutExpired: p.kill(); return 99,-1
    left=os.listdir(r); return time.time()-t0,p.returncode if not left else "left "+str(left)
t,c=close('"$@"'); ok("normal closing is not delayed (%.1fs)"%t,t<.7 and c==0)
t,c=close('trap "" TERM; "$@"; sleep 10'); ok("hanging display program: %.1fs instead of 10"%t,t<1.6)
t,c=close('"$@"; exit 3'); ok("exit code is passed on",c==3)
t,c=close('sleep 10',sig=signal.SIGTERM); ok("stops when asked to (%.1fs)"%t,t<1.5)
sys.exit(any(bad))
