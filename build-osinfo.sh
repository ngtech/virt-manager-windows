set -eu
cd "$(dirname "$0")/build"
export TMPDIR=/tmp
mkdir -p local/share/libosinfo
gzip -dc ../inputs/pci.ids.gz > local/share/libosinfo/pci.ids
gzip -dc ../inputs/usb.ids.gz > local/share/libosinfo/usb.ids
echo "8040b50a3e12c10d292d6b82f3b899d68a397a4c01310a256ac68428b551c722  local/share/libosinfo/usb.ids" | sha256sum -c -
meson setup osbuild libosinfo-1.12.0 --prefix="$(cygpath -m "$PWD/local")" --libdir=lib -Denable-gtk-doc=false -Denable-tests=false -Denable-vala=disabled -Denable-introspection=enabled -Dlibsoup-abi=3.0 -Dwith-pci-ids-path="$(cygpath -m "$PWD/local/share/libosinfo/pci.ids")" -Dwith-usb-ids-path="$(cygpath -m "$PWD/local/share/libosinfo/usb.ids")"
meson compile -C osbuild -j 3
meson install -C osbuild --no-rebuild
