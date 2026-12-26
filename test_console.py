# SPDX-License-Identifier: GPL-2.0-or-later
"""Local-only integration tests. The SSH fixture echoes bytes instead of dialing a VM."""

import os
from contextlib import suppress
from pathlib import Path
import socket
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

import paramiko

import libsshconsole

sys.path.insert(0, str(Path(__file__).parent / "build/bindings"))


class DisplayServer(paramiko.ServerInterface):
    def __init__(self, client_key):
        self.client_key = client_key
        self.destinations = []
        self.headers = {}

    def get_allowed_auths(self, username):
        return "publickey"

    def check_auth_publickey(self, username, key):
        if username == "viewer" and key == self.client_key:
            return paramiko.AUTH_SUCCESSFUL
        return paramiko.AUTH_FAILED

    def check_channel_direct_tcpip_request(self, chanid, origin, destination):
        self.destinations.append(destination)
        if destination == ("127.0.0.1", 5901):
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED


def echo(channel, headers):
    # A viewer can shut down its entire transport during channel cleanup.
    with suppress(EOFError, ConnectionError), channel:
        while True:
            data = channel.recv(32768)
            if not data:
                return
            if channel.get_id() not in headers:
                headers[channel.get_id()] = data[:4]
            if headers[channel.get_id()] != b"REDQ":
                channel.sendall(data)


def serve(listener, hostkey, server):
    try:
        peer, _ = listener.accept()
    except OSError:
        if listener.fileno() == -1:
            return  # Failed manager login closed the fixture before forwarding.
        raise
    with peer, paramiko.Transport(peer) as transport:
        transport.add_server_key(hostkey)
        transport.start_server(server=server)
        while transport.is_active():
            channel = transport.accept(0.1)
            if channel:
                threading.Thread(target=echo, args=(channel, server.headers), daemon=True).start()


class ForwardingTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        home = Path(directory.name)
        listener = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(listener.close)
        port = listener.getsockname()[1]
        hostkey = paramiko.RSAKey.generate(2048)
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        keyfile = home / "testkey"
        keyfile.write_bytes(Ed25519PrivateKey.generate().private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.OpenSSH,
            serialization.BestAvailableEncryption(b"fixture")))
        client = paramiko.Ed25519Key.from_private_key_file(str(keyfile), password="fixture")
        self.known = home / "known_hosts"
        self.known.write_text(f"[127.0.0.1]:{port} ssh-rsa {hostkey.get_base64()}\n")
        self.server = DisplayServer(client)
        threading.Thread(target=serve, args=(listener, hostkey, self.server), daemon=True).start()
        query = urlencode(dict(sshauth="privkey", keyfile=str(keyfile), known_hosts=str(self.known)))
        self.info = SimpleNamespace(console_uri=f"qemu+libssh://viewer@127.0.0.1:{port}/system?{query}",
                                    gaddr="127.0.0.1", gport="5901")
        self.tunnel = libsshconsole.LibSSHConsole(self.info)
        self.addCleanup(self.stop_tunnel)

    def manager_login(self, fail=False):
        import libvirt
        uri = self.info.console_uri
        key = libsshconsole.ConnectionKey(uri)
        self.addCleanup(key.close)
        self.tunnel.connection_key = key
        prompts = []

        def prompt(creds, data):
            prompts.append(creds[0][1])
            creds[0][4] = "fixture"
            return 0

        def open_backend(callback, data):
            creds = [[libvirt.VIR_CRED_NOECHOPROMPT, "Passphrase", None, None, None]]
            self.assertEqual(callback(creds, data), 0)
            self.assertIsNone(key.duplicate(uri))
            if fail:
                raise RuntimeError("Login failed")

        backend = SimpleNamespace(open=open_backend)
        key.open_manager(backend, prompt, None)
        self.assertEqual(prompts, ["Passphrase"])
        return key

    @patch.object(libsshconsole, "_ask", side_effect=AssertionError("unexpected prompt"))
    def test_one_prompt(self, ask):
        key = self.manager_login()
        stream = self.viewer()
        stream.sendall(b"hello")
        self.assertEqual(stream.recv(5), b"hello", self.tunnel.error)
        ask.assert_not_called()
        with self.assertRaises(RuntimeError):
            key.duplicate(self.info.console_uri.replace("viewer@", "other@"))
        key.close()
        with self.assertRaises(RuntimeError):
            key.duplicate(self.info.console_uri)

    def test_failed_manager_login(self):
        with self.assertRaisesRegex(RuntimeError, "Login failed"):
            self.manager_login(fail=True)
        self.assertIsNone(self.tunnel.connection_key.duplicate(self.info.console_uri))

    def stop_tunnel(self):
        self.tunnel.close_all()
        if self.tunnel.worker:
            self.tunnel.worker.join(3)
            self.assertFalse(self.tunnel.worker.is_alive())

    def viewer(self):
        stream = socket.socket(fileno=self.tunnel.open_new())
        stream.settimeout(8)
        self.addCleanup(stream.close)
        return stream

    @patch.object(libsshconsole, "_ask", return_value=b"fixture")
    def test_multiple_channels(self, ask):
        one, two = self.viewer(), self.viewer()
        one.sendall(b"test")
        two.sendall(b"inputs")
        self.assertEqual(one.recv(4), b"test", self.tunnel.error)
        self.assertEqual(two.recv(6), b"inputs", self.tunnel.error)
        one.close()
        payload = os.urandom(180000)
        two.sendall(payload)
        data = bytearray()
        while len(data) < len(payload):
            chunk = two.recv(65536)
            self.assertTrue(chunk, self.tunnel.error)
            data.extend(chunk)
        self.assertEqual(data, payload)
        self.assertEqual(self.server.destinations, [("127.0.0.1", 5901)] * 2)
        ask.assert_called_once()
        self.stop_tunnel()
        self.assertEqual(two.recv(1), b"")

    @patch.object(libsshconsole, "_ask", return_value=b"fixture")
    def test_spice_header(self, ask):
        import gi
        gi.require_version("SpiceClientGLib", "2.0")
        from gi.repository import GLib, SpiceClientGLib

        session = SpiceClientGLib.Session.new()
        self.addCleanup(session.disconnect)
        self.assertTrue(session.open_fd(self.tunnel.open_new()))
        loop = GLib.MainLoop()
        attempts = 0

        def check_header():
            nonlocal attempts
            attempts += 1
            if self.server.headers or attempts > 160:
                loop.quit()
                return False
            return True

        GLib.timeout_add(25, check_header)
        loop.run()
        self.assertIn(b"REDQ", self.server.headers.values(), self.tunnel.error)

    @patch.object(libsshconsole, "_ask")
    def test_unknown_host(self, ask):
        self.known.write_text("")
        with self.assertLogs("libsshconsole", level="ERROR"):
            stream = self.viewer()
            self.assertEqual(stream.recv(1), b"")
        self.assertIn("host key", self.tunnel.error)
        ask.assert_not_called()
        self.assertFalse(self.server.destinations)


class AgentTest(unittest.TestCase):
    @patch.object(libsshconsole, "_ask", side_effect=AssertionError("unexpected password"))
    @patch.object(libsshconsole, "_auth_agent", return_value=0)
    def test_agent_success_and_lock(self, agent, ask):
        query = {"sshauth": ["agent"]}
        libsshconsole._authenticate(42, "host.example", "viewer", query, None)
        agent.assert_called_once_with(42, None)
        agent.return_value = -1
        with self.assertRaisesRegex(RuntimeError, "Unlock KeePassXC"):
            libsshconsole._authenticate(42, "host.example", "viewer", query, None)
        ask.assert_not_called()

    def test_ambiguous_key_rejected(self):
        key = libsshconsole.ConnectionKey("qemu+libssh://viewer@host.example/system?sshauth=agent&keyfile=invalid")
        with self.assertRaisesRegex(ValueError, "without a keyfile"):
            key.open_manager(None, None, None)

    @patch.object(libsshconsole, "_auth_agent")
    @patch.object(libsshconsole, "_known_host", return_value=0)
    @patch.object(libsshconsole, "_connect", return_value=0)
    @patch.object(libsshconsole, "_option", return_value=0)
    def test_reject_unknown_host_before_agent(self, option, connect, known, agent):
        with self.assertRaisesRegex(RuntimeError, "host key"):
            libsshconsole._login(42, "qemu+libssh://viewer@host.example/system?sshauth=agent")
        agent.assert_not_called()


if __name__ == "__main__":
    unittest.main()
