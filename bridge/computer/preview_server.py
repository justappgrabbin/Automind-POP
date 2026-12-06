from __future__ import annotations

import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class PreviewHandler(SimpleHTTPRequestHandler):
    """Serve a built frontend locally, with a conservative SPA fallback."""

    def send_head(self):  # type: ignore[override]
        requested = Path(self.translate_path(self.path))
        final_name = self.path.split("?", 1)[0].split("#", 1)[0].rstrip("/").rsplit("/", 1)[-1]
        if not requested.exists() and "." not in final_name:
            self.path = "/index.html"
        return super().send_head()

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()


def main() -> None:
    parser = argparse.ArgumentParser(description="Owner-approved built application preview")
    parser.add_argument("--root", required=True)
    parser.add_argument("--port", required=True, type=int)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if not (root / "index.html").is_file():
        raise SystemExit(f"Preview entry point is missing: {root / 'index.html'}")

    def handler(*items, **keywords):
        return PreviewHandler(*items, directory=str(root), **keywords)

    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"APPLICATION_PREVIEW_READY root={root} port={args.port}", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
