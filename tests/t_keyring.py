"""Opening a keyring, with a separate keyring service and an empty home folder. The real keyring is not touched."""
import os,shutil,subprocess,sys,tempfile,time; from common import *
if "INNER" not in os.environ:
    d=tempfile.mkdtemp(); os.chmod(d,0o700); e=dict(os.environ,INNER=d,HOME=d,XDG_RUNTIME_DIR=d,XDG_DATA_HOME=d+"/data",XDG_CONFIG_HOME=d+"/c",XDG_CACHE_HOME=d+"/k"); [e.pop(k,None) for k in("GNOME_KEYRING_CONTROL","WAYLAND_DISPLAY","DISPLAY","SSH_AUTH_SOCK")]
    r=subprocess.run(["dbus-run-session","--",sys.executable,"-s",__file__],env=e).returncode; shutil.rmtree(d,ignore_errors=True); sys.exit(r)
d=os.environ["INNER"]; bad=[]; k=load(FU+"/lib/face-unlock/keyring","keyring"); c=d+"/keyring/control"
def ok(n,x): print("ok  " if x else "FAIL",n,flush=True); bad.append(not x)
def start():
    p=subprocess.Popen(["gnome-keyring-daemon","--foreground","--components=secrets","--control-directory="+d+"/keyring"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(50):
        if os.path.exists(c): break
        time.sleep(.1)
    return p
def locked(): 
    r=subprocess.run(["busctl","--user","get-property","org.freedesktop.secrets","/org/freedesktop/secrets/collection/login","org.freedesktop.Secret.Collection","Locked"],capture_output=True,text=True); return r.stdout.strip()
PW="Contraseña ñ1"; os.makedirs(d+"/data/keyrings",exist_ok=True); p=start(); ok("new keyring is made",k.unlock(PW,c)==0); ok("open",locked()=="b false")
ok("wrong password noticed while it is open",k.unlock("wrong",c)==1); ok("... and it stays open",locked()=="b false")
p.terminate(); p.wait(); time.sleep(.3); p=start(); ok("closed after a new start",locked()=="b true"); ok("wrong password is refused",k.unlock("wrong",c)==1 and locked()=="b true")
t=time.time(); ok("right password opens it",k.unlock(PW,c)==0 and locked()=="b false"); print("     %.0f ms"%((time.time()-t)*1000)); p.terminate(); p.wait()
sys.exit(any(bad))
