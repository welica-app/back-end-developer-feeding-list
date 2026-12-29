"""The server. It takes a request from the page and sends a reply."""
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import feeding

HERE = Path(__file__).resolve().parent


def open_park(folder=HERE):
    """Build the database in memory from the SQL files. It is new each time."""
    db = sqlite3.connect(":memory:")
    for name in ("park.sql", "from_tomorrow.sql"):
        if (folder / name).exists():
            db.executescript((folder / name).read_text(encoding="utf-8"))
    return db


def answer(db, path):
    """Take the path of a request. Return the status code and the reply."""
    route, _, question = path.partition("?")
    if route == "/api/list":
        return list_of_day(db, question)
    return 404, {"error": "There is no such address."}


def list_of_day(db, question):
    """The question is the text after the question mark, such as day=Thu."""
    day = question.replace("day=", "")
    if day not in feeding.DAYS:
        return 400, {"error": "This day does not exist. Use Mon, Tue, Wed, Thu, Fri, Sat or Sun."}
    return 200, {"day": day, "lines": feeding.morning_list(db, day)}


class Handler(BaseHTTPRequestHandler):
    """Python calls do_GET each time the browser asks for something."""

    def do_GET(self):
        if self.path == "/":
            self.send(200, "text/html", (HERE / "page.html").read_bytes())
        else:
            status, reply = answer(open_park(), self.path)
            self.send(status, "application/json", json.dumps(reply).encode())

    def send(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)


def serve():
    """Start the server on this computer only, until you press Ctrl and C."""
    try:
        server = HTTPServer(("127.0.0.1", 8000), Handler)
    except OSError:  # another program already uses this number
        server = HTTPServer(("127.0.0.1", 0), Handler)
    print(f"Open this address in your browser: http://127.0.0.1:{server.server_port}", flush=True)
    print("To stop the server, press Ctrl and C here.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nThe server has stopped.")
