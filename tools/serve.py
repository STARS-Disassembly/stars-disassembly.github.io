#!/usr/bin/env python3
"""Preview the page on http://127.0.0.1:8000 (or the port given), with byte ranges so that videos can seek."""
import re, sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        m, path = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")), Path(self.translate_path(self.path))
        self.left = None
        if not m or not path.is_file():
            return super().send_head()
        size = path.stat().st_size
        a, b = int(m[1]), min(int(m[2] or size - 1), size - 1)
        if a > b:
            self.send_error(416)
            return None
        f = path.open("rb")
        f.seek(a)
        self.left = b - a + 1
        self.send_response(206)
        for k, v in (("Content-Type", self.guess_type(str(path))), ("Accept-Ranges", "bytes"), ("Content-Range", f"bytes {a}-{b}/{size}"), ("Content-Length", str(self.left))):
            self.send_header(k, v)
        self.end_headers()
        return f

    def copyfile(self, source, outputfile):
        try:
            if self.left is None:
                return super().copyfile(source, outputfile)
            while self.left > 0 and (part := source.read(min(65536, self.left))):
                outputfile.write(part)
                self.left -= len(part)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
print(f"http://127.0.0.1:{port}")
ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(Path(__file__).resolve().parent.parent))).serve_forever()
