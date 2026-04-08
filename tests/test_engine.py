from __future__ import annotations

import gzip
import shutil
import threading
import time
import unittest
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from multi_agent_search.engine import CrawlerEngine


PAGES = {
    "/": """
        <html>
          <head><title>Alpha Root</title></head>
          <body>
            alpha alpha beta
            <a href="/docs">docs</a>
            <a href="/slow">slow</a>
            <a href="/dup-a">dup-a</a>
            <a href="/dup-b">dup-b</a>
          </body>
        </html>
    """,
    "/docs": """
        <html>
          <head><title>Beta Docs</title></head>
          <body>
            beta beta beta gamma
            <a href="/deep">deep</a>
            <a href="/shared">shared</a>
          </body>
        </html>
    """,
    "/deep": """
        <html>
          <head><title>Gamma Deep</title></head>
          <body>
            deepmarker gamma alpha
          </body>
        </html>
    """,
    "/slow": """
        <html>
          <head><title>Slow Delta</title></head>
          <body>
            alpha slowtoken
          </body>
        </html>
    """,
    "/dup-a": """
        <html>
          <head><title>Branch A</title></head>
          <body>
            branch a
            <a href="/shared">shared</a>
          </body>
        </html>
    """,
    "/dup-b": """
        <html>
          <head><title>Branch B</title></head>
          <body>
            branch b
            <a href="/shared">shared</a>
          </body>
        </html>
    """,
    "/shared": """
        <html>
          <head><title>Shared Page</title></head>
          <body>
            beta common shared
          </body>
        </html>
    """,
    "/origin-a": """
        <html>
          <head><title>Origin A</title></head>
          <body>
            origin a
            <a href="/shared">shared</a>
          </body>
        </html>
    """,
    "/origin-b": """
        <html>
          <head><title>Origin B</title></head>
          <body>
            origin b
            <a href="/shared">shared</a>
          </body>
        </html>
    """,
    "/queue-root": """
        <html>
          <head><title>Queue Root</title></head>
          <body>
            queue root
            <a href="/q1">q1</a>
            <a href="/q2">q2</a>
            <a href="/q3">q3</a>
            <a href="/q4">q4</a>
          </body>
        </html>
    """,
    "/q1": """
        <html><head><title>Queue One</title></head><body>queue one</body></html>
    """,
    "/q2": """
        <html><head><title>Queue Two</title></head><body>queue two</body></html>
    """,
    "/q3": """
        <html><head><title>Queue Three</title></head><body>queue three</body></html>
    """,
    "/q4": """
        <html><head><title>Queue Four</title></head><body>queue four</body></html>
    """,
}


class PageHandler(BaseHTTPRequestHandler):
    request_counts: dict[str, int] = {}
    request_lock = threading.Lock()

    def do_GET(self) -> None:
        body = PAGES.get(self.path)
        if body is None:
            self.send_response(404)
            self.end_headers()
            return

        with self.request_lock:
            self.request_counts[self.path] = self.request_counts.get(self.path, 0) + 1

        if self.path == "/shared":
            time.sleep(0.35)
        if self.path == "/slow":
            time.sleep(1.0)
        if self.path in {"/q1", "/q2", "/q3", "/q4"}:
            time.sleep(0.5)

        encoded = gzip.compress(body.encode("utf-8"))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args) -> None:
        return


class EngineTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), PageHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self) -> None:
        temp_root = Path(__file__).resolve().parents[1] / "data" / "testdbs"
        temp_root.mkdir(parents=True, exist_ok=True)
        self.db_path = str(temp_root / f"{uuid.uuid4().hex}.db")
        self.engine = CrawlerEngine(db_path=self.db_path)
        with PageHandler.request_lock:
            PageHandler.request_counts = {}

    def tearDown(self) -> None:
        self.engine.close()
        db_path = Path(self.db_path)
        for path in [db_path, db_path.with_suffix(".db-wal"), db_path.with_suffix(".db-shm")]:
            if path.exists():
                path.unlink()
        temp_root = db_path.parent
        if temp_root.exists() and not any(temp_root.iterdir()):
            shutil.rmtree(temp_root)

    def wait_for_job(self, job_id: str, timeout: float = 8.0) -> dict:
        deadline = time.time() + timeout
        while time.time() < deadline:
            snapshot = self.engine.get_job_snapshot(job_id)
            if snapshot and snapshot["status"] == "completed":
                return snapshot
            time.sleep(0.05)
        self.fail(f"job {job_id} did not complete")

    def test_exact_depth_limit(self) -> None:
        origin = f"http://127.0.0.1:{self.port}/"
        job = self.engine.start_job(origin=origin, max_depth=1, rate_limit=20, queue_capacity=10, worker_count=2)
        snapshot = self.wait_for_job(job["job_id"])
        self.assertGreaterEqual(snapshot["pages_indexed"], 4)

        results = self.engine.search("deepmarker")
        triples = {(item.relevant_url, item.origin_url, item.depth) for item in results}
        self.assertNotIn((f"http://127.0.0.1:{self.port}/deep", origin, 2), triples)

    def test_duplicate_fetch_is_prevented_across_concurrent_jobs(self) -> None:
        origin_a = f"http://127.0.0.1:{self.port}/origin-a"
        origin_b = f"http://127.0.0.1:{self.port}/origin-b"

        job_a = self.engine.start_job(origin=origin_a, max_depth=1, rate_limit=20, queue_capacity=10, worker_count=2)
        job_b = self.engine.start_job(origin=origin_b, max_depth=1, rate_limit=20, queue_capacity=10, worker_count=2)

        self.wait_for_job(job_a["job_id"])
        self.wait_for_job(job_b["job_id"])

        with PageHandler.request_lock:
            self.assertEqual(PageHandler.request_counts.get("/shared"), 1)

        results = self.engine.search("common")
        triples = {(item.relevant_url, item.origin_url, item.depth) for item in results}
        shared_url = f"http://127.0.0.1:{self.port}/shared"
        self.assertIn((shared_url, origin_a, 1), triples)
        self.assertIn((shared_url, origin_b, 1), triples)

    def test_ranking_and_result_shape(self) -> None:
        origin = f"http://127.0.0.1:{self.port}/"
        job = self.engine.start_job(origin=origin, max_depth=2, rate_limit=20, queue_capacity=10, worker_count=3)
        self.wait_for_job(job["job_id"])

        results = self.engine.search("beta")
        self.assertTrue(results)
        top = results[0]
        self.assertEqual(top.relevant_url, f"http://127.0.0.1:{self.port}/docs")
        self.assertEqual(top.origin_url, origin)
        self.assertEqual(top.depth, 1)
        self.assertGreater(top.score, 0)

    def test_search_works_while_indexing_is_active(self) -> None:
        origin = f"http://127.0.0.1:{self.port}/"
        job = self.engine.start_job(origin=origin, max_depth=1, rate_limit=20, queue_capacity=10, worker_count=1)

        deadline = time.time() + 5.0
        found_live_result = False
        while time.time() < deadline:
            snapshot = self.engine.get_job_snapshot(job["job_id"])
            results = self.engine.search("alpha")
            if snapshot and snapshot["status"] == "running" and any(item.relevant_url == origin for item in results):
                found_live_result = True
                break
            time.sleep(0.05)

        self.assertTrue(found_live_result)
        self.wait_for_job(job["job_id"])
        final_results = self.engine.search("slowtoken")
        self.assertTrue(any(item.relevant_url.endswith("/slow") for item in final_results))

    def test_rate_backpressure_is_visible_in_status(self) -> None:
        origin = f"http://127.0.0.1:{self.port}/"
        job = self.engine.start_job(origin=origin, max_depth=1, rate_limit=0.5, queue_capacity=10, worker_count=1)

        deadline = time.time() + 5.0
        backpressure_seen = False
        while time.time() < deadline:
            status = self.engine.global_status()
            snapshot = self.engine.get_job_snapshot(job["job_id"])
            if status["backpressure_active"] and snapshot and snapshot["rate_backpressure_count"] > 0:
                backpressure_seen = True
                break
            time.sleep(0.05)

        self.assertTrue(backpressure_seen)
        self.wait_for_job(job["job_id"], timeout=12.0)

    def test_queue_backpressure_is_visible_in_status(self) -> None:
        origin = f"http://127.0.0.1:{self.port}/queue-root"
        job = self.engine.start_job(origin=origin, max_depth=1, rate_limit=20, queue_capacity=1, worker_count=1)

        deadline = time.time() + 5.0
        queue_pressure_seen = False
        while time.time() < deadline:
            snapshot = self.engine.get_job_snapshot(job["job_id"])
            if snapshot and (
                snapshot["queue_backpressure_count"] > 0 or snapshot["queue_backpressure_active"]
            ):
                queue_pressure_seen = True
                break
            time.sleep(0.05)

        self.assertTrue(queue_pressure_seen)
        self.wait_for_job(job["job_id"], timeout=12.0)

    def test_persistence_reloads_searchable_pages(self) -> None:
        origin = f"http://127.0.0.1:{self.port}/"
        job = self.engine.start_job(origin=origin, max_depth=1, rate_limit=20, queue_capacity=10, worker_count=2)
        self.wait_for_job(job["job_id"])
        self.engine.close()

        reloaded = CrawlerEngine(db_path=self.db_path)
        try:
            results = reloaded.search("beta")
            self.assertTrue(any(item.relevant_url.endswith("/docs") for item in results))
        finally:
            reloaded.close()
            self.engine = CrawlerEngine(db_path=self.db_path)


if __name__ == "__main__":
    unittest.main()
