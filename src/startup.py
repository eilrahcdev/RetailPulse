"""Show RetailPulse's startup skeleton before Streamlit or dashboard code loads."""

from pathlib import Path
from hashlib import sha256

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import FileResponse, Response
from streamlit import config


ASSETS = Path(__file__).resolve().parents[1] / "assets"
FAVICON_PATH = ASSETS / "retailpulse-logo.png"
FAVICON_HREF = f"./retailpulse-favicon.png?v={sha256(FAVICON_PATH.read_bytes()).hexdigest()[:12]}"
FAVICON_SCRIPT = b"<script>" + (ASSETS / "favicon.js").read_bytes() + b"</script>"
STARTUP_STYLE = b'<style id="retailpulse-startup">' + (ASSETS / "startup.css").read_bytes() + b"</style>"
STARTUP_BODY = (ASSETS / "startup.html").read_bytes() + b"<script>" + (ASSETS / "startup.js").read_bytes() + b"</script>"
FRONTEND_ASSETS = {
    "styles.css": "text/css",
    "page-flow.js": "text/javascript",
    "motion.js": "text/javascript",
    "loading.js": "text/javascript",
}


def frontend_head():
    tags = []
    for name in FRONTEND_ASSETS:
        version = sha256((ASSETS / name).read_bytes()).hexdigest()[:12]
        href = f"./retailpulse-assets/{name}?v={version}"
        tags.append(f'<link rel="stylesheet" href="{href}">' if name.endswith(".css")
                    else f'<script defer src="{href}"></script>')
    return "".join(tags).encode()


class StartupAppearanceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        prefix = config.get_option("server.baseUrlPath").strip("/")
        document_path = f"/{prefix}" if prefix else ""
        for name, media_type in FRONTEND_ASSETS.items():
            if request.method in {"GET", "HEAD"} and request.url.path == f"{document_path}/retailpulse-assets/{name}":
                return FileResponse(ASSETS / name, media_type=media_type, headers={"Cache-Control": "no-cache"})
        if request.method in {"GET", "HEAD"} and request.url.path in {
            f"{document_path}/favicon.png", f"{document_path}/retailpulse-favicon.png",
        }:
            return FileResponse(FAVICON_PATH, media_type="image/png", headers={"Cache-Control": "no-cache"})
        if request.method != "GET" or request.url.path.rstrip("/") != document_path:
            return await call_next(request)

        # A cached, unstyled document must not survive the first refresh after upgrading.
        request.scope["headers"] = [
            (name, value) for name, value in request.scope["headers"]
            if name.lower() not in {b"if-none-match", b"if-modified-since"}
        ]
        response = await call_next(request)
        if response.status_code != 200 or "text/html" not in response.headers.get("content-type", ""):
            return response
        if response.headers.get("content-encoding"):
            return response

        body = b"".join([chunk async for chunk in response.body_iterator])
        body = body.replace(b'href="./favicon.png"', f'type="image/png" href="{FAVICON_HREF}"'.encode(), 1)
        body = body.replace(b"<title>Streamlit</title>", b"<title>RetailPulse | Retail Sales Intelligence</title>", 1)
        body = body.replace(b"<script", STARTUP_STYLE + FAVICON_SCRIPT + frontend_head() + b"<script", 1)
        body = body.replace(b"<body>", b"<body>" + STARTUP_BODY, 1)
        result = Response(body, background=response.background)
        result.raw_headers.extend(
            (name, value) for name, value in response.raw_headers
            if name.lower() not in {b"content-length", b"etag", b"last-modified", b"cache-control"}
        )
        result.headers["cache-control"] = "no-store"
        return result
