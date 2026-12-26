# Windows x64 candidate 5.1.0-win.3

The Windows agent candidate is 75,949,007 bytes. SHA-256 is 24f26cb1896f870e8b4c34fe9f47b2c50558b5bb3d01c09729da418cc4eb7eb1.

The published `v5.1.0-win.3` release is the clean rebuild of commit `63d8c7ad97deac293ccb53696db18e54a5ae808a`:

- `virt-manager-5.1.0-win.3-x64.zip`: 75,949,136 bytes, SHA-256 `03dc974619e0b38bf5b4d2f0fd3c3a13938ad6be8c40ac610bdd53cb9d72b13d`
- `virt-manager-5.1.0-win.3-sources.zip`: 836,488,727 bytes, SHA-256 `1d76464117e8c6ad5ce9ee76e42b7fc1d4d0f74ff4e3e8f299f1339bed028b45`

Post-release source updates on `main` (`ERROR_PIPE_BUSY` retry in `patches/libssh-agent.patch` and `CREATE_NO_WINDOW` in `launch.py`) are queued for the next Windows rebuild and have not yet been rebuilt or live-tested on Windows.

## Agent build and live validation

Built libssh 0.12.2 with CMake 3.31.6 and Ninja from the verified MSYS2 source archive, and recompiled libvirt in the clean win.2 build tree after enabling the agent path. Added the private DLLs and updated viewer module to a copy of that runtime. Reapplying both native agent patches to fresh inputs reproduced the compiled source files. The combined build script has not been run end to end on a second PC.

Pre-relocation SHA-256

    F89AB2F1150A53E0AB2F53EEC044F1D4D1A462AEAE92EA3A393BAF70B9A1B043  libssh.dll
    52FDAA82A7FC64945DAABD55FBD53E49AFBE61F2B59D4E813C8ED5289E1EF9B9  libvirt-0.dll

- Baseline extracted win.2, explicit encrypted private key. One manager credential dialog, no console prompt. The loopback SPICE viewer reported a primary display.
- Agent build. A fresh management connection and a separate verified console connection authenticated using the Windows OpenSSH service. No credential dialog. Removing the key by locking the vault prevented fresh authentication on both paths. Existing sessions continue independently.
- After local key re-encryption and agent reload, repeated the live test from a fresh win.3 extraction under a path with spaces. The manager enumerated remote domains, the viewer connected and the primary display callback fired. Zero manager or console credential dialogs. No guest input, power operations or screenshots. Host names and guest details omitted.
- The local test harness observed Python function-entry events and opened the selected viewer through the normal application window methods. No authentication result was substituted. Live logs and test connection settings remain outside the distribution.
- Eight regression tests passed including three agent-mode unit tests. Version, imports, icons, OS database, isolated GUI launch and shutdown passed. The staged audit found no flagged items across 5,757 files. See the baseline below for inherited dependencies and optional feature warnings.
- GLib warned about the session bus. SPICE reported Unix GL scanout, unavailable UsbDk and missing automount inhibition. Guest audio, USB, keyboard and mouse interaction were not exercised. A non-UTF-8 diagnostic stream on the baseline failed to log two Unicode resource names. The agent test used UTF-8 output.
- This is an unsigned development candidate. Keep binary and matching source ZIP together.

---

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
