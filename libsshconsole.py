# SPDX-License-Identifier: GPL-2.0-or-later
"""Forward local-only SPICE and VNC sockets using the native libssh client."""

import ctypes as c
import logging
import os
import queue
import select
import socket
import threading
from contextlib import ExitStack
from urllib.parse import parse_qs, unquote, urlsplit

log = logging.getLogger(__name__)

# libssh 0.12 public ABI. SOCKET is pointer-sized on 64-bit Windows.
_lib = c.CDLL("libssh.dll" if os.name == "nt" else "libssh.so.4")
_handle = c.c_void_p
_string = c.c_char_p
_int = c.c_int
_SSH_AGAIN = -2
_SSH_EOF = -127
_KNOWN_HOST_OK = 1
_AUTH_CALLBACK = c.CFUNCTYPE(_int, _string, _handle, c.c_size_t, _int, _int, _handle)


def _bind(name, result, *args):
    fn = getattr(_lib, "ssh_" + name)
    fn.restype = result
    fn.argtypes = args
    return fn


_new = _bind("new", _handle)
_free = _bind("free", None, _handle)
_disconnect = _bind("disconnect", None, _handle)
_connect = _bind("connect", _int, _handle)
_known_host = _bind("session_is_known_server", _int, _handle)
_error = _bind("get_error", _string, _handle)
_option = _bind("options_set", _int, _handle, _int, _handle)
_blocking = _bind("set_blocking", None, _handle, _int)
_fd = _bind("get_fd", c.c_size_t if os.name == "nt" else _int, _handle)
_import_key = _bind("pki_import_privkey_file", _int, _string, _string,
                    _AUTH_CALLBACK, _handle, c.POINTER(_handle))
_key_dup = _bind("key_dup", _handle, _handle)
_key_free = _bind("key_free", None, _handle)
_auth_key = _bind("userauth_publickey", _int, _handle, _string, _handle)
_auth_agent = _bind("userauth_agent", _int, _handle, _string)
_auth_password = _bind("userauth_password", _int, _handle, _string, _string)
_new_channel = _bind("channel_new", _handle, _handle)
_forward = _bind("channel_open_forward", _int, _handle, _string, _int, _string, _int)
_channel_free = _bind("channel_free", None, _handle)
_channel_close = _bind("channel_close", _int, _handle)
_eof = _bind("channel_is_eof", _int, _handle)
_read = _bind("channel_read_nonblocking", _int, _handle, _handle, c.c_uint32, _int)
_write = _bind("channel_write", _int, _handle, _string, c.c_uint32)

# enum ssh_options_e in libssh/libssh.h
_HOST, _PORT, _USER, _KNOWNHOSTS, _TIMEOUT, _PROCESS_CONFIG = 0, 1, 4, 8, 9, 38


def _ask(prompt):
    from ..lib.connectauth import creds_dialog
    import libvirt

    credentials = [[libvirt.VIR_CRED_NOECHOPROMPT, prompt, None, None, None]]
    if creds_dialog(credentials, None) != 0:
        raise RuntimeError("Console login cancelled")
    return credentials[0][4].encode("utf-8")


class ConnectionKey:
    """An unlocked libssh key owned by exactly one manager connection."""

    def __init__(self, uri):
        self.uri = uri
        self._lock = threading.Lock()
        self._key = None
        self._closed = False

    def open_manager(self, backend, prompt, data):
        import libvirt

        query = parse_qs(urlsplit(self.uri).query)
        if query.get("sshauth") == ["agent"]:
            if "keyfile" in query:
                raise ValueError("Use sshauth=agent without a keyfile")
            return backend.open(prompt, data)
        keyfile = query.get("keyfile", [None])[0]
        if not keyfile or query.get("sshauth") != ["privkey"]:
            return backend.open(prompt, data)

        pending = _handle()

        def authenticate(creds, cbdata):
            result = prompt(creds, cbdata)
            if result != 0 or len(creds) != 1 or pending.value:
                return result
            kind, label, _, _, answer = creds[0]
            if (kind in (libvirt.VIR_CRED_NOECHOPROMPT, libvirt.VIR_CRED_PASSPHRASE)
                    and label.rstrip(": ").casefold() == "passphrase" and answer):
                # Import during the original dialog callback. The answer stays
                # with libvirt and is never retained by the connection.
                rc = _import_key(os.fsencode(keyfile), answer.encode("utf-8"),
                                 _AUTH_CALLBACK(), None, c.byref(pending))
                if rc != 0:
                    log.debug("Console key unavailable; use a separate prompt")
            return result

        try:
            backend.open(authenticate, data)
            with self._lock:
                if not self._closed and pending.value:
                    self._key = pending.value
                    pending.value = None
        finally:
            if pending.value:
                _key_free(pending)

    def duplicate(self, uri):
        with self._lock:
            if self._closed or uri != self.uri:
                raise RuntimeError("Console connection has changed or closed")
            if self._key:
                key = _key_dup(self._key)
                if not key:
                    raise RuntimeError("Cannot allocate a console SSH key")
                return key
            return None

    def close(self):
        with self._lock:
            self._closed = True
            if self._key:
                _key_free(self._key)
                self._key = None


