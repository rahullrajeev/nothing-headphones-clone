"""Local newsletter demo. Run with Python 3; no dependencies required."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs
import sqlite3
import re
import os

ROOT = Path(__file__).resolve().parent
# Store addresses outside the public website directory.
DB = ROOT.parent / 'nothing-newsletter.sqlite3'

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split('?')[0].endswith(('.py', '.sqlite3')):
            self.send_error(404)
            return
        super().do_GET()

    def do_POST(self):
        if self.path != '/subscribe':
            self.send_error(404)
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 4096:
                raise ValueError()
            fields = parse_qs(self.rfile.read(size).decode('utf-8'))
            email = fields.get('email', [''])[0].strip().lower()
            if len(email) > 254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or fields.get('consent') != ['yes']:
                raise ValueError()
        except (ValueError, UnicodeError):
            self.send_error(400, 'Valid email and consent required')
            return
        with sqlite3.connect(DB) as db:
            db.execute('CREATE TABLE IF NOT EXISTS subscribers (email TEXT PRIMARY KEY, subscribed_at TEXT DEFAULT CURRENT_TIMESTAMP)')
            db.execute('INSERT OR IGNORE INTO subscribers(email) VALUES (?)', (email,))
        self.send_response(303)
        self.send_header('Location', '/thanks.html')
        self.end_headers()

if __name__ == '__main__':
    os.chdir(ROOT)
    print('Open http://127.0.0.1:8000')
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
