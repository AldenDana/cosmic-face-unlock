"""The login scanner as a real process on a real socket, with photos as the camera."""
import getpass,os,shutil,socket,struct,subprocess,sys,tempfile,time
bad=[]; H=os.path.dirname(os.path.abspath(__file__)); me=getpass.getuser().encode()+b"\n"
def ok(n,c): print("ok  " if c else "FAIL",n,flush=True); bad.append(not c)
class Box:
    def __init__(b,who,used=False,on=True,wait=60):
        b.d=tempfile.mkdtemp(); b.s=socket.socket(socket.AF_UNIX); b.s.bind(b.d+"/s"); b.s.listen(4); b.log=open(b.d+"/log","w+")
        if used: open(b.d+"/used","w").write(str(time.clock_gettime(time.CLOCK_BOOTTIME)-used))
        if on: open(b.d+"/on","w").close()
        fd=b.s.fileno(); b.t0=time.time()
        b.p=subprocess.Popen(["bash","-c",f'exec 3<&{fd}; exec /usr/bin/python3 -s {H}/loginscan.py {b.d} {who}'],pass_fds=[fd],stderr=b.log,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,env=dict(os.environ,WAIT=str(wait)))
    def text(b): return open(b.d+"/log").read()
    def until(b,w,t=15):
        while w not in b.text() and time.time()-b.t0<t and b.p.poll() is None: time.sleep(.02)
        return w in b.text()
    def ticket(b): return any(f.startswith("ticket-") for f in os.listdir(b.d))
    def end(b,t=5):
        try: c=b.p.wait(t)
        except subprocess.TimeoutExpired: c=None; b.p.kill(); b.p.wait()
        b.s.close(); shutil.rmtree(b.d); return c
def visit(b,name=me,secs=6,move=None):
    """-> (kinds of messages, seconds until recognised, hung up by the scanner)"""
    c=socket.socket(socket.AF_UNIX); c.connect(b.d+"/s"); c.sendall(name); t0=time.time(); buf=b""; kinds=""; hung=False
    while time.time()-t0<secs and "U" not in kinds:
        if move and time.time()-t0>move: c.sendall(b"."); move=None
        c.settimeout(.1)
        try: x=c.recv(65536)
        except TimeoutError: continue
        except ConnectionResetError: x=b""
        if not x: hung=True; break
        buf+=x
        while len(buf)>=5 and len(buf)>=5+struct.unpack("<I",buf[1:5])[0]: kinds+=chr(buf[0]); buf=buf[5+struct.unpack("<I",buf[1:5])[0]:]
    c.close(); return kinds,time.time()-t0,hung
b=Box("me"); r=b.until("camera on"); ok("loads and starts the camera before anyone asks (%.1fs)"%(time.time()-b.t0),r)
w=socket.socket(socket.AF_UNIX); w.connect(b.d+"/s"); w.close(); time.sleep(.3); ok("the wake-up call changes nothing",b.p.poll() is None and not os.path.exists(b.d+"/used"))
k,t,_=visit(b); ok("just switched on: recognised %.2fs after the page asks"%t,"U" in k and t<1); ok("ticket is there",b.ticket()); ok("camera off, ends normally",b.end()==0)
b=Box("me",used=3600); r=b.until("camera on"); k,t,_=visit(b); ok("after logging out: signs in by itself, %.2fs"%t,r and "U" in k and t<1); b.end()
b=Box("me",used=5); b.until("loaded"); k,t,_=visit(b,secs=3); ok("session ended 5s after the last face sign-in: waits, camera off","U" not in k and not b.ticket() and "camera on" not in b.text())
ok("page closed: scanner stays",b.p.poll() is None); k,t,_=visit(b,move=1); ok("... until something is touched, %.1fs"%t,"U" in k and 1<t<2.8); b.end()
b=Box("other"); k,t,_=visit(b,secs=6); ok("another person: refused, no ticket","U" not in k and not b.ticket())
k,t,h=visit(b,b"root\n"); ok("system accounts are refused",h and "U" not in k); k,t,h=visit(b,b"no-such-user\n"); ok("unknown users are refused",h and b.p.poll() is None)
k,t,h=visit(b,b"x"*400); ok("rubbish is refused",h and b.p.poll() is None); os.unlink(b.d+"/on"); k,t,h=visit(b); ok("switched off meanwhile: refused",h and "U" not in k); b.p.kill(); b.end()
b=Box("me",on=False); k,t,h=visit(b); ok("switched off: hangs up, loads nothing (%.1fs)"%t,h and k=="" and "loaded" not in b.text()); ok("... and ends",b.end()==0)
b=Box("me",wait=1); ok("nobody comes: camera off, ends",b.until("camera off") and b.end()==0)
sys.exit(any(bad))
