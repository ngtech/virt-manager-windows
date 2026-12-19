set -eu
cd "$(dirname "$0")/build"
export TMPDIR=/tmp
meson setup osbuild libosinfo-1.12.0 --prefix="$(cygpath -m "$PWD/local")" --libdir=lib -Denable-gtk-doc=false -Denable-tests=false -Denable-vala=disabled -Denable-introspection=enabled -Dlibsoup-abi=3.0
meson compile -C osbuild -j 3
meson install -C osbuild --no-rebuild
