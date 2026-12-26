"""Fail on local machine identifiers, credentials, or non-x64 PE files."""
import hashlib, os, re, sys, struct
from pathlib import Path
root=Path(sys.argv[1])
bad=[]
patterns=[b'c:/users/',b'c:\\users\\',b'msys64',b'\\sdcard\\',b'/sdcard/',b'virt-build/',b'virt-build\\']
name=os.getenv('USERNAME','')
if len(name)>=4: patterns.append(name.lower().encode())
tokens=re.compile(rb'github_pat_[\w]{30}|gh[pousr]_[\w]{30}|(?-i:\bAKIA[A-Z0-9]{16}\b)|-----BEGIN [\w ]*PRIVATE KEY-----\s+[a-z0-9+/]{40}|\.lan\b|qemu\+[\w]+://(?!user@host\.example|viewer@127\.0\.0\.1)[^ /"\'\s]{4,}',re.I)
count=0
for f in root.rglob('*'):
    if not f.is_file() or '.git' in f.parts: continue
    count+=1
    data=f.read_bytes()
    lower=data.lower()
    reason=[]
    if f.name.lower() in ('known_hosts','authorized_keys','id_rsa','id_ed25519','.env') or f.suffix in ('.log','.key','.pfx','.pyc','.ppk','.p12'): reason.append('private file')
    if f.suffix.lower() in ('.dll','.pyd','.exe'):
        pe=struct.unpack_from('<I',data,60)[0]
        if data[pe:pe+6]!=b'PE\0\0\x64\x86': reason.append('wrong architecture')
    for p in patterns:
        if p in lower or p.decode().encode('utf-16le') in lower: reason.append('path or username')
    # This reviewed UCRT64 GnuTLS build includes embedded upstream test vectors.
    reviewed = f.name=='libgnutls-30.dll' and hashlib.sha256(data).hexdigest()=='2eda0939d059a98cb6cc2c10f4cc5eff640f8721478b2c926f94cf7ae48fd0c5'
    if not reviewed and tokens.search(data): reason.append('review token or host')
    if reason: bad.append((str(f.relative_to(root)),reason))
for entry in bad: print(entry)
print(count,'files;',len(bad),'flagged')
sys.exit(bool(bad))
