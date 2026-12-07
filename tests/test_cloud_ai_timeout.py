"""Exercise metered AI requests against a loopback HTTP server."""

import json
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import pytest
import requests

from pygwalker.errors import CloudFunctionError
from pygwalker.services.cloud_service import CloudService
from pygwalker.services.global_var import GlobalVarManager


@pytest.fixture
def cloud_http(monkeypatch):
    seen = []
    mode = {"value": "delayed"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def do_GET(self):
            assert self.path == "/user/info"
            seen.append(self.path)
            self.reply({"success": True, "data": {"fixture": "identity"}})

        def do_POST(self):
            assert self.path in ("/vis/text2gw", "/vis/chat2gw")
            assert self.headers["kanaries-api-key"] == "local-only-fixture"
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert payload["metas"] == []
            seen.append(self.path)
            if mode["value"] == "disconnect":
                self.connection.shutdown(socket.SHUT_RDWR)
                self.connection.close()
                return
            if mode["value"] == "business":
                self.reply({"success": False, "code": 0, "message": "Usage limit exceeded"})
                return
            time.sleep(16 if self.path == "/vis/text2gw" else 31)
            self.reply({"success": True, "data": {"fixture": "delayed-chart"}})

        def reply(self, payload):
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:
                pass  # The published-version control may already have timed out.

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    original_connect = socket.socket.connect

    def loopback_only(sock, address):
        assert address == ("127.0.0.1", server.server_port)
        return original_connect(sock, address)

    monkeypatch.setattr(socket.socket, "connect", loopback_only)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setattr(GlobalVarManager, "kanaries_api_host", "http://127.0.0.1:" + str(server.server_port))
    thread.start()
    try:
        yield seen, mode
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def invoke(kind):
    service = CloudService("local-only-fixture")
    try:
        if kind == "text":
            return service.get_spec_by_text([], "synthetic")
        return service.get_chart_by_chats([], [{"role": "user", "content": "synthetic"}])
    finally:
        service.session.close()


def test_ai_waits_beyond_published_read_deadlines(cloud_http):
    seen, _mode = cloud_http
    errors = {}
    results = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {kind: pool.submit(invoke, kind) for kind in ("text", "chat")}
        for kind, future in futures.items():
            try:
                results[kind] = future.result()
            except requests.RequestException as error:
                errors[kind] = type(error).__name__
    assert not errors, errors
    assert results == {kind: {"fixture": "delayed-chart"} for kind in ("text", "chat")}
    assert sorted(seen) == ["/vis/chat2gw", "/vis/text2gw"]


@pytest.mark.parametrize("kind", ["text", "chat"])
@pytest.mark.parametrize("failure", ["business", "disconnect"])
def test_failed_metered_request_is_not_replayed(cloud_http, kind, failure):
    seen, mode = cloud_http
    mode["value"] = failure
    expected = CloudFunctionError if failure == "business" else requests.ConnectionError
    with pytest.raises(expected):
        invoke(kind)
    assert seen == ["/vis/" + ("text2gw" if kind == "text" else "chat2gw")]


def test_ordinary_identity_read_keeps_its_timeout(cloud_http, monkeypatch):
    seen, _mode = cloud_http
    original_send = requests.Session.send
    timeouts = []

    def observe(session, request, **kwargs):
        assert urlsplit(request.url).path == "/user/info"
        timeouts.append(kwargs["timeout"])
        return original_send(session, request, **kwargs)

    monkeypatch.setattr(requests.Session, "send", observe)
    service = CloudService("local-only-fixture")
    try:
        assert service.get_kanaries_user_info() == {"fixture": "identity"}
    finally:
        service.session.close()
    assert timeouts == [15]
    assert seen == ["/user/info"]
