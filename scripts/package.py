"""Assemble from a trusted local UCRT64 build. Always start with empty staging."""
import os, re, sys, shutil, subprocess, hashlib, zipfile
from pathlib import Path
repo = Path(__file__).resolve().parents[1]
u = Path(sys.executable).parent.parent
b = repo / 'build'
out = repo / 'dist'
r = out / 'virt-manager'
if __name__ == '__main__':
    r.mkdir(parents=True)
def copy(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if src.is_dir():
        shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.a','*.cache','test','tests','idlelib','tkinter','ensurepip','site-packages'))
    else:
        shutil.copyfile(src,dst)
def data():
    for path in 'share/icons share/licenses share/glib-2.0/schemas share/gtksourceview-3.0 lib/python3.14 lib/girepository-1.0 lib/gdk-pixbuf-2.0 etc/fonts share/fontconfig'.split():
        copy(u/path,r/path)
def assemble(app):
    site = Path('lib/python3.14/site-packages')
    for name in 'gi cairo requests certifi charset_normalizer idna urllib3 libxml2.py libxml2mod*.pyd'.split():
        for f in (u/site).glob(name):
            copy(f,r/site/f.name)
    for name in 'virtManager virtinst ui data virt-manager'.split():
        copy(app/name,r/'app'/name)
    copy(repo/'libsshconsole.py',r/'app/virtManager/details/libsshconsole.py')
    for name in 'bindings osinfo-db-20260812'.split():
        copy(b/name,r/name)
    for name in 'share/libosinfo lib/girepository-1.0'.split():
        for f in (b/'local'/name).glob('*'):
            copy(f,r/name/f.name)
    for name in 'COPYING README.md THIRD-PARTY-NOTICES.md launch.py virt-manager.cmd'.split():
        copy(repo/name,r/name)
    for name in 'python.exe pythonw.exe gdk-pixbuf-query-loaders.exe libgtk-3-0.dll libgtksourceview-3.0-1.dll libgtk-vnc-2.0-0.dll libspice-client-gtk-3.0-5.dll libgirepository-1.0-1.dll libgirepository-2.0-0.dll libvirt-gobject-1.0-0.dll librsvg-2-2.dll'.split():
        if (u/'bin'/name).exists(): copy(u/'bin'/name,r/'bin'/name)
    for path in ['native/bin/libssh.dll','native/bin/libvirt-0.dll','local/bin/libosinfo-1.0-0.dll']:
        dest = r/'bin'/Path(path).name
        copy(b/path,dest)
        subprocess.run([u/'bin/strip.exe','--strip-debug',dest],check=True)
        raw = dest.read_bytes()
        # Preserve PE section offsets. Expand the relative current-directory
        # component with redundant separators to match the old prefix size.
        for root in (b/'native/prefix',b/'local',b/'libssh-0.12.2',b):
            for prefix in (str(root),root.as_posix()):
                old=prefix.encode()
                raw=raw.replace(old,b'.'+b'/'*(len(old)-2)+b'.')
        dest.write_bytes(raw)
    for name in ('libosinfo-1.12.0','libvirt_python-12.10.0'):
        for f in (b/name).glob('COPYING*'):
            copy(f,r/'share/licenses'/name/f.name)
    closure()
    from portable import prepare
    prepare(r)
    from compliance import attach
    attach(r)
def closure():
    files={p.name.lower():p for p in (u/'bin').glob('*.dll')}
    pending=[f for f in r.rglob('*') if f.suffix.lower() in ('.pyd','.dll','.exe')]
    while pending:
        group=pending[:32]
        del pending[:32]
        raw=subprocess.check_output([u/'bin/objdump.exe','-p',*group])
        for dep in set(re.findall(rb'DLL Name: ([^\s]+)',raw)):
            name=dep.decode().lower()
            if name in files and not (r/'bin'/name).exists():
                dest=r/'bin'/files[name].name
                copy(files[name],dest)
                pending.append(dest)
            elif name not in files and not name.startswith(('api-ms-','ext-ms-')) and not (Path(os.environ['SystemRoot'])/'System32'/name).exists():
                raise RuntimeError('Unresolved import: '+name)
def archive():
    path=out/'virt-manager-5.1.0-win.3-x64.zip'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(r.rglob('*')):
            if f.is_file(): z.write(f,Path('virt-manager')/f.relative_to(r))
    with path.open('rb') as handle:
        digest=hashlib.file_digest(handle,'sha256').hexdigest()
    Path(str(path)+'.sha256').write_bytes(f'{digest}  {path.name}\n'.encode())
if __name__=='__main__':
    data()
    assemble(b/'virt-manager-5.1.0')
    subprocess.run([sys.executable,repo/'scripts/audit.py',r],check=True)
    archive()
