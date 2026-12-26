#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
pkg=mingw-w64-libssh-0.12.2-2.src.tar.zst
if ! test -f "msys2-sources/$pkg"; then
    mkdir -p build
    curl -fL --retry 3 "https://repo.msys2.org/mingw/sources/$pkg" -o "build/$pkg"
    archive=build/$pkg
else
    archive=msys2-sources/$pkg
fi
echo "e2c0bb2713326729e301333e6203dee061bfae4e36be02e04d774939dcea251a  $archive" | sha256sum -c -
tar -C build -xf "$archive" mingw-w64-libssh/libssh-0.12.2.tar.xz
tar -C build -xf build/mingw-w64-libssh/libssh-0.12.2.tar.xz
patch --batch -d build/libssh-0.12.2 -p1 < patches/libssh-agent.patch
cmake -G Ninja -S build/libssh-0.12.2 -B build/ssh-build \
    -DCMAKE_BUILD_TYPE=Release -DWITH_GSSAPI=OFF -DUNIT_TESTING=OFF \
    -DBUILD_STATIC_LIB=OFF -DBUILD_SHARED_LIBS=ON -DWITH_EXAMPLES=OFF \
    -DCMAKE_PREFIX_PATH="$(cygpath -m "$MINGW_PREFIX")" \
    -DCMAKE_INSTALL_PREFIX="$(cygpath -m "$PWD/build/native/prefix")"
cmake --build build/ssh-build --parallel 3
mkdir -p build/native/bin
cp build/ssh-build/src/libssh.dll build/native/bin/
