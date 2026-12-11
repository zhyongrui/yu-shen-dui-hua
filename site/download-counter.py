#!/usr/bin/env python3
import fcntl
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


SKILL_PATH = Path("/var/www/yushenduihua-site/skill/SKILL.md")
COUNT_PATH = Path("/var/lib/yushenduihua/download-count")


def current_count():
    try:
        fd = os.open(COUNT_PATH, os.O_RDONLY)
    except FileNotFoundError:
        return 0
    try:
        fcntl.flock(fd, fcntl.LOCK_SH)
        raw = os.read(fd, 64)
        return int(raw.decode("ascii").strip() or "0")
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def record_download():
    fd = os.open(COUNT_PATH, os.O_CREAT | os.O_RDWR, 0o640)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.lseek(fd, 0, os.SEEK_SET)
        raw = os.read(fd, 64)
        count = int(raw.decode("ascii").strip() or "0") + 1
        os.lseek(fd, 0, os.SEEK_SET)
        os.ftruncate(fd, 0)
        os.write(fd, str(count).encode("ascii"))
        os.fsync(fd)
        return count
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        return

    def handle_error(self, _request, _client_address):
        return

    def send_body(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_HEAD(self):
        self.handle_get()

    def do_GET(self):
        self.handle_get()

    def handle_get(self):
        path = urlsplit(self.path).path
        if path == "/skill/SKILL.md":
            try:
                body = SKILL_PATH.read_bytes()
            except OSError:
                self.send_body(404, "text/plain; charset=utf-8", b"Not found\n")
                return

            if self.command == "GET":
                try:
                    record_download()
                except (OSError, ValueError):
                    pass
            self.send_body(200, "text/markdown; charset=utf-8", body)
            return

        if path == "/api/download-count":
            body = json.dumps({"count": current_count()}, separators=(",", ":")).encode("utf-8")
            self.send_body(200, "application/json; charset=utf-8", body)
            return

        self.send_body(404, "text/plain; charset=utf-8", b"Not found\n")


ThreadingHTTPServer(("127.0.0.1", 4181), Handler).serve_forever()