def _authenticate(session, host, user, query, shared_key):
    if query.get("sshauth") == ["agent"]:
        if "keyfile" in query:
            raise ValueError("Use sshauth=agent without a keyfile")
        if _auth_agent(session, None) != 0:
            raise RuntimeError("SSH agent authentication failed. Unlock KeePassXC and load the host key.")
        log.debug("Console authenticated with the local SSH agent")
        return
    keyfile = query.get("keyfile", [None])[0]
    if not keyfile:
        if "password" not in query.get("sshauth", [""])[0].split(","):
            raise RuntimeError("Console forwarding requires an SSH keyfile or password login")
        password = _ask("Console SSH password for %s@%s" % (user, host))
        if _auth_password(session, None, password) != 0:
            raise RuntimeError("Console SSH password authentication failed")
        return

    @_AUTH_CALLBACK
    def unlock(_prompt, buf, size, _echo, _verify, _data):
        try:
            secret = _ask("Console SSH key passphrase for %s@%s" % (user, host))
            if len(secret) >= size:
                return -1
            c.memmove(buf, secret + b"\0", len(secret) + 1)
            return 0
        except Exception:
            return -1

    key = shared_key
    if not key:
        key = _handle()
        if _import_key(os.fsencode(keyfile), None, unlock, None, c.byref(key)) != 0:
            raise RuntimeError("Could not unlock the console SSH key")
    else:
        log.debug("Using the active connection's key for console SSH")
    try:
        if _auth_key(session, None, key) != 0:
            raise RuntimeError("Console SSH key authentication failed")
    finally:
        _key_free(key)


def _check(session, result):
    if result != 0:
        detail = _error(session) or b"SSH connection failed"
        raise RuntimeError(detail.decode("utf-8", "replace"))


def _login(session, uri, connection_key=None):
    parsed = urlsplit(uri)
    query = parse_qs(parsed.query)
    host = parsed.hostname
    user = os.environ.get("USERNAME") or os.environ.get("USER")
    if parsed.username:
        user = unquote(parsed.username)
    if not host or not user or not parsed.scheme.endswith("+libssh"):
        raise ValueError("Invalid libssh connection URI")

    _check(session, _option(session, _PROCESS_CONFIG, c.byref(_int(0))))
    _check(session, _option(session, _HOST, host.encode("idna")))
    _check(session, _option(session, _PORT, c.byref(c.c_uint(parsed.port or 22))))
    _check(session, _option(session, _USER, user.encode()))
    _check(session, _option(session, _TIMEOUT, c.byref(c.c_long(15))))
    if "known_hosts" in query:
        path = os.fsencode(query["known_hosts"][0])
        _check(session, _option(session, _KNOWNHOSTS, path))
    _check(session, _connect(session))
    if _known_host(session) != _KNOWN_HOST_OK:
        raise RuntimeError("Console SSH host key is unknown or has changed")
    # Verify the host before acquiring a short-lived copy for this worker.
    key = connection_key.duplicate(uri) if connection_key else None
    _authenticate(session, host, user, query, key)


