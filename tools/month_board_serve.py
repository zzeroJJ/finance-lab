#!/usr/bin/env python3
"""요청마다 원 파일을 다시 읽어 월 보드를 준다. 첨부 HTML은 이 서버가 아니다."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import runpy
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PORT = 8765


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        runpy.run_path(str(REPO / "tools" / "month_board_draft.py"), run_name="__main__")
        body = (REPO / "knowledge" / "cross" / "month-board.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
