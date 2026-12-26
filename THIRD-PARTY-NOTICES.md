# Third-party software

This experimental Windows distribution contains virt-manager 5.1.0 and local changes under GPL-2.0-or-later. See COPYING. Components retain their respective copyrights and licenses. The distribution includes the installed MSYS2 license directory, which also contains notices for build tools and packages outside this runtime.

- [virt-manager](https://github.com/virt-manager/virt-manager/releases/tag/v5.1.0), [libvirt](https://libvirt.org/sources/), [libvirt-python](https://pypi.org/project/libvirt-python/12.10.0/), [libosinfo and osinfo-db](https://gitlab.com/libosinfo). Source archive URLs and digests are in build.sh. See share/licenses and osinfo-db-20260812/LICENSE.
- [MSYS2 UCRT64](https://packages.msys2.org/repo/ucrt64) provides Python, GTK, GLib, GObject Introspection, SPICE, GTK-VNC, libssh, GnuTLS and dependencies. See [packaging recipes](https://github.com/msys2/MINGW-packages) and ucrt64-inventory.txt in the source repository.
- [PCI ID Project](https://pci-ids.ucw.cz/) snapshot 2026-12-19, Martin Mares and Albert Pool. Distributed under GPL-2.0-or-later. The compressed input retains the original notice. See also share/libosinfo/usb.ids for USB ID credits.
- Native copies have debug sections stripped where applicable and embedded build prefixes redirected. The reviewed GnuTLS 3.8.14-1 binary contains upstream private-key test material identical to the installed package. It does not supply user credentials.

Before public redistribution, collate the exact corresponding sources and licensing materials for the binaries being released. This candidate is for local evaluation.
