# Windows x64 candidate 5.1.0-win.1

The local candidate ZIP has SHA-256 `faf4ed8b031d90c66e79bab2b932ef8feb510874a1bfda13b773b035f84263b7`. This identifies the tested ZIP only. A later build will have a different digest.

## Provenance

The port history was copied with the original three tree IDs preserved and publication authorship substituted. The application was extracted from the SHA-256-verified 5.1.0 archive and the Windows and console patches were applied afresh. Packaging reused private native builds, the local osinfo database and installed UCRT64 runtime. No all-source rebuild was performed. The source checkout and staging code use the same portable layout. The initial stage was populated in several steps, including bulk copying runtime resources, before invoking the packaging helpers.

Original native input SHA-256 values before stripping and relocation

```
2B71987D685F3B2D80132C904D0A5630871C5884346B7D8F3C3BDC317CC89B32  libvirt-0.dll
EBCC52A7999C175B0F3EC44FE76320552D1E0D77E75389F309971FC26B42A7E5  libosinfo-1.0-0.dll
501002F631B8ADCD7393583284B5C1BD48B6DC7394BF9F3175390F8A0F9BC068  libvirtmod.cp314-mingw_x86_64_ucrt_gnu.pyd
DB1F2B7927FB6B4E50814201181CC3B4951BE2C1DDB0D80B6360CFF71B06ED4D  libvirtmod_qemu.cp314-mingw_x86_64_ucrt_gnu.pyd
4D13C9DCBB0802FE616AEE8F2AC17B8B8CFBED295602DED510C91F1EADEA5682  libvirtmod_lxc.cp314-mingw_x86_64_ucrt_gnu.pyd
```

## Verification

- Windows 11 x64, build 26300.10253. Fresh extraction under a path containing a space. System-only PATH before launching and separate application state.
- ZIP CRC check and byte comparison of all 5,619 extracted files passed. All 226 PE runtime files checked as AMD64.
- Version 5.1.0. libvirt 12.10.0, GTK 3.24, GtkSource, GtkVnc, SpiceClientGtk and Libosinfo loaded. Viewer widgets initialized, folder icon loaded, 969 OS entries and 31 Pixbuf formats enumerated.
- GTK test displayed one manager window and exited 0 after closing. The normal no-argument launcher also produced a responsive manager window. Python, libvirt and GTK loaded from the extraction. No loaded module from the development prefix was observed.
- Five loopback SSH tests passed with the development Python test dependencies and staged libvirt. No live host, credentials or VM were used.
- GLib warned about the missing session D-Bus helper. SPICE reported Unix-only GL scanout and an absent UsbDk driver. The test harness also emitted OpenSSL legacy-provider and Python deprecation warnings.

## Privacy and release checks

The staged and extracted builds passed scripts/audit.py. Private address examples in upstream sources, network defaults, library test strings, license contacts and a documentation URI remain. The GnuTLS key blocks matched the installed MSYS2 library byte for byte. Only a fixed-width prefix substitution distinguished the staged GnuTLS DLL from its input. The reviewed DLL digest is checked by the audit script. No user SSH profile, connection database, local logs or personal build paths were identified in the ZIP.

Before release, run the source build on a clean UCRT64 installation, test on a machine without MSYS2, verify a live remote console, review the DLL prefix substitutions and prepare the corresponding third-party sources and notices. This candidate is unsigned and has no public release URL.
