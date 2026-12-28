"""The settings window without a camera: a stray key press must not change anything; reminder after installing."""
import os,sys; from importlib.machinery import SourceFileLoader as L; from importlib.util import spec_from_loader as S,module_from_spec as M
FU,O=os.environ["FU"],os.environ["OUT"]; sys.path.insert(0,FU+"/lib/face-unlock"); l=L("gui",FU+"/bin/face-unlock"); g=M(S("gui",l)); l.exec_module(g)
from gi.repository import GLib
f,on=O+"/w.json",O+"/w.on"; open(f,"w").close(); open(on,"w").close(); g.core.template_path=lambda u:f; g.ENABLED=on; old=[True]; g.old_lock_screen=lambda:old[0]
app=g.App(); app.set_flags(g.Gio.ApplicationFlags.NON_UNIQUE); bad=[]
def ok(n,c): print("ok  " if c else "FAIL",n); bad.append(not c)
def check():
    w=app.get_active_window(); calls=[]; w.admin=lambda *a,**k:calls.append(a); w.capture=lambda *a,**k:calls.append(a)
    ok("nothing has the focus when it opens",w.get_focus() is None); w.activate_default(); ok("a stray key changes nothing",not calls and w.switch.get_active())
    ok("reminder to log out while the old lock screen runs",w.banner.get_revealed()); old[0]=False; w.refresh(); ok("reminder gone afterwards",not w.banner.get_revealed() and w.switch.get_subtitle()=="On")
    os.unlink(on); w.refresh(); ok("off is shown clearly",w.switch.get_subtitle().startswith("Off") and not calls); app.quit()
app.connect_after("activate",lambda *_:GLib.timeout_add(1500,check)); app.run([]); sys.exit(any(bad))
