#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for BDIX-Tester.

Stdlib only (unittest) so they run with the same zero-dependency promise as
the tool itself:

    python -m unittest discover -s tests -v

Every test that touches the network uses a local fake server, so the suite
works offline and in CI.
"""

import contextlib
import csv
import io
import json
import os
import socket
import socketserver
import sys
import tempfile
import threading
import time
import types
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import bdix_tester as bt  # noqa: E402


# ----------------------------------------------------------------- helpers

def free_tcp_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def closed_tcp_port() -> int:
    """A port nothing listens on (bound briefly, then released)."""
    return free_tcp_port()


def write_json(directory: str, name: str, payload) -> str:
    path = os.path.join(directory, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh)
    return path


class FakeHTTPHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silence test noise
        pass

    def _send(self, code: int, body: bytes, headers=None):
        self.send_response(code)
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/ok"):
            self._send(200, b"hello from fake server")
        elif self.path.startswith("/missing"):
            self._send(404, b"not found")
        elif self.path.startswith("/blocked"):
            self._send(403, b"denied")
        elif self.path.startswith("/redirect"):
            self._send(302, b"", {"Location": "/ok"})
        else:
            self._send(500, b"unexpected")


class FakeHTTPServer:
    def __init__(self):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), FakeHTTPHandler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()


class FakeFTPServer:
    """Tiny FTP listener: banner, USER/PASS, QUIT. Enough for ftplib.login()."""

    def __init__(self, accept_login: bool = True):
        self.accept_login = accept_login
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.sock.listen(5)
        self.sock.settimeout(0.2)
        self._stop = False
        self.thread = threading.Thread(target=self._serve, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self._stop = True
        try:
            self.sock.close()
        except OSError:
            pass

    def _serve(self):
        while not self._stop:
            try:
                conn, _ = self.sock.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            threading.Thread(target=self._handle, args=(conn,), daemon=True).start()

    def _handle(self, conn: socket.socket):
        try:
            conn.sendall(b"220-FakeFTP test server\r\n220 Ready\r\n")
            stream = conn.makefile("rb")
            user = None
            for line in stream:
                command = line.decode("latin-1").strip()
                verb = command.split(" ")[0].upper() if command else ""
                if verb == "USER":
                    user = command[5:]
                    conn.sendall(b"331 Password required\r\n")
                elif verb == "PASS":
                    if self.accept_login and (user or "").lower() == "anonymous":
                        conn.sendall(b"230 Login successful\r\n")
                    else:
                        conn.sendall(b"530 Login incorrect\r\n")
                elif verb == "QUIT":
                    conn.sendall(b"221 Bye\r\n")
                    break
                elif verb in ("SYST",):
                    conn.sendall(b"215 UNIX Type: L8\r\n")
                elif verb == "FEAT":
                    conn.sendall(b"211 End\r\n")
                else:
                    conn.sendall(b"502 Not implemented\r\n")
        except OSError:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass


class FakeRawTCP:
    """Sends one banner line and closes; for non-220 banner cases."""

    def __init__(self, banner: bytes):
        self.banner = banner
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.sock.listen(2)
        self._stop = False
        self.thread = threading.Thread(target=self._serve, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self._stop = True
        try:
            self.sock.close()
        except OSError:
            pass

    def _serve(self):
        self.sock.settimeout(0.2)
        while not self._stop:
            try:
                conn, _ = self.sock.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            try:
                conn.sendall(self.banner)
            except OSError:
                pass
            finally:
                conn.close()


class FakeResponse:
    def __init__(self, payload: bytes):
        self.payload = payload

    def read(self, n=None):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class VersionTests(unittest.TestCase):
    def test_version_is_semver_and_matches_version_file(self):
        self.assertRegex(bt.APP_VERSION, r"^\d+\.\d+\.\d+$")
        with open(REPO_ROOT / "VERSION", encoding="utf-8") as fh:
            self.assertEqual(fh.read().strip(), bt.APP_VERSION)

    def test_missing_version_file_falls_back(self):
        import bdix_tester
        with mock.patch.object(bdix_tester, "BASE_DIR", tempfile.gettempdir()):
            self.assertEqual(bdix_tester._read_version(), bdix_tester._FALLBACK_VERSION)


# ------------------------------------------------------------- data layer

class NormalizeEntryTests(unittest.TestCase):
    def test_bare_domain_gets_http_scheme(self):
        entry = bt.normalize_entry({"name": "X", "url": "example.com"})
        self.assertEqual(entry["url"], "http://example.com")

    def test_https_url_preserved(self):
        entry = bt.normalize_entry({"name": "X", "url": "https://example.com/a/b"})
        self.assertEqual(entry["url"], "https://example.com/a/b")

    def test_unsupported_scheme_is_dropped(self):
        for bad in ("javascript:alert(1)", "ftp://example.com", "data:text/html,hi"):
            entry = bt.normalize_entry({"name": "X", "url": bad})
            self.assertEqual(entry["url"], "", bad)

    def test_hostname_required(self):
        entry = bt.normalize_entry({"name": "X", "url": "http://"})
        self.assertEqual(entry["url"], "")

    def test_raw_dump_keys_and_category_inference(self):
        entry = bt.normalize_entry({
            "ServerName": "Raw",
            "Address": "http://example.com/",
            "Description": "📺 TV, Premium",
        })
        self.assertEqual(entry["name"], "Raw")
        self.assertEqual(entry["category"], "TV")

    def test_movie_tv_category_inference(self):
        entry = bt.normalize_entry({
            "ServerName": "Both", "Address": "http://example.com/",
            "Description": "🎬 Movie, 📺 TV",
        })
        self.assertEqual(entry["category"], "Movie+TV")


class LoadAndClassifyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_load_servers_filters_invalid_and_classifies(self):
        path = write_json(self.tmp.name, "servers.json", [
            {"name": "Public", "url": "http://example.com"},
            {"name": "Bad", "url": "javascript:void(0)"},
            {"name": "Nameless", "url": "http://example.com/2"},
            {"name": "EBox FTP", "url": "http://fs.ebox.live/"},
            {"name": "Private", "url": "http://10.10.10.10/"},
        ])
        servers = bt.load_servers(path)
        names = [s["name"] for s in servers]
        self.assertIn("Public", names)
        self.assertNotIn("Bad", names)
        by_name = {s["name"]: s for s in servers}
        self.assertEqual(by_name["Public"]["scope"], "bdix")
        self.assertEqual(by_name["EBox FTP"]["scope"], "isp")
        self.assertEqual(by_name["EBox FTP"]["isp"], "EBox")
        self.assertEqual(by_name["Private"]["scope"], "isp")

    def test_raw_dump_layout_supported(self):
        path = write_json(self.tmp.name, "raw.json", {
            "Status": "Success", "Message": "ok",
            "Data": [{"ServerName": "Raw", "Address": "http://example.com/",
                      "Description": "🎬 Movie"}],
        })
        servers = bt.load_servers(path)
        self.assertEqual(len(servers), 1)
        self.assertEqual(servers[0]["category"], "Movie")

    def test_invalid_layout_raises_value_error(self):
        path = write_json(self.tmp.name, "bad.json", {"Data": "nope"})
        with self.assertRaises(ValueError):
            bt.load_servers(path)


class FilterTests(unittest.TestCase):
    SERVERS = [
        {"name": "Public Movie", "url": "http://example.com", "category": "Movie", "scope": "bdix", "isp": None},
        {"name": "EBox FTP", "url": "http://fs.ebox.live/", "category": "FTP", "scope": "isp", "isp": "EBox"},
        {"name": "SAM TV", "url": "http://172.16.50.4/", "category": "TV", "scope": "isp", "isp": "SAM Online"},
    ]

    def test_type_filter(self):
        self.assertEqual([s["name"] for s in bt.filter_servers(self.SERVERS, "ftp", None)],
                         ["EBox FTP"])

    def test_name_regex(self):
        self.assertEqual([s["name"] for s in bt.filter_servers(self.SERVERS, "all", "sam")],
                         ["SAM TV"])

    def test_isp_filter_keeps_public_plus_matching_isp(self):
        names = [s["name"] for s in bt.filter_servers(self.SERVERS, "all", None, "EBox")]
        self.assertEqual(names, ["Public Movie", "EBox FTP"])


class HostParsingTests(unittest.TestCase):
    def test_default_ports(self):
        self.assertEqual(bt.split_host_port("http://example.com/x"), ("example.com", 80))
        self.assertEqual(bt.split_host_port("https://example.com/x"), ("example.com", 443))
        self.assertEqual(bt.split_host_port("http://example.com:8096/x"), ("example.com", 8096))

    def test_private_hosts(self):
        self.assertTrue(bt.is_private_host("10.10.10.10"))
        self.assertTrue(bt.is_private_host("172.16.50.4"))
        self.assertTrue(bt.is_private_host("192.168.1.1"))
        self.assertFalse(bt.is_private_host("103.135.134.226"))
        self.assertFalse(bt.is_private_host("example.com"))


# ------------------------------------------------------------ HTTP layer

class HttpTests(unittest.TestCase):
    def test_success_404_and_refused(self):
        with FakeHTTPServer() as fake:
            ok = bt.http_test(f"http://127.0.0.1:{fake.port}/ok", 5)
            self.assertTrue(ok["ok"])
            self.assertEqual(ok["status"], 200)
            self.assertIsNotNone(ok["latency_ms"])

            missing = bt.http_test(f"http://127.0.0.1:{fake.port}/missing", 5)
            self.assertFalse(missing["ok"])
            self.assertEqual(missing["status"], 404)

            refused = bt.http_test(f"http://127.0.0.1:{closed_tcp_port()}/", 2)
            self.assertFalse(refused["ok"])
            self.assertIsNone(refused["status"])
            self.assertTrue(refused["error"])

    def test_redirect_followed_to_success(self):
        with FakeHTTPServer() as fake:
            result = bt.http_test(f"http://127.0.0.1:{fake.port}/redirect", 5)
            self.assertTrue(result["ok"])
            self.assertEqual(result["status"], 200)


class TunnelHttpTests(unittest.TestCase):
    def test_tunnel_keeps_original_host_and_accepts_3xx(self):
        with FakeHTTPServer() as fake:
            ok = bt._http_via_tunnel(urlparse("http://fikeyxample.com/ok"), 5, fake.port, False)
            self.assertTrue(ok["ok"])
            self.assertEqual(ok["status"], 200)

            redirect = bt._http_via_tunnel(urlparse("http://fikeyxample.com/redirect"), 5, fake.port, False)
            self.assertTrue(redirect["ok"])
            self.assertEqual(redirect["status"], 302)

            missing = bt._http_via_tunnel(urlparse("http://fikeyxample.com/missing"), 5, fake.port, False)
            self.assertFalse(missing["ok"])
            self.assertEqual(missing["status"], 404)


# ------------------------------------------------------------- FTP layer

class FtpTests(unittest.TestCase):
    def test_anonymous_login_required(self):
        with FakeFTPServer(accept_login=True) as fake:
            result = bt.ftp_test("127.0.0.1", fake.port, 5)
            self.assertTrue(result["ok"])
            self.assertTrue(result["anonymous_login"])
            self.assertTrue(result["banner"].startswith("220"))

    def test_rejected_login_is_not_ok(self):
        with FakeFTPServer(accept_login=False) as fake:
            result = bt.ftp_test("127.0.0.1", fake.port, 5)
            self.assertFalse(result["ok"])
            self.assertFalse(result["anonymous_login"])
            self.assertIn("anonymous login failed", result["error"])

    def test_banner_only_mode(self):
        with FakeFTPServer(accept_login=False) as fake:
            result = bt.ftp_test("127.0.0.1", fake.port, 5, ftp_login=False)
            self.assertTrue(result["ok"])
            self.assertIsNone(result["anonymous_login"])

    def test_non_220_banner_is_not_ok(self):
        with FakeRawTCP(b"500 Service unavailable\r\n") as fake:
            result = bt.ftp_test("127.0.0.1", fake.port, 5, ftp_login=False)
            self.assertFalse(result["ok"])

    def test_via_local_port_reads_banner(self):
        with FakeFTPServer() as fake:
            result = bt.ftp_test("some.remote.host", 21, 5, via_local_port=fake.port)
            self.assertTrue(result["ok"])
            self.assertIsNone(result["anonymous_login"])

    def test_connection_refused(self):
        result = bt.ftp_test("127.0.0.1", closed_tcp_port(), 2)
        self.assertFalse(result["ok"])


# -------------------------------------------------------- detection layer

class DetectNetworkTests(unittest.TestCase):
    def test_first_successful_provider_wins(self):
        payloads = {
            "freeipapi": {"asnOrganization": "Example ISP", "asn": 64500, "countryCode": "BD",
                          "ipAddress": "203.0.113.7", "cityName": "Dhaka"},
            "ipwho.is": {"success": True, "connection": {"org": "Other ISP", "asn": 1}, "country_code": "BD"},
        }

        def fake_urlopen(req, timeout=None):
            url = req.full_url
            for key, payload in payloads.items():
                if key in url:
                    return FakeResponse(json.dumps(payload).encode())
            raise urllib.error.URLError("unreachable")

        with mock.patch.object(bt.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = bt.detect_network()
        self.assertEqual(result["org"], "Example ISP")
        self.assertEqual(result["asn"], "AS64500")
        self.assertEqual(result["country"], "BD")
        self.assertEqual(result["ip"], "203.0.113.7")
        self.assertEqual(result["city"], "Dhaka")
        self.assertEqual(result["provider"], "freeipapi.com")

    def test_fallback_to_second_provider(self):
        def fake_urlopen(req, timeout=None):
            url = req.full_url
            if "freeipapi" in url:
                raise urllib.error.URLError("rate limited")
            if "ipwho.is" in url:
                return FakeResponse(json.dumps({
                    "success": True, "connection": {"org": "Fallback ISP", "asn": 123},
                    "country_code": "BD"}).encode())
            raise urllib.error.URLError("unreachable")

        with mock.patch.object(bt.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = bt.detect_network()
        self.assertEqual(result["org"], "Fallback ISP")
        self.assertEqual(result["asn"], "AS123")

    def test_total_failure_returns_error(self):
        def fake_urlopen(req, timeout=None):
            raise urllib.error.URLError("offline")

        with mock.patch.object(bt.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = bt.detect_network()
        self.assertIn("error", result)
        self.assertEqual(len(result["details"]), 4)


# ------------------------------------------------------------- reporting

class ReportTests(unittest.TestCase):
    RESULTS = [
        {"name": "Up <b>", "url": "http://example.com/", "category": "Movie", "verdict": "UP",
         "http": {"status": 200, "latency_ms": 10.0, "error": None},
         "ftp": {"ok": False, "banner": None, "error": "refused"}},
        {"name": "Down", "url": "http://down.example/", "category": "FTP", "verdict": "DOWN",
         "http": {"status": None, "latency_ms": None, "error": "TimeoutError: timed out"},
         "ftp": {"ok": False, "banner": None, "error": "TimeoutError: timed out"}},
        {"name": "Blocked", "url": "http://blocked.example/", "category": "TV", "verdict": "BLOCKED",
         "http": {"status": 403, "latency_ms": 20.0, "error": "HTTP 403 Forbidden"},
         "ftp": {"ok": False, "banner": None, "error": "refused"}},
    ]

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def _summary(self):
        return {"total": 3, "up": 1, "blocked": 1, "down": 1,
                "avg_http_latency_ms": 15.0, "tested_at": "2026-12-15T10:00:00"}

    def test_summarize_counts_and_average(self):
        summary = bt.summarize(self.RESULTS)
        self.assertEqual((summary["up"], summary["blocked"], summary["down"]), (1, 1, 1))
        self.assertEqual(summary["avg_http_latency_ms"], 15.0)
        self.assertIn("tested_at", summary)

    def test_json_report_roundtrip(self):
        path = os.path.join(self.tmp.name, "report.json")
        bt.write_json_report(path, self._summary(), self.RESULTS)
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["summary"]["total"], 3)
        self.assertEqual(len(data["results"]), 3)

    def test_csv_report_escapes_formula_injection(self):
        results = [dict(self.RESULTS[0], name="=HYPERLINK(evil)")]
        path = os.path.join(self.tmp.name, "report.csv")
        bt.write_csv_report(path, results)
        with open(path, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh))
        self.assertEqual(rows[1][0], "'=HYPERLINK(evil)")

    def test_html_report_escapes_names(self):
        path = os.path.join(self.tmp.name, "report.html")
        bt.write_html_report(path, self._summary(), self.RESULTS)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("Up <b>", text)
        self.assertIn("Up &lt;b&gt;", text)
        self.assertIn("BDIX-Tester report", text)

    def test_csv_safe(self):
        self.assertEqual(bt.csv_safe("=1+1"), "'=1+1")
        self.assertEqual(bt.csv_safe("@cmd"), "'@cmd")
        self.assertEqual(bt.csv_safe("line\nbreak"), "line break")
        self.assertEqual(bt.csv_safe(None), "")


class ListMarkdownTests(unittest.TestCase):
    def test_pipe_in_name_is_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_json(tmp, "s.json", [
                {"name": "A|B", "url": "http://example.com/", "category": "Movie"},
            ])
            args = types.SimpleNamespace(data=path, community=False, type="all",
                                         name=None, isp=None, markdown=True)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                bt.cmd_list(args, bt.Console(False))
        self.assertIn("A\\|B", out.getvalue())


class LimitAndCacheTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def _run(self, argv):
        args = bt.build_parser().parse_args(argv)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = bt.cmd_test(args, bt.Console(False))
        return code, out.getvalue(), err.getvalue()

    def _servers_file(self, count=3):
        port = closed_tcp_port()
        return write_json(self.tmp.name, "limit.json", [
            {"name": f"S{i}", "url": f"http://127.0.0.1:{port}/{i}", "category": "Movie"}
            for i in range(count)
        ])

    def test_limit_only_tests_first_n(self):
        path = self._servers_file(3)
        code, out, _ = self._run(["--data", path, "--no-ftp", "--timeout", "1", "--limit", "1"])
        self.assertEqual(code, 0)
        self.assertIn("Testing 1 servers", out)
        self.assertIn("S0", out)
        self.assertNotIn("S1", out)
        self.assertNotIn("S2", out)

    def test_limit_zero_is_rejected(self):
        path = self._servers_file(3)
        code, _, err = self._run(["--data", path, "--no-ftp", "--limit", "0"])
        self.assertEqual(code, 2)
        self.assertIn("--limit must be a positive number", err)

    def test_cache_reuses_fresh_results(self):
        with FakeHTTPServer() as fake:
            path = write_json(self.tmp.name, "cache.json", [
                {"name": "Local", "url": f"http://127.0.0.1:{fake.port}/ok", "category": "Movie"},
            ])
            cache_file = os.path.join(self.tmp.name, "cache-store.json")
            code, out, _ = self._run(["--data", path, "--no-ftp", "--cache",
                                      "--cache-file", cache_file, "--timeout", "3"])
            self.assertEqual(code, 0)
            self.assertIn("Up: 1", out)
            self.assertNotIn("Cached:", out)
        # The server is gone; the cached result must still answer.
        code, out, _ = self._run(["--data", path, "--no-ftp", "--cache",
                                  "--cache-file", cache_file, "--timeout", "2"])
        self.assertEqual(code, 0)
        self.assertIn("Cached: 1", out)
        self.assertIn("Up: 1", out)

    def test_expired_cache_is_ignored(self):
        with FakeHTTPServer() as fake:
            path = write_json(self.tmp.name, "cache2.json", [
                {"name": "Local", "url": f"http://127.0.0.1:{fake.port}/ok", "category": "Movie"},
            ])
            cache_file = os.path.join(self.tmp.name, "cache-store2.json")
            self._run(["--data", path, "--no-ftp", "--cache",
                       "--cache-file", cache_file, "--timeout", "3"])
        code, out, _ = self._run(["--data", path, "--no-ftp", "--cache",
                                  "--cache-file", cache_file, "--cache-ttl", "0",
                                  "--timeout", "1"])
        self.assertEqual(code, 0)
        self.assertNotIn("Cached:", out)

    def test_corrupt_cache_file_is_ignored(self):
        path = self._servers_file(1)
        cache_file = os.path.join(self.tmp.name, "broken-cache.json")
        with open(cache_file, "w", encoding="utf-8") as fh:
            fh.write("{not json")
        code, out, _ = self._run(["--data", path, "--no-ftp", "--cache",
                                  "--cache-file", cache_file, "--timeout", "1"])
        self.assertEqual(code, 0)
        self.assertIn("Total: 1", out)


# ------------------------------------------------------------- web server

class WebServerIntegrationTests(unittest.TestCase):
    """Runs the real 'web' command in a subprocess and hits localhost."""

    def test_endpoints(self):
        port = free_tcp_port()
        proc = __import__("subprocess").Popen(
            [sys.executable, str(REPO_ROOT / "bdix_tester.py"), "web",
             "--port", str(port), "--no-keep-alive", "--timeout", "3"],
            cwd=str(REPO_ROOT),
            stdout=__import__("subprocess").DEVNULL,
            stderr=__import__("subprocess").DEVNULL,
        )
        try:
            base = f"http://127.0.0.1:{port}"
            deadline = time.monotonic() + 20
            last_error = None
            while time.monotonic() < deadline:
                try:
                    with urllib.request.urlopen(base + "/healthz", timeout=2) as resp:
                        health = json.loads(resp.read().decode())
                    break
                except Exception as exc:  # noqa: BLE001 - server may still be starting
                    last_error = exc
                    time.sleep(0.25)
            else:
                self.fail(f"web server did not start: {last_error}")

            self.assertEqual(health["status"], "ok")
            self.assertGreater(health["servers"], 0)

            with urllib.request.urlopen(base + "/", timeout=5) as resp:
                page = resp.read().decode("utf-8")
            self.assertEqual(resp.status, 200)
            self.assertIn("BDIX", page)

            with urllib.request.urlopen(base + "/api/servers", timeout=5) as resp:
                servers = json.loads(resp.read().decode())
            self.assertGreater(len(servers), 0)
            self.assertTrue({"name", "url", "category", "scope"} <= set(servers[0]))

            with urllib.request.urlopen(base + "/api/isp-rules", timeout=5) as resp:
                rules = json.loads(resp.read().decode())
            self.assertTrue(rules.get("detect"))

            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(base + "/api/test?name=__does_not_exist__", timeout=5)
            self.assertEqual(ctx.exception.code, 404)
            ctx.exception.close()

            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(base + "/nope", timeout=5)
            self.assertEqual(ctx.exception.code, 404)
            ctx.exception.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except Exception:  # noqa: BLE001
                proc.kill()


if __name__ == "__main__":
    unittest.main(verbosity=2)
