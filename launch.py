"""Start the Windows build from its private MSYS2 directory."""
import ctypes
import os
import runpy
import sys
from pathlib import Path

base = Path(__file__).resolve().parent / "build"
app = base / "virt-manager-5.1.0"
prefix = Path(sys.executable).parent.parent
home = prefix.parent / "home" / os.environ["USERNAME"]
dlls = base / "local/bin"
dll_handle = os.add_dll_directory(str(dlls))
# Load the Windows socket fix only in this application.
libvirt_client = ctypes.WinDLL(str(base / "native/bin/libvirt-0.dll"))
if sys.stdout is None or sys.stderr is None:
    sys.stdout = sys.stderr = (base / "launcher.log").open("w", encoding="utf-8", buffering=1)
os.environ.update(
    PATH=os.pathsep.join([str(dlls), str(prefix / "bin"), os.environ["PATH"]]),
    HOME=str(home),
    GI_TYPELIB_PATH=str(base / "local/lib/girepository-1.0"),
    OSINFO_SYSTEM_DIR=str(base / "osinfo-db-20260812"),
    GSETTINGS_SCHEMA_DIR=str(app / "data"),
    XDG_CACHE_HOME=str(home / ".cache"),
    XDG_CONFIG_HOME=str(home / ".config"),
    XDG_DATA_HOME=str(home / ".local/share"),
    XDG_DATA_DIRS=str(prefix / "share"),
    TMP=str(prefix.parent / "tmp"),
    TEMP=str(prefix.parent / "tmp"),
)
sys.path.insert(0, str(base / "bindings"))
os.chdir(app)
runpy.run_path(str(app / "virt-manager"), run_name="__main__")
