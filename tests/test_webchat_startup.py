"""The dashboard can bind and listen with no working name resolver."""

import contextlib
import io
import socket
import socketserver
import sys
import types
import unittest
from unittest import mock

from carwatch import webchat


class TestDashboardStartup(unittest.TestCase):
    def test_main_reaches_listen_without_resolving_bind_address(self):
        bind = socketserver.TCPServer.server_bind
        listened = []

        def bind_on_loopback(server):
            self.assertEqual(server.server_address, ("0.0.0.0", 0))
            # Exercise real bind/listen, but only on loopback in tests.
            server.server_address = ("127.0.0.1", 0)
            bind(server)

        def verify_listener(server):
            with server:
                self.assertEqual(server.server_name, "127.0.0.1")
                self.assertEqual(server.server_port, server.socket.getsockname()[1])
                self.assertGreater(server.server_port, 0)
                with socket.create_connection(server.server_address, timeout=1):
                    listened.append(True)

        with (
            mock.patch.object(sys, "argv", ["carwatch.webchat", "--port", "0"]),
            mock.patch.dict(sys.modules, {"carwatch.mercedesme": types.ModuleType("carwatch.mercedesme")}),
            mock.patch.object(socketserver.TCPServer, "server_bind", bind_on_loopback),
            mock.patch.object(webchat.ThreadingHTTPServer, "serve_forever", verify_listener),
            mock.patch.object(socket, "getfqdn", side_effect=AssertionError("unexpected DNS lookup")) as lookup,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            webchat.main()

        lookup.assert_not_called()
        self.assertEqual(listened, [True])
