"""Check staged file ownership and add source-package notices."""
import json, zipfile, shutil
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
def attach(root):
    data=json.loads((repo/'runtime-packages.json').read_text('utf8'))
    owners={item for v in data.values() for item in v['files']}
    generated={'bin/libvirt-0.dll','bin/libosinfo-1.0-0.dll','lib/girepository-1.0/libosinfo-1.0.typelib',
               'share/glib-2.0/schemas/gschemas.compiled','share/libosinfo/pci.ids','share/libosinfo/usb.ids'}
    actual={p.relative_to(root).as_posix().lower() for folder in ('bin','lib','share','etc')
            for p in (root/folder).rglob('*') if p.is_file() and 'licenses' not in p.parts}
    if actual != owners|generated:
        raise ValueError(f'Update runtime inventory: {sorted(actual ^ (owners|generated))[:10]}')
    with zipfile.ZipFile(repo/'inputs/notices.zip') as z:
        z.extractall(root/'share/licenses/upstream')
    for pkg in data:
        name=pkg.removeprefix('mingw-w64-ucrt-x86_64-')
        if not any(any(p.glob('*')) for p in [root/'share/licenses'/name,root/'share/licenses/upstream'/name]):
            raise ValueError('Missing notices for '+pkg)
    for name in ['README.md','THIRD-PARTY-NOTICES.md','runtime-packages.json']:
        shutil.copyfile(repo/name,root/name)
    print('Checked',len(owners),'MSYS2 files from',len(data),'packages')