class _Stream:
    """One viewer socket and its direct-tcpip channel, with bounded buffers."""

    def __init__(self, session, peer, address, port):
        self.peer = peer
        self.to_server = b""
        self.to_viewer = b""
        self.channel = _new_channel(session)
        if not self.channel:
            raise RuntimeError("Cannot allocate SSH display channel")
        try:
            _check(session, _forward(self.channel, address.encode(), port, b"127.0.0.1", 0))
            peer.setblocking(False)
        except Exception:
            _channel_free(self.channel)
            raise

    def close(self):
        self.peer.close()
        _channel_close(self.channel)
        _channel_free(self.channel)

    def transfer(self, session, buffer):
        self.progress = False
        if not self.to_server:
            try:
                self.to_server = self.peer.recv(len(buffer))
                if not self.to_server:
                    return False
            except BlockingIOError:
                pass
        if self.to_server:
            count = _write(self.channel, self.to_server, len(self.to_server))
            if count < 0 and count != _SSH_AGAIN:
                _check(session, count)
            if count > 0:
                self.progress = True
                self.to_server = self.to_server[count:]

        if not self.to_viewer:
            count = _read(self.channel, buffer, len(buffer), 0)
            if count == _SSH_EOF or (count <= 0 and _eof(self.channel)):
                return False
            if count < 0 and count != _SSH_AGAIN:
                _check(session, count)
            if count > 0:
                self.progress = True
                self.to_viewer = buffer[:count]
        if self.to_viewer:
            try:
                self.to_viewer = self.to_viewer[self.peer.send(self.to_viewer):]
            except BlockingIOError:
                pass
        return True


class LibSSHConsole:
    """One worker owns the session and all its channels for a single viewer."""

    def __init__(self, info, connection_key=None):
        self.connection_key = connection_key
        self.uri = info.console_uri
        self.address = info.gaddr
        self.port = int(info.gport or 0)
        self.pending = queue.Queue()
        self.stopped = threading.Event()
        self.worker = None
        self.error = ""

    def open_new(self):
        if self.stopped.is_set():
            raise RuntimeError(self.error or "Console SSH session closed")
        viewer, peer = socket.socketpair()
        self.pending.put(peer)
        if self.stopped.is_set():
            self._drain()
            viewer.close()
            raise RuntimeError(self.error or "Console SSH session closed")
        if self.worker is None:
            self.worker = threading.Thread(target=self._run, daemon=True, name="libssh console")
            self.worker.start()
        return viewer.detach()

    def close_all(self):
        self.stopped.set()
        self._drain()

    def _drain(self):
        while True:
            try:
                self.pending.get_nowait().close()
            except queue.Empty:
                return

    def unlock(self):
        # The external ssh transport serializes subprocess prompts. Here all
        # SPICE channels share the one authenticated session.
        pass

    def get_err_output(self):
        return self.error

    def _run(self):
        try:
            with ExitStack() as cleanup:
                session = _new()
                if not session:
                    raise RuntimeError("Cannot allocate SSH session")
                cleanup.callback(_free, session)
                cleanup.callback(_disconnect, session)
                _login(session, self.uri, self.connection_key)
                log.debug("Console libssh session authenticated")
                self._pump(session)
        except Exception as exc:
            self.error = str(exc)
            log.exception("Console libssh forwarding failed")
        finally:
            self.close_all()

    def _pump(self, session):
        streams = []
        buffer = c.create_string_buffer(65536)
        try:
            while not self.stopped.is_set():
                try:
                    peer = self.pending.get_nowait()
                except queue.Empty:
                    peer = None
                if peer is not None:
                    _blocking(session, 1)
                    try:
                        streams.append(_Stream(session, peer, self.address, self.port))
                        log.debug("Opened libssh display channel, total=%d", len(streams))
                    except Exception as exc:
                        self.error = str(exc)
                        peer.close()
                        raise
                    finally:
                        _blocking(session, 0)
                for stream in streams.copy():
                    try:
                        keep = stream.transfer(session, buffer)
                    except OSError:
                        keep = False
                    if not keep:
                        streams.remove(stream)
                        stream.close()
                # Drain data already buffered by libssh before waiting on Winsock.
                if any(s.progress for s in streams):
                    continue
                readers = [s.peer for s in streams if not s.to_server]
                writers = [s.peer for s in streams if s.to_viewer]
                readers.append(_fd(session))
                select.select(readers, writers, [], 0.01)
        finally:
            for stream in streams:
                stream.close()
