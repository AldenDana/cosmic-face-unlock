import json,subprocess; from common import *
core.HERE=FU+"/lib/face-unlock"; g=load(FU+"/bin/face-unlock","gui"); g.core=core
from gi.repository import Gtk,Adw,GLib,Gsk,Graphene
out=os.environ["OUT"]; tp=out+"/gui.json"; pam=out+"/gui.on"
for q in (tp,pam):
    if os.path.exists(q): os.unlink(q)
core.template_path=lambda u:tp; g.ENABLED=pam; core.Camera=FakeCam; FakeCam.frames=person("George_W_Bush"); calls=[]
class R: returncode=0; stderr=""
def run(cmd,input="",**k):
    calls.append(cmd[-1])
    if cmd[-1]=="save": open(tp,"w").write(input)
    if cmd[-1]=="enable": open(pam,"w").write("")
    if cmd[-1]=="disable": os.unlink(pam)
    if cmd[-1]=="delete": os.unlink(tp)
    return R
sounds=[]; g.play=sounds.append
g.subprocess=type("S",(),{"run":staticmethod(run)})
def shot(w,name):
    p=Gtk.WidgetPaintable.new(w); s=Gtk.Snapshot(); p.snapshot(s,w.get_width(),w.get_height()); n=s.to_node()
    if n is None: return False
    r=Gsk.CairoRenderer(); r.realize(None); r.render_texture(n,None).save_to_png(f"{out}/{name}.png"); r.unrealize(); return True
app=g.App(); app.set_flags(g.Gio.ApplicationFlags.NON_UNIQUE); fail=[]
def dpi(*_): s=Gtk.Settings.get_default(); print("test display dpi was",s.props.gtk_xft_dpi); s.props.gtk_xft_dpi=96*1024   # real desktops set this
app.connect("startup",dpi)
def flow():
    w=app.get_active_window(); idle=lambda:not w.busy
    yield 800,None; yield 100,lambda:shot(w,"1_start"); assert not w.switch.get_sensitive()
    w.capture(True); yield 1500,lambda:shot(w,"2_enrol") or not w.busy; yield 200,lambda:calls==["save"] and idle(); assert sounds==["message","message","complete"],sounds
    w.switch.set_active(True); yield 200,lambda:calls[-1]=="enable" and idle()
    yield 700,lambda:shot(w,"3_on"); assert w.switch.get_active()
    w.switch.set_active(False); yield 200,lambda:calls[-1]=="disable" and idle()
    FakeCam.frames=person("Tony_Blair"); w.switch.set_active(True); yield 16500,None; assert calls[-1]=="disable" and not w.switch.get_active(),"wrong face enabled it"
    w.admin("delete"); yield 200,lambda:calls[-1]=="delete" and idle(); assert not w.switch.get_sensitive(); print("ok window flow:",calls); app.quit()
it=flow(); n=[0]
def step(cond=None):
    try:
        if cond and not cond():
            n[0]+=1
            if n[0]>250: raise AssertionError("step timed out: %s"%calls)
            GLib.timeout_add(100,step,cond); return False
        n[0]=0; ms,c=next(it); GLib.timeout_add(ms,step,c)
    except StopIteration: pass
    except Exception as x: fail.append(x); print("FAIL",repr(x)); app.quit()
    return False
app.connect_after("activate",lambda *_:step()); app.run([]); sys.exit(bool(fail))
