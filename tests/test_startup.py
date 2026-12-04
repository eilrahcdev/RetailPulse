"""The initial HTTP document must suppress the generic pre-Python skeleton."""

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.responses import HTMLResponse, PlainTextResponse
from starlette.routing import Route, WebSocketRoute
from starlette.testclient import TestClient

from src.startup import ASSETS, FRONTEND_ASSETS, FAVICON_HREF, FAVICON_PATH, STARTUP_BODY, STARTUP_STYLE, StartupAppearanceMiddleware


def client(prefix=""):
    async def document(request):
        assert "if-none-match" not in request.headers
        assert "if-modified-since" not in request.headers
        response = HTMLResponse('<html><head><title>Streamlit</title><link rel="shortcut icon" href="./favicon.png" />'
                                '<script src="app.js"></script></head><body></body></html>',
                                headers={"etag": '"old-shell"', "last-modified": "Wed, 02 Dec 2026 00:00:00 GMT"})
        response.set_cookie("session", "session-value")
        response.set_cookie("csrf", "csrf-value")
        return response

    async def asset(request):
        return PlainTextResponse("asset", headers={"cache-control": "public, max-age=31536000"})

    async def socket(websocket):
        await websocket.accept()
        await websocket.send_text("connected")
        await websocket.close()

    return TestClient(Starlette(routes=[
        Route(f"/{prefix}/" if prefix else "/", document),
        Route("/static/app.js", asset),
        WebSocketRoute("/_stcore/stream", socket),
    ], middleware=[Middleware(StartupAppearanceMiddleware)]))


def test_initial_document_and_cached_refresh_receive_early_style():
    with client() as browser:
        for headers in ({}, {"If-None-Match": '"old-shell"', "If-Modified-Since": "Wed, 02 Dec 2026 00:00:00 GMT"}):
            response = browser.get("/", headers=headers)
            assert response.status_code == 200
            assert response.content.index(STARTUP_STYLE) < response.content.index(b"<script")
            assert b"<body>" + STARTUP_BODY in response.content
            assert b'role="status"' in STARTUP_BODY
            assert b'aria-hidden="true" inert' in STARTUP_BODY
            assert FAVICON_HREF.encode() in response.content
            assert b"<title>RetailPulse | Retail Sales Intelligence</title>" in response.content
            assert int(response.headers["content-length"]) == len(response.content)
            assert response.headers["cache-control"] == "no-store"
            assert "etag" not in response.headers
            assert "last-modified" not in response.headers
            assert response.cookies["session"] == "session-value"
            assert response.cookies["csrf"] == "csrf-value"


def test_assets_and_websockets_pass_through():
    with client() as browser:
        response = browser.get("/static/app.js")
        assert response.text == "asset"
        assert response.headers["cache-control"] == "public, max-age=31536000"
        with browser.websocket_connect("/_stcore/stream") as socket:
            assert socket.receive_text() == "connected"


def test_configured_base_path(monkeypatch):
    monkeypatch.setattr("src.startup.config.get_option", lambda name: "retailpulse")
    with client("retailpulse") as browser:
        assert STARTUP_STYLE in browser.get("/retailpulse/").content
        assert browser.get("/retailpulse/favicon.png").content == FAVICON_PATH.read_bytes()


def test_favicon_and_framework_fallback_serve_the_brand_asset_before_python_runs():
    with client() as browser:
        for url in ("/favicon.png", FAVICON_HREF.removeprefix(".")):
            response = browser.get(url)
            assert response.status_code == 200
            assert response.headers["content-type"] == "image/png"
            assert response.content == FAVICON_PATH.read_bytes()
            assert response.headers["cache-control"] == "no-cache"


def test_frontend_assets_load_once_in_the_document_before_streamlit():
    with client() as browser:
        response = browser.get("/")
        for name in FRONTEND_ASSETS:
            href = f'./retailpulse-assets/{name}?v='
            assert response.text.count(href) == 1
            assert response.text.index(href) < response.text.index('src="app.js"')
        assert response.text.count('<script defer src="./retailpulse-assets/') == 3


def test_frontend_asset_routes_preserve_bytes_type_and_base_path(monkeypatch):
    monkeypatch.setattr("src.startup.config.get_option", lambda name: "retailpulse")
    with client("retailpulse") as browser:
        for name, media_type in FRONTEND_ASSETS.items():
            response = browser.get(f"/retailpulse/retailpulse-assets/{name}")
            assert response.status_code == 200
            assert response.content == (ASSETS / name).read_bytes()
            assert response.headers["content-type"].startswith(media_type)
            assert browser.head(f"/retailpulse/retailpulse-assets/{name}").content == b""
        assert browser.get("/retailpulse/retailpulse-assets/retailpulse-logo.png").status_code == 404
        assert browser.get("/retailpulse/retailpulse-assets/../dashboard.py").status_code == 404
