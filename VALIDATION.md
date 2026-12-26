# Windows x64 candidate 5.1.0-win.2

The tested portable ZIP is 75,921,982 bytes. SHA-256 is `0f4e6aa7c7d93eaa950e444e22be8a2ff323a0819027824af36e2754e9127f09`.

## Provenance

A clean checkout and new build tree were used. All five upstream source or data archives passed the hashes in build.sh. The Windows application patches applied to fresh 5.1.0 source. Meson and Ninja rebuilt libvirt 12.10.0 and libosinfo 1.12.0. Python 3.14 rebuilt the three libvirt-python extensions using the installed UCRT64 toolchain. MSYS2 dependency packages were reused at their installed versions. No native port binaries from the earlier candidate were copied.

After compilation, the exact USB database downloaded during the build was pinned alongside the PCI data. The build scripts now set those two libosinfo paths explicitly. That pinning change was syntax checked after compilation. The final archive adds the corresponding-source inventory, updated notices and supplementary upstream licenses. Its 3,960 MSYS2-owned runtime files match the package inventory. All 108 distinct MSYS2 source archives for 109 binary packages verified with gpgv using the installed MSYS2 distribution keyring. See THIRD-PARTY-NOTICES.md for redistribution and source instructions.

SHA-256 of newly compiled inputs before stripping and relocation

    2E9FABA39AF4134B573928CBDEE5A7013FA69725FBDCBDE72A3C1E185349B150  libvirtmod_lxc.cp314-mingw_x86_64_ucrt_gnu.pyd
    9204607A50BCD9291D1143AB5133EDB0782969F7DE65FDA42676A45DDBF01AC1  libvirtmod_qemu.cp314-mingw_x86_64_ucrt_gnu.pyd
    45425E3435E5679B6C2718C2512BEE7CDAEEA8C010E833A7146F48764B055381  libvirtmod.cp314-mingw_x86_64_ucrt_gnu.pyd
    6E43C226697D40F945F5DEB0648037D8EFC08A191CE148F3FE2009B3FD902B80  libvirt-0.dll
    5CFF144102D576F9455313454BA68B5300C19A328F74209A3C45B511FE0440DF  libosinfo-1.0-0.dll

## Verification

- Windows 11 x64, build 26300.10253. Fresh extraction under a path containing a space. System-only PATH before launching and separate application state.
- ZIP CRC check and byte comparison of all 5,757 extracted files passed. All 226 PE runtime files checked as AMD64.
- Version 5.1.0. libvirt 12.10.0, GTK 3.24, GtkSource, GtkVnc, SpiceClientGtk and Libosinfo loaded. Viewer widgets initialized, folder icon loaded, 969 OS entries and 31 Pixbuf formats enumerated.
- GTK test displayed one manager window and exited 0 after closing. The normal no-argument launcher also produced a responsive manager window. Python, libvirt and GTK loaded from the extraction. No loaded module from the development prefix was observed.
- Five loopback SSH tests passed with the development Python test dependencies and staged libvirt. No live host, credentials or VM were used.
- GLib warned about the missing session D-Bus helper. SPICE reported Unix-only GL scanout and an absent UsbDk driver. The test harness also emitted OpenSSL legacy-provider and Python deprecation warnings.

## Privacy and release checks

The staged and extracted builds passed scripts/audit.py. Private address examples in upstream sources, network defaults, library test strings, license contacts and a documentation URI remain. The GnuTLS key blocks matched the installed MSYS2 library byte for byte. Only a fixed-width prefix substitution distinguished the staged GnuTLS DLL from its input. The reviewed DLL digest is checked by the audit script. No user SSH profile, connection database, local logs or personal build paths were identified in the ZIP.

The Windows agent used for Git is separate from the native viewer libssh code. The optional live-VM test and testing on a second PC without MSYS2 remain outside this run. The ZIP is unsigned. Hardware USB forwarding, serial terminals and session D-Bus integration were not verified.
