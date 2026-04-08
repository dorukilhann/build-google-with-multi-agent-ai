from __future__ import annotations

import gzip
import json
import shutil
import threading
import time
import unittest
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

from multi_agent_search.engine import CrawlerEngine
from multi_agent_search.web import make_handler


PAGES = {
    "/": """
        <html>
          <head><title>Home Root</title></head>
          <body>
            alpha beta
            <a href="/docs">docs</a>
          </body>
        </html>
    """,
    "/docs": """
        <html>
          <head><title>Beta Docs</title></head>
          <body>
            beta beta beta
          </body>
        </html>
    """,
}


class PageHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = PAGES.get(self.path)
        if body is None:
            self.send_response(404)
            self.end_headers()
            return
        encoded = gzip.compress(body.encode("utf-8"))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args) -> None:
        return


class WebTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.page_server = ThreadingHTTPServer(("127.0.0.1", 0), PageHandler)
        cls.page_port = cls.page_server.server_address[1]
        cls.page_thread = threading.Thread(target=cls.page_server.serve_forever, daemon=True)
        cls.page_thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.page_server.shutdown()
        cls.page_server.server_close()
        cls.page_thread.join(timeout=2)

    def setUp(self) -> None:
        temp_root = Path(__file__).resolve().parents[1] / "data" / "webtestdbs"
        temp_root.mkdir(parents=True, exist_ok=True)
        self.db_path = str(temp_root / f"{uuid.uuid4().hex}.db")
        self.engine = CrawlerEngine(db_path=self.db_path)
        self.api_server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.engine))
        self.api_port = self.api_server.server_address[1]
        self.api_thread = threading.Thread(target=self.api_server.serve_forever, daemon=True)
        self.api_thread.start()

    def tearDown(self) -> None:
        self.api_server.shutdown()
        self.api_server.server_close()
        self.api_thread.join(timeout=2)
        self.engine.close()
        db_path = Path(self.db_path)
        for path in [db_path, db_path.with_suffix(".db-wal"), db_path.with_suffix(".db-shm")]:
            if path.exists():
                path.unlink()
        temp_root = db_path.parent
        if temp_root.exists() and not any(temp_root.iterdir()):
            shutil.rmtree(temp_root)

    def test_api_index_search_and_job_status(self) -> None:
        origin = f"http://127.0.0.1:{self.page_port}/"
        payload = json.dumps(
            {
                "origin": origin,
                "max_depth": 1,
                "queue_capacity": 10,
                "rate_limit": 20,
                "worker_count": 2,
            }
        ).encode("utf-8")
        request = Request(
            f"http://127.0.0.1:{self.api_port}/api/index",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=2) as response:
            job = json.loads(response.read().decode("utf-8"))

        deadline = time.time() + 5.0
        status_payload = {}
        while time.time() < deadline:
            with urlopen(f"http://127.0.0.1:{self.api_port}/api/status", timeout=2) as response:
                status_payload = json.loads(response.read().decode("utf-8"))
            if status_payload["jobs"] and status_payload["jobs"][0]["status"] == "completed":
                break
            time.sleep(0.05)

        self.assertTrue(status_payload["jobs"])
        self.assertEqual(status_payload["jobs"][0]["job_id"], job["job_id"])
        self.assertGreaterEqual(status_payload["pages_indexed"], 2)

        with urlopen(f"http://127.0.0.1:{self.api_port}/api/search?q=beta", timeout=2) as response:
            search_payload = json.loads(response.read().decode("utf-8"))
        self.assertEqual(search_payload["results"][0]["relevant_url"], f"http://127.0.0.1:{self.page_port}/docs")

        with urlopen(f"http://127.0.0.1:{self.api_port}/api/jobs/{job['job_id']}", timeout=2) as response:
            job_payload = json.loads(response.read().decode("utf-8"))
        self.assertEqual(job_payload["job"]["job_id"], job["job_id"])
        self.assertTrue(job_payload["logs"])


if __name__ == "__main__":
    unittest.main()
