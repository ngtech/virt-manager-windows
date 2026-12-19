# virt-manager for MSYS2 UCRT64

Experimental native Windows port of virt-manager 5.1.0 for remote libvirt management. Build from a short local NTFS path in the MSYS2 UCRT64 shell. The build downloads pinned source archives, checks SHA-256 digests and applies the patches in this repository. Generated files stay under build/. The launcher loads the private libvirt DLL for this process.

## Build

    pacman -Syu

If asked to restart MSYS2, reopen UCRT64 and finish the update. Then run

    pacman -S --needed make patch rpcsvc-proto mingw-w64-ucrt-x86_64-{gcc,meson,ninja,perl,pkgconf,python-setuptools,python-pip,python-gobject,python-requests,libvirt,libvirt-glib,gtk3,gtksourceview3,gtk-vnc,spice-gtk,gobject-introspection,libsoup3,libxslt,gettext-tools,python-docutils,libxml2,libssh}
    bash build.sh
    python launch.py

The initial port targets libvirt 12.10.0 and libosinfo 1.12.0. It follows the MSYS2 libvirt packaging recipe and adapts the socket passed to libssh on Windows. Serial consoles require VTE and are disabled here. Use a custom connection URI to specify a private key and known-hosts file.

## Sources and license

The virt-manager changes are GPL-2.0-or-later, see COPYING. Upstream projects retain their licenses. See [virt-manager](https://github.com/virt-manager/virt-manager), [libvirt](https://libvirt.org/), [libvirt-python](https://pypi.org/project/libvirt-python/), [libosinfo](https://libosinfo.org/) and [MSYS2 packaging](https://github.com/msys2/MINGW-packages/tree/master/mingw-w64-libvirt).
