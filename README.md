# virt-manager for Windows x64

Experimental portable virt-manager 5.1.0 for managing remote libvirt hosts. Built for Windows x64 with MSYS2 UCRT64. Tested on Windows 11 x64. Extract the binary ZIP only. The companion sources ZIP is for rebuilding. No separate Python or MSYS2 installation is required to run the extracted application.

## Install and run

### Install with Scoop

With [Scoop](https://scoop.sh/) installed, run these commands in PowerShell. Add the [ngtech bucket](https://github.com/ngtech/scoop-bucket) once.

```powershell
scoop bucket add ngtech https://github.com/ngtech/scoop-bucket
scoop install ngtech/virt-manager
```

Open **Virtual Machine Manager** from the Start menu or run `virt-manager` from PowerShell.

### Install from the portable ZIP

1. Download the ZIP and its matching .sha256 file together. Verify the SHA-256 from PowerShell before extracting.

   ```powershell
   $zip = 'virt-manager-5.1.0-win.3-x64.zip'
   if ((Get-FileHash $zip).Hash -ne ((Get-Content "$zip.sha256" -Raw) -split '\s+')[0]) { throw 'Checksum mismatch' }
   Expand-Archive $zip -DestinationPath .\portable
   ```

2. Open the extracted virt-manager directory and double-click **virt-manager.cmd**. Keep the directory together. Use a short local path.
3. Add a remote connection. Verify the SSH host key independently and provision a trusted known_hosts file. Choose a custom URI for explicit paths.

The ZIP and launcher are **unsigned**. Windows SmartScreen may warn about an unknown publisher. Only run a copy obtained from a trusted source. A checksum detects file changes and does not authenticate the publisher.

## What this repository fixes

- Replaces Unix-only startup, terminal and account handling on Windows. The manager starts without a local daemon.
- Fixes Windows socket handling in the libvirt libssh transport, builds Python bindings and adapts libosinfo paths and introspection.
- Forwards loopback VNC and SPICE channels through libssh. The supported native path uses GTK prompts without a separate askpass executable.
- Packages Python, private libvirt, GTK, typelibs, compiled schemas, icons and OS metadata. The launcher regenerates the Pixbuf cache after relocation.

## Runtime requirements and limitations

Use a remote libvirt server with SSH forwarding permitted. The client includes no local QEMU daemon. VTE serial consoles, USB redirection and multimedia support are outside the tested scope. SPICE may warn about Unix GL scanout or an absent UsbDk driver. Use one instance at a time. Preferences, logs and caches live under `%LOCALAPPDATA%\virt-manager-windows` and may contain private connection information. Keep this directory private.

## Build from source

Use a fresh checkout in a short NTFS path and an updated **MSYS2 UCRT64** shell. The build downloads and checks five source archives, restores pinned PCI and USB ID snapshots, applies patches and builds the native components. The full environment snapshot in ucrt64-inventory.txt includes optional tools. MSYS2 is rolling, so future package upgrades can change the result.

```bash
pacman -Syu
# Reopen UCRT64 if requested, finish updates and then run
pacman -S --needed make patch rpcsvc-proto curl tar gzip xz coreutils mingw-w64-ucrt-x86_64-{gcc,binutils,cmake,openssl,zlib,meson,ninja,perl,pkgconf,python,python-setuptools,python-pip,python-gobject,python-requests,libvirt,libvirt-glib,gtk3,gtksourceview3,gtk-vnc,spice-gtk,gobject-introspection,libsoup3,libxslt,gettext-tools,python-docutils,libxml2,libssh,adwaita-icon-theme,librsvg}
bash build.sh
```

The build expects empty build/ and dist/ directories. scripts/package.py walks PE imports with objdump and adds dynamically loaded components. scripts/portable.py redirects build prefixes in staged copies. scripts/audit.py checks the unpacked tree. A new GnuTLS build requires rechecking its upstream test vectors. The ZIP and checksum appear in dist/.

## Verify the extracted runtime

From the extracted directory, run `.\virt-manager.cmd --version` and `.\virt-manager.cmd --smoke-test`. For the GUI test run the bundled bin/python.exe with `-I -B` and the absolute path to scripts/gui_smoke.py from this repository. It uses temporary settings, checks the visible English window title and closes the window. A live remote connection requires separate testing.

## Sources and license

The virt-manager changes are GPL-2.0-or-later, see COPYING. Upstream projects retain their licenses. See [virt-manager](https://github.com/virt-manager/virt-manager), [libvirt](https://libvirt.org/), [libvirt-python](https://pypi.org/project/libvirt-python/), [libosinfo](https://libosinfo.org/) and [MSYS2 packaging](https://github.com/msys2/MINGW-packages/tree/master/mingw-w64-libvirt).

## Graphical consoles over libssh

For a loopback-only SPICE or VNC TCP display, the viewer opens one additional SSH session and forwards each display channel using direct-tcpip. The GTK viewer receives a connected socket pair. The console requires the host key to be present in known_hosts and the server to allow forwarding to the display port. With an explicit keyfile and sshauth=privkey, enter the passphrase once at manager login. The connection holds a native libssh key in memory until disconnect. Each console verifies the host key independently and borrows a temporary key copy during authentication. Other authentication methods may prompt separately. Closing the viewer releases its SSH session.

Example custom URI, with placeholders for the account, host and local files

    qemu+libssh://user@host.example/system?sshauth=privkey&keyfile=C:/Keys/id_ed25519&known_hosts=C:/Keys/known_hosts

Use the Windows paths to your own files. The console supports an explicit private key, the Windows OpenSSH agent or password authentication. Keyboard-interactive-only, TLS-only displays and Unix-socket displays are outside this implementation.

## Windows OpenSSH agent

Enable the Windows OpenSSH Authentication Agent service. Configure KeePassXC to use OpenSSH, add the host key on database unlock and remove it on lock. After checking the server fingerprint, select a custom URI in the manager.

    qemu+libssh://user@host.example/system?sshauth=agent&known_hosts=C:/Keys/known_hosts

Omit keyfile. Both management and loopback SPICE/VNC use the local Windows agent. No private key file or passphrase is passed to the application in this mode. The agent may offer multiple loaded public identities to the verified host. Load only the intended identities. No agent forwarding is needed. A locked vault cannot initiate a new login after removing the key. Existing authenticated sessions remain connected until closed. Use the explicit privkey URI above for one-prompt mode.

The development build of libssh uses CMake and Ninja. Its source is extracted from the matching MSYS2 source archive using scripts/build-libssh.sh.

## Local console tests

    pacman -S --needed mingw-w64-ucrt-x86_64-python-paramiko
    python -m unittest -v test_console

Run the tests after building the Python bindings. The tests run a temporary SSH fixture on loopback with throwaway keys. They exercise host verification, concurrent display channels, byte transfer, cleanup and the initial SPICE client handshake. A successful test does not establish a live VM session.
