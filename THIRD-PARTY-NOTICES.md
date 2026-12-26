# Source and licensing information for 5.1.0-win.3

The application is virt-manager 5.1.0, GPL-2.0-or-later. See COPYING. Changes dated 2026-12-19 and 2026-12-26 adapt Windows startup, resource lookup, remote connections, SSH channel forwarding and portability. The port source includes the seven patches, launcher, tests and packaging scripts. No warranty is provided.

## Corresponding source

Distribute **virt-manager-5.1.0-win.3-sources.zip** and its SHA-256 file beside the binary ZIP with equivalent access and no extra charge. Keep the matching sources available with the binary. The companion archive includes the port tree, upstream files in build/, pinned data inputs and the matching MSYS2 source packages in msys2-sources/. Extract under a short path on NTFS. See README.md for the UCRT64 build and scripts/source_archive.py for archive assembly. SHA256SUMS covers the archive payload. No personal settings or signing keys are required.

The runtime-package inventory in runtime-packages.json lists pacman package names, versions, declared licenses, upstream URLs, shipped files, source names and SHA-256 digests. The package declarations may cover tools and documentation outside the runtime. Use the actual component notices in share/licenses/ and share/licenses/upstream/ and the included source for exact terms. Installed package notices also cover some development tools. Each MSYS2 source archive includes its PKGBUILD, upstream inputs and packaging changes. The detached .sig files accompany the original archives. Rebuild individual dependencies with makepkg-mingw in a matching UCRT64 environment after installing their recipe dependencies. Use the versions in ucrt64-inventory.txt. Rolling toolchains and timestamps can change output bytes.

## Components and changes

- [libvirt 12.10.0](https://libvirt.org/) and [libvirt-python 12.10.0](https://pypi.org/project/libvirt-python/12.10.0/) use LGPL terms. The port patches Meson, Windows socket conversion and Unix-only bindings. See share/licenses/libvirt and share/licenses/libvirt_python-12.10.0.
- [libosinfo 1.12.0](https://gitlab.com/libosinfo/libosinfo) has introspection and path patches. See share/licenses/libosinfo-1.12.0/COPYING.LIB. The osinfo-db 20260812 data and license are in osinfo-db-20260812.
- [PCI ID Project](https://pci-ids.ucw.cz/) 2026-12-19 by Martin Mares and Albert Pool and the [USB ID Repository](https://usb-ids.gowdy.us/) 2026-12-25 maintained by Stephen J. Gowdy and contributors are supplied under GPL-2.0-or-later. Original notices and editable data are in share/libosinfo.
- [MSYS2 UCRT64](https://packages.msys2.org/repo/ucrt64) supplies Python, GTK, GLib, GObject Introspection, SPICE, GTK-VNC, libssh, GnuTLS and dependencies. See [source packages](https://repo.msys2.org/mingw/sources/). The original license texts, copyright notices and exceptions apply separately. For nonstandard license labels including Tcl/Tk, libpng, libjpeg-turbo and x264 see each component's upstream notice directory. A reviewed GnuTLS library includes upstream self-test key material.

On 2026-12-26 the private libssh 0.12.2 build added Windows OpenSSH named-pipe transport and libvirt enabled agent authentication. See patches/libssh-agent.patch, patches/libvirt-agent.patch and the signed libssh source package. The libssh entry in runtime-packages.json identifies the source package used to rebuild bin/libssh.dll.

Debug data was stripped from private DLLs. Embedded build prefixes in affected native binaries and Python metadata were redirected by scripts/package.py and scripts/portable.py. Python and GTK resources are staged as ordinary replaceable files. Shared libraries can be replaced with compatible modified versions in the extracted directory. Modification for personal use and reverse engineering to debug those changes are permitted. These instructions impose no additional restrictions on rights granted by the applicable licenses.
