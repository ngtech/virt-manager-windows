set -eu
cd "$(dirname "$0")/build/native"
export TMPDIR=/tmp
meson setup out libvirt-12.10.0 --prefix="$(cygpath -m "$PWD/prefix")" --buildtype=plain -Drpath=disabled -Ddriver_qemu=disabled -Ddriver_openvz=disabled -Ddriver_lxc=disabled -Ddriver_vbox=disabled -Ddriver_libvirtd=disabled -Ddriver_esx=disabled -Ddriver_hyperv=disabled -Ddriver_vmware=disabled -Dsasl=disabled -Dpolkit=disabled -Dnetcf=disabled -Daudit=disabled -Ddtrace=disabled -Dtests=disabled -Dexpensive_tests=disabled -Ddocs=disabled -Dlibssh=enabled
ninja -C out -j3 src/libvirt-0.dll
mkdir -p bin
cp out/src/libvirt-0.dll bin/
