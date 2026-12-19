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

## Graphical consoles over libssh

For a loopback-only SPICE or VNC TCP display, the viewer opens one additional SSH session and forwards each display channel using direct-tcpip. The GTK viewer receives a connected socket pair. The console requires the host key to be present in known_hosts and the server to allow forwarding to the display port. With an explicit keyfile and sshauth=privkey, enter the passphrase once at manager login. The connection holds a native libssh key in memory until disconnect. Each console verifies the host key independently and borrows a temporary key copy during authentication. Other authentication methods may prompt separately. Closing the viewer releases its SSH session.

Example custom URI, with placeholders for the account, host and local files

    qemu+libssh://user@host.example/system?sshauth=privkey&keyfile=C:/Users/Example/.ssh/id_ed25519&known_hosts=C:/Users/Example/.ssh/known_hosts

Use the Windows paths to your own files. The console supports explicit private keys or password authentication. Agent-only, keyboard-interactive-only, TLS-only displays and Unix-socket displays are outside this implementation.

## Local console tests

    pacman -S --needed mingw-w64-ucrt-x86_64-python-paramiko
    python -m unittest -v test_console

Run the tests after building the Python bindings. The tests run a temporary SSH fixture on loopback with throwaway keys. They exercise host verification, concurrent display channels, byte transfer, cleanup and the initial SPICE client handshake. A successful test does not establish a live VM session.
