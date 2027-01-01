import argparse
import json
import sqlite3
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from database import ROOT
from storage import Store

FILES = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
         "/languages.js": ("languages.js", "text/javascript"),
         "/reports.js": ("reports.js", "text/javascript"), "/planning.js": ("planning.js", "text/javascript"), "/manage.js": ("manage.js", "text/javascript"), "/app.js": ("app.js", "text/javascript")}


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, status=200, mime="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_app(self):
        host = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get("Host") != host or self.headers.get("Origin", "http://" + host) != "http://" + host:
            return self.reply({"error": "Use the local app address."}, 403)
        url = urlsplit(self.path)
        if self.command == "GET" and url.path in FILES:
            name, mime = FILES[url.path]
            return self.reply((ROOT / "web" / name).read_bytes(), mime=mime)
        if url.path != "/api":
            return self.reply({}, 404)
        try:
            if self.command == "POST":
                size = int(self.headers.get("Content-Length", 0))
                if not 0 < size <= 3000000 or self.headers.get_content_type() != "application/json":
                    return self.reply({"error": "Send JSON under 3 MB. Save large receipts in separate requests."}, 400)
                self.server.store.write(**json.loads(self.rfile.read(size)))
                result = {"ok": True}
            elif "receipt" in parse_qs(url.query):
                result = self.server.store.receipt(int(parse_qs(url.query)["receipt"][0]))
            else:
                result = self.server.store.read(**{k: v[0] for k, v in parse_qs(url.query).items()})
        except sqlite3.IntegrityError:
            return self.reply({"error": "Check for an existing account with this name."}, 409)
        except (AttributeError, KeyError, TypeError, OverflowError, sqlite3.ProgrammingError):
            return self.reply({"error": "Check the fields and try again."}, 400)
        except ValueError as exc:
            return self.reply({"error": str(exc)}, 400)
        except (OSError, sqlite3.Error):
            return self.reply({"error": "Database unavailable. Please retry."}, 503)
        self.reply(result)

    do_GET = do_POST = handle_app


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--migrate-only", action="store_true", help="Upgrade and verify all currencies, then exit")
    args = parser.parse_args()
    if not all(hasattr(sqlite3.Connection, method) for method in ("serialize", "deserialize")) or sqlite3.sqlite_version_info < (3,37):
        parser.error("Use Python 3.12+ with SQLite 3.37+ and sqlite3 serialization support.")
    folder = ROOT / "data"
    key_dir = None
    if sys.platform == "linux":
        folder = Path.home() / ".local" / "share" / "asset-tracker"
        key_dir = Path.home() / ".config" / "asset-tracker"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / ("demo.sqlite" if args.demo else "personal.sqlite")
    port = 8766 if args.demo else 8765
    with ThreadingHTTPServer(("127.0.0.1", port), Handler, bind_and_activate=not args.migrate_only) as server:
        try:
            server.store = Store(path, args.demo, key_dir=key_dir)
            if args.migrate_only:
                codes = server.store.verify_currencies()
                print(f"Verified encrypted storage for {path.name} ({', '.join(codes)})")
                raise SystemExit(0)
        except (RuntimeError, ValueError, OSError, sqlite3.Error) as exc:
            parser.error(str(exc))
        print(f"Open http://127.0.0.1:{server.server_port}/  ({path.name})", flush=True)
        server.serve_forever()
