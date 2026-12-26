from pathlib import Path
def prepare(root):
    cfg=root/'app/virtinst/buildconfig.py'
    cfg.write_bytes(cfg.read_bytes().replace(b'if self.running_from_srcdir:',b'if self.running_from_srcdir or os.path.isfile(os.path.join(_srcdir, "data", "gschemas.compiled")):'))
    engine=root/'app/virtManager/engine.py'
    engine.write_bytes(engine.read_bytes().replace(b'UCRT64", flags=0',b'UCRT64", flags=Gio.ApplicationFlags.NON_UNIQUE'))
    example=root/'lib/python3.14/venv/scripts/common/Activate.ps1'
    if example.exists():
        example.write_bytes(example.read_bytes().replace(b'C:\\Users\\MyUser\\Common',b'.'))
    # Fixed-width replacements for upstream CI paths. Do not shift PE offsets.
    for f in root.rglob('*'):
        if not f.is_file() or f.suffix not in ('.pyd','.dll','.exe','.py','.json','.o','.ps1') and f.name!='Makefile':
            continue
        data=f.read_bytes()
        new=data
        for path in ('D:/M/msys64/ucrt64','C:/Users/runneradmin'):
            for old in [path,path.replace('/','\\'),path.replace('/','\\\\')]:
                for codec in ('ascii','utf-16le'):
                    new=new.replace(old.encode(codec),('.'+'/'*(len(old)-2)+'.').encode(codec))
        if new!=data: f.write_bytes(new)
