"""Run via the extracted bin/python.exe -I -B from the extracted root."""
import sys, runpy, os, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
    for key in ('LOCALAPPDATA','APPDATA','USERPROFILE','HOME'):
        os.environ[key]=temp
    root=Path.cwd()
    sys.argv=['launch.py','--no-fork']
    # Use the normal launcher with a temporary callback just before runcli.
    original=runpy.run_path
    def instrument(path,*args,**kw):
        if Path(path).name=='virt-manager':
            import gi
            gi.require_version('Gtk','3.0')
            from gi.repository import GLib, Gtk
            def check():
                windows=[w for w in Gtk.Window.list_toplevels() if w.get_visible()]
                print('Visible:',[w.get_title() for w in windows],flush=True)
                if len(windows)!=1 or windows[0].get_title()!='Virtual Machine Manager':
                    os._exit(2)
                print('GUI PASS',flush=True)
                windows[0].close()
                return False
            GLib.timeout_add_seconds(5,check)
        return original(path,*args,**kw)
    runpy.run_path=instrument
    original(str(root/'launch.py'),run_name='__main__')
