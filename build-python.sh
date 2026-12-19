set -eu
cd "$(dirname "$0")/build/libvirt_python-12.10.0"
export TMPDIR=/tmp
python setup.py build
mkdir -p ../bindings
cp -v build/lib*/*.py build/lib*/*.pyd ../bindings/
