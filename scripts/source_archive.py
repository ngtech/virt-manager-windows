"""Run from the clean Git checkout with Python 3.14 and git on PATH.
Arguments: build directory, directory of verified .src.tar.zst and .sig files,
output directory. No binary artifacts, git metadata or build logs are bundled.
"""
import hashlib, io, json, re, subprocess, sys, zipfile
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
def sha(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def main(build,packages,out):
    if subprocess.check_output(['git','status','--porcelain'],cwd=repo):
        raise SystemExit('Commit all port changes first')
    files={}
    for rel,expected in re.findall(r'^fetch (\S+) \S+ ([0-9a-f]{64})$',(repo/'build.sh').read_text(),re.M):
        assert sha(build/rel)==expected,rel
        files['build/'+rel]=build/rel
    assert len(files)==5
    for v in json.loads((repo/'runtime-packages.json').read_text()).values():
        n=v['source']
        assert sha(packages/n)==v['sha256'],n
        for suffix in ('','.sig'):
            files['msys2-sources/'+n+suffix]=packages/(n+suffix)
    raw=subprocess.check_output(['git','archive','--format=zip','HEAD'],cwd=repo)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo).decode().strip()
    out.mkdir(exist_ok=True,parents=True)
    path=out/'virt-manager-5.1.0-win.2-sources.zip'
    prefix='virt-manager-windows/'
    hashes=[]
    with zipfile.ZipFile(path,'w') as bundle, zipfile.ZipFile(io.BytesIO(raw)) as port:
        def add(name,data):
            bundle.writestr(prefix+name,data)
            hashes.append(hashlib.sha256(data).hexdigest()+'  '+name)
        add('REVISION',(commit+'\n').encode())
        for item in port.infolist():
            if not item.is_dir(): add(item.filename,port.read(item))
        for name,f in sorted(files.items()): add(name,f.read_bytes())
        bundle.writestr(prefix+'SHA256SUMS','\n'.join(hashes)+'\n')
    with zipfile.ZipFile(path) as check:
        for record in check.read(prefix+'SHA256SUMS').decode().splitlines():
            digest,name=record.split('  ',1)
            assert hashlib.sha256(check.read(prefix+name)).hexdigest()==digest,name
    Path(str(path)+'.sha256').write_bytes(f'{sha(path)}  {path.name}\n'.encode())
    print('Verified',len(hashes),'source files at',commit)
if __name__=='__main__': main(*map(Path,sys.argv[1:]))
