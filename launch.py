"""Portable UCRT64 launcher. Invoke with bin/python.exe -I -B."""
import os, sys, runpy, subprocess, ctypes, tempfile
from pathlib import Path
root = Path(__file__).resolve().parent
app = root/'app'
binpath = root/'bin'
state = Path(os.environ['LOCALAPPDATA'])/'virt-manager-windows'
for folder in ('cache','config','data','tmp'):
    (state/folder).mkdir(parents=True,exist_ok=True)
os.chdir(root)
system = Path(os.environ['SystemRoot'])
for key in ('PYTHONHOME','PYTHONPATH','GTK_PATH','GTK_MODULES','GIO_EXTRA_MODULES','LIBVIRT_DEFAULT_URI','VIRSH_DEFAULT_CONNECT_URI','GSETTINGS_SCHEMA_DIR'):
    os.environ.pop(key,None)
os.environ.update(
    PATH=os.pathsep.join(map(str,[binpath,system/'System32',system])),
    HOME=str(state), TMP=str(state/'tmp'),TEMP=str(state/'tmp'),
    GI_TYPELIB_PATH=str(root/'lib/girepository-1.0'),
    OSINFO_SYSTEM_DIR=str(root/'osinfo-db-20260812'),
    GSETTINGS_SCHEMA_DIR=str(app/'data'),
    XDG_CACHE_HOME=str(state/'cache'),XDG_CONFIG_HOME=str(state/'config'),
    XDG_DATA_HOME=str(state/'data'),XDG_DATA_DIRS=str(root/'share'),
    FONTCONFIG_PATH=str(root/'etc/fonts'),GTK_EXE_PREFIX=str(root),
    GTK_DATA_PREFIX=str(root),GSETTINGS_BACKEND='keyfile',
    GDK_PIXBUF_MODULEDIR=str(root/'lib/gdk-pixbuf-2.0/2.10.0/loaders'))
if sys.stderr is None:
    sys.stdout=sys.stderr=(state/'launcher.log').open('w',encoding='utf-8',buffering=1)
with tempfile.NamedTemporaryFile(dir=state/'cache',delete=False) as tmp:
    subprocess.run([binpath/'gdk-pixbuf-query-loaders.exe'],stdout=tmp,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
cache=state/'cache/loaders.cache'
os.replace(tmp.name,cache)
os.environ['GDK_PIXBUF_MODULE_FILE']=str(cache)
handle=os.add_dll_directory(str(binpath))
client=ctypes.WinDLL(str(binpath/'libvirt-0.dll'))
sys.path[:0]=[str(root/'bindings'),str(app)]
if sys.argv[1:]==['--smoke-test']:
    import libvirt, gi
    for name,version in [('Gtk','3.0'),('SpiceClientGtk','3.0'),('GtkVnc','2.0'),('Libosinfo','1.0'),('GtkSource','3.0')]:
        gi.require_version(name,version)
    from gi.repository import Gtk, SpiceClientGtk, GtkVnc, Libosinfo, GtkSource, GdkPixbuf
    print('libvirt',libvirt.getVersion(),'GTK',Gtk.get_major_version(),Gtk.get_minor_version())
    widgets=[SpiceClientGtk.Display.new(__import__('gi.repository.SpiceClientGLib',fromlist=['Session']).Session.new(),0),GtkVnc.Display.new(),GtkSource.Buffer.new(None)]
    loader=Libosinfo.Loader.new()
    loader.process_default_path()
    count=loader.get_db().get_os_list().get_length()
    print('OS entries',count,'pixbuf formats',len(GdkPixbuf.Pixbuf.get_formats()))
    assert count and Gtk.IconTheme.get_default().load_icon('folder',24,0)
    print('PASS')
else:
    runpy.run_path(str(app/'virt-manager'),run_name='__main__')
