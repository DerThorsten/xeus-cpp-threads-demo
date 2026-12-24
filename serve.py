"""Serve dist/ on http://localhost:8000 with the headers threads need."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()


print("http://localhost:8000")
ThreadingHTTPServer(("localhost", 8000), partial(Handler, directory="dist")).serve_forever()
