from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
import sqlite3
import json
from pathlib import Path

DB = Path(__file__).parent / "tasks.db"
HOST = "0.0.0.0"
PORT = 8000


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER DEFAULT 0
            )
        """)


class APIHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            raise ValueError("Data JSON wajib diisi")
        data = json.loads(self.rfile.read(length))
        if not isinstance(data, dict):
            raise ValueError("Data harus berbentuk objek JSON")
        return data

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/health":
            self.send_json(200, {"status": "API aktif"})
            return

        if path == "/tasks":
            with sqlite3.connect(DB) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    "SELECT * FROM tasks"
                ).fetchall()

            self.send_json(200, {"tasks": [dict(row) for row in rows]})
            return

        if path.startswith("/tasks/"):
            try:
                task_id = int(path.split("/")[-1])
            except ValueError:
                self.send_json(400, {"error": "ID tidak valid"})
                return

            with sqlite3.connect(DB) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute(
                    "SELECT * FROM tasks WHERE id = ?",
                    (task_id,)
                ).fetchone()

            if row is None:
                self.send_json(404, {"error": "Data tidak ditemukan"})
            else:
                self.send_json(200, {"task": dict(row)})
            return

        self.send_json(404, {"error": "Endpoint tidak ditemukan"})

    def do_POST(self):
        if urlparse(self.path).path != "/tasks":
            self.send_json(404, {"error": "Endpoint tidak ditemukan"})
            return

        try:
            data = self.read_json()
            title = data.get("title")

            if not isinstance(title, str) or not title.strip():
                raise ValueError("Judul tugas wajib diisi")

            with sqlite3.connect(DB) as conn:
                cur = conn.execute(
                    "INSERT INTO tasks (title) VALUES (?)",
                    (title.strip(),)
                )
                task_id = cur.lastrowid

            self.send_json(201, {
                "message": "Data berhasil ditambahkan",
                "id": task_id
            })

        except (ValueError, json.JSONDecodeError) as e:
            self.send_json(400, {"error": str(e)})

    def do_DELETE(self):
        path = urlparse(self.path).path

        try:
            task_id = int(path.split("/")[-1])
            with sqlite3.connect(DB) as conn:
                cur = conn.execute(
                    "DELETE FROM tasks WHERE id = ?",
                    (task_id,)
                )

            if cur.rowcount == 0:
                self.send_json(404, {"error": "Data tidak ditemukan"})
            else:
                self.send_json(200, {"message": "Data berhasil dihapus"})

        except ValueError:
            self.send_json(400, {"error": "ID tidak valid"})


if __name__ == "__main__":
    init_db()
    print(f"Backend API berjalan pada port {PORT}")
    HTTPServer((HOST, PORT), APIHandler).serve_forever()
