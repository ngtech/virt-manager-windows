#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
test "$MSYSTEM" = UCRT64
root=$PWD
mkdir -p build/native
cd build
fetch() {
    local file=$1 url=$2 hash=$3
    if ! test -f "$file"; then
        curl --fail --location --retry 3 "$url" -o "$file.part"
        mv "$file.part" "$file"
    fi
    echo "$hash  $file" | sha256sum -c -
}
fetch virt-manager.tar.xz https://github.com/virt-manager/virt-manager/releases/download/v5.1.0/virt-manager-5.1.0.tar.xz ccfc44b6c1c0be8398beb687c675d9ea4ca1c721dfb67bd639209a7b0dec11b1
fetch libosinfo.tar.xz https://gitlab.com/libosinfo/libosinfo/-/releases/v1.12.0/downloads/libosinfo-1.12.0.tar.xz ad8557ece26793da43d26de565e3d68ce2ee6bfb8d0113b7cc7dfe07f6bfc6b6
fetch osinfo-db.tar.xz https://gitlab.com/libosinfo/osinfo-db/-/releases/v20260812/downloads/osinfo-db-20260812.tar.xz f13ed6e1e480b5266d39cad7f0010febdf0265dfc45579de2fb34543bc6b35de
fetch libvirt-python.tar.gz https://files.pythonhosted.org/packages/84/05/ece401779b78e1661555914c1dd153e2791912eb3a29c9f38cf2c3e7712f/libvirt_python-12.10.0.tar.gz a9ba640a820cc13ec76c6136375e15db624dbf9980acb45a823f05a7a9fb15f3
fetch native/libvirt.tar.xz https://libvirt.org/sources/libvirt-12.10.0.tar.xz 1971a88810afa93f9b82699e6c4a948664edef5aa91b19f1ffacb98b7093c588

tar --exclude='virt-manager-5.1.0/data/hicolor' -xf virt-manager.tar.xz
tar -xf libosinfo.tar.xz
tar -xf osinfo-db.tar.xz
tar -xf libvirt-python.tar.gz
tar -C native --exclude='*/tests/*' -xf native/libvirt.tar.xz
apply_patch_file() {
    patch --batch -d "$1" -p1 < "$root/patches/$2.patch"
}
apply_patch_file native/libvirt-12.10.0 libvirt
apply_patch_file native/libvirt-12.10.0 libvirt-agent
apply_patch_file libvirt_python-12.10.0 libvirt-python
apply_patch_file libosinfo-1.12.0 libosinfo
apply_patch_file virt-manager-5.1.0 windows
apply_patch_file virt-manager-5.1.0 console
cp "$root/libsshconsole.py" virt-manager-5.1.0/virtManager/details/
cd virt-manager-5.1.0
mkdir -p data/hicolor
cp -r data/icons/. data/hicolor/
printf '[config]\nversion = 5.1.0\n' > virtinst/build.cfg
glib-compile-schemas data
cd "$root"
bash scripts/build-libssh.sh
bash build-libvirt.sh
bash build-osinfo.sh
gzip -dc inputs/pci.ids.gz > build/local/share/libosinfo/pci.ids
echo "852fa3ca8a87c907bf470a23fccb4ce1482c56a0b6e2c6d1a22fc2fbbc6bfef4  build/local/share/libosinfo/pci.ids" | sha256sum -c -
bash build-python.sh
python -B scripts/package.py
cd dist/virt-manager
bin/python.exe -I -B launch.py --version
bin/python.exe -I -B launch.py --smoke-test
bin/python.exe -I -B ../../scripts/gui_smoke.py
