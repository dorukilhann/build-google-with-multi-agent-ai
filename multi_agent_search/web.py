from __future__ import annotations

import argparse
import html
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .engine import CrawlerEngine


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = str(BASE_DIR / "data" / "crawler.db")


PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Project2 Search Lab</title>
  <style>
    :root {{
      --ink: #0f2233;
      --ink-soft: #51606f;
      --panel: rgba(255, 255, 255, 0.9);
      --line: rgba(15, 34, 51, 0.12);
      --accent: #126e5a;
      --shadow: 0 18px 48px rgba(15, 34, 51, 0.12);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      font-family: "Trebuchet MS", "Segoe UI", sans-serif;
      min-height: 100vh;
      background:
        radial-gradient(circle at top right, rgba(244, 185, 66, 0.18), transparent 30%),
        linear-gradient(135deg, #eef3ef 0%, #e0ecf3 55%, #f5efe0 100%);
    }}
    a {{ color: var(--accent); }}
    .shell {{
      width: min(1160px, calc(100vw - 32px));
      margin: 28px auto 40px;
    }}
    .hero {{
      background: linear-gradient(140deg, rgba(255,255,255,0.95), rgba(244,185,66,0.12));
      border: 1px solid var(--line);
      border-radius: 26px;
      padding: 28px;
      box-shadow: var(--shadow);
    }}
    h1 {{
      margin: 0 0 10px;
      font-size: clamp(2rem, 4vw, 3.6rem);
      letter-spacing: -0.04em;
    }}
    .lede {{
      margin: 0;
      color: var(--ink-soft);
      max-width: 68ch;
    }}
    nav {{
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      margin-top: 20px;
    }}
    nav a {{
      text-decoration: none;
      padding: 10px 14px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: rgba(255,255,255,0.72);
    }}
    .grid {{
      margin-top: 22px;
      display: grid;
      gap: 20px;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 22px;
      padding: 22px;
      box-shadow: var(--shadow);
      backdrop-filter: blur(8px);
    }}
    h2 {{ margin-top: 0; }}
    form {{ display: grid; gap: 12px; }}
    label {{ display: grid; gap: 6px; }}
    input {{
      width: 100%;
      padding: 12px 14px;
      border-radius: 14px;
      border: 1px solid var(--line);
      background: rgba(255,255,255,0.98);
      font: inherit;
      color: inherit;
    }}
    button {{
      border: none;
      padding: 12px 16px;
      border-radius: 999px;
      background: linear-gradient(135deg, var(--accent), #189e80);
      color: white;
      font: inherit;
      font-weight: 700;
      cursor: pointer;
    }}
    code {{
      background: rgba(15, 34, 51, 0.08);
      border-radius: 8px;
      padding: 2px 6px;
    }}
    .stats {{
      display: grid;
      gap: 12px;
      grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
      margin-top: 14px;
    }}
    .stat {{
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 14px;
      background: rgba(255,255,255,0.74);
    }}
    .stat strong {{
      display: block;
      font-size: 1.4rem;
      margin-bottom: 4px;
    }}
    .muted {{ color: var(--ink-soft); }}
    .results {{
      display: grid;
      gap: 14px;
      margin-top: 14px;
    }}
    .result {{
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 14px;
      background: rgba(255,255,255,0.8);
    }}
    .job-grid {{
      display: grid;
      gap: 10px;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      margin-top: 10px;
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      padding: 6px 10px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: rgba(255,255,255,0.76);
    }}
    .badge.live {{
      color: var(--accent);
      font-weight: 700;
    }}
    .flash {{
      min-height: 24px;
      margin-top: 12px;
      color: var(--ink-soft);
    }}
    pre {{
      overflow: auto;
      border: 1px solid var(--line);
      padding: 14px;
      border-radius: 16px;
      background: rgba(255,255,255,0.8);
    }}
  </style>
</head>
<body>
  <main class="shell">
    <section class="hero">
      <h1>Project2 Search Lab</h1>
      <p class="lede">A localhost crawler and live search system built for bounded concurrency, observable back pressure, and search results that appear while indexing is still running.</p>
      <nav>
        <a href="/">Index</a>
        <a href="/status">Status</a>
        <a href="/search">Search</a>
      </nav>
    </section>
    {body}
  </main>
</body>
</html>
"""


def render_shell(body: str) -> bytes:
    return PAGE_TEMPLATE.format(body=body).encode("utf-8")


def render_home() -> bytes:
    body = """
    <section class="grid">
      <article class="panel">
        <h2>Start Indexing</h2>
        <form id="crawl-form">
          <label>Origin URL
            <input type="url" name="origin" placeholder="https://example.com" required>
          </label>
          <label>Depth k
            <input type="number" name="max_depth" min="0" value="1" required>
          </label>
          <label>Pages per second
            <input type="number" name="rate_limit" min="0.1" step="0.1" value="4">
          </label>
          <label>Queue capacity
            <input type="number" name="queue_capacity" min="1" value="100">
          </label>
          <label>Workers
            <input type="number" name="worker_count" min="1" value="4">
          </label>
          <button type="submit">Start crawl</button>
        </form>
        <div class="flash" id="crawl-flash"></div>
      </article>
      <article class="panel">
        <h2>Global Snapshot</h2>
        <div class="stats" id="global-stats"></div>
        <p class="muted">The state view exposes queue depth, visited count, indexed count, active workers, and whether back pressure is currently being applied.</p>
      </article>
    </section>
    <section class="panel" style="margin-top:20px;">
      <h2>Recent Crawl Jobs</h2>
      <div id="jobs"></div>
    </section>
    <script>
      const crawlForm = document.getElementById('crawl-form');
      const crawlFlash = document.getElementById('crawl-flash');
      async function refreshStatus() {
        const response = await fetch('/api/status');
        const data = await response.json();
        const stats = [
          ['Indexing active', data.indexing_active ? 'yes' : 'no'],
          ['Back pressure', data.backpressure_active ? 'active' : 'idle'],
          ['Visited URLs', data.visited_urls],
          ['Indexed pages', data.pages_indexed],
          ['Failed pages', data.pages_failed],
          ['Global queue', data.queue_depth]
        ];
        document.getElementById('global-stats').innerHTML = stats.map(([label, value]) =>
          `<div class="stat"><strong>${value}</strong><span>${label}</span></div>`
        ).join('');

        document.getElementById('jobs').innerHTML = data.jobs.length
          ? data.jobs.map(job => `
              <div class="result">
                <div><a href="/jobs/${encodeURIComponent(job.job_id)}"><strong>${job.job_id}</strong></a></div>
                <div class="muted">${job.origin_url}</div>
                <div class="job-grid">
                  <div><span class="badge ${job.status === 'running' ? 'live' : ''}">${job.status}</span></div>
                  <div>depth: <code>${job.max_depth}</code></div>
                  <div>discovered: <code>${job.pages_discovered}</code></div>
	                  <div>indexed: <code>${job.pages_indexed}</code></div>
	                  <div>failed: <code>${job.pages_failed || 0}</code></div>
	                  <div>queue: <code>${job.queue_depth || 0}</code></div>
	                  <div>deferred: <code>${job.deferred_tasks || 0}</code></div>
	                </div>
	              </div>
	            `).join('')
          : '<p class="muted">No crawl jobs yet.</p>';
      }

      crawlForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        crawlFlash.textContent = 'Starting crawl...';
        const formData = new FormData(crawlForm);
        const payload = Object.fromEntries(formData.entries());
        payload.max_depth = Number(payload.max_depth);
        payload.rate_limit = Number(payload.rate_limit);
        payload.queue_capacity = Number(payload.queue_capacity);
        payload.worker_count = Number(payload.worker_count);
        const response = await fetch('/api/index', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await response.json();
        if (!response.ok) {
          crawlFlash.textContent = data.error || 'Could not start crawl.';
          return;
        }
        crawlFlash.innerHTML = `Started <a href="/jobs/${encodeURIComponent(data.job_id)}">${data.job_id}</a>`;
        refreshStatus();
      });

      refreshStatus();
      setInterval(refreshStatus, 2000);
    </script>
    """
    return render_shell(body)


def render_status_page() -> bytes:
    body = """
    <section class="panel">
      <h2>Live System State</h2>
      <p class="muted">Search reads a snapshot of the in-memory index while indexing persists new pages in short SQLite WAL transactions.</p>
      <div id="status-root"></div>
    </section>
    <script>
      async function loadStatus() {
        const response = await fetch('/api/status');
        const data = await response.json();
        document.getElementById('status-root').innerHTML = `
          <div class="stats">
            <div class="stat"><strong>${data.indexing_active ? 'yes' : 'no'}</strong><span>Indexing active</span></div>
            <div class="stat"><strong>${data.backpressure_active ? 'yes' : 'no'}</strong><span>Back pressure active</span></div>
            <div class="stat"><strong>${data.queue_depth}</strong><span>Queue depth</span></div>
            <div class="stat"><strong>${data.visited_urls}</strong><span>Visited URLs</span></div>
            <div class="stat"><strong>${data.pages_indexed}</strong><span>Indexed pages</span></div>
            <div class="stat"><strong>${data.pages_failed}</strong><span>Failed pages</span></div>
          </div>
          <div class="results">
            ${
              data.jobs.map(job => `
                <div class="result">
                  <div><a href="/jobs/${encodeURIComponent(job.job_id)}"><strong>${job.job_id}</strong></a></div>
                  <div class="muted">${job.origin_url}</div>
                  <div class="job-grid">
                    <div>status: <code>${job.status}</code></div>
                    <div>depth: <code>${job.max_depth}</code></div>
	                    <div>queue depth: <code>${job.queue_depth || 0}</code></div>
	                    <div>active workers: <code>${job.active_workers || 0}</code></div>
	                    <div>pending shared waits: <code>${job.pending_shared_pages || 0}</code></div>
	                    <div>deferred tasks: <code>${job.deferred_tasks || 0}</code></div>
	                    <div>queue pressure count: <code>${job.queue_backpressure_count || 0}</code></div>
	                    <div>rate pressure count: <code>${job.rate_backpressure_count || 0}</code></div>
	                    <div>queue pressure active: <code>${job.queue_backpressure_active ? 'yes' : 'no'}</code></div>
                    <div>rate pressure active: <code>${job.rate_backpressure_active ? 'yes' : 'no'}</code></div>
                  </div>
                </div>
              `).join('')
            }
          </div>
        `;
      }
      loadStatus();
      setInterval(loadStatus, 2000);
    </script>
    """
    return render_shell(body)


def render_search_page() -> bytes:
    body = """
    <section class="grid">
      <article class="panel">
        <h2>Live Search</h2>
        <form id="search-form">
          <label>Query
            <input type="search" name="q" placeholder="beta docs" required>
          </label>
          <button type="submit">Search</button>
        </form>
        <div class="flash" id="search-meta"></div>
      </article>
      <article class="panel">
        <h2>Ranking Heuristic</h2>
        <p class="muted">Each matching term contributes <code>body_frequency + title_hits * 5 + url_token_hits * 2</code>. Ties prefer lower crawl depth, then URL, then origin URL.</p>
      </article>
    </section>
    <section class="panel" style="margin-top:20px;">
      <h2>Results</h2>
      <div id="search-results" class="results"></div>
    </section>
    <script>
      const searchForm = document.getElementById('search-form');
      const searchMeta = document.getElementById('search-meta');
      const searchResults = document.getElementById('search-results');
      let currentQuery = '';

      async function runSearch(query) {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();
        searchMeta.textContent = `${data.results.length} result(s) for "${data.query}"`;
        searchResults.innerHTML = data.results.length
          ? data.results.map(result => `
              <div class="result">
                <div><strong>${result.title || result.relevant_url}</strong></div>
                <div><a href="${result.relevant_url}" target="_blank" rel="noreferrer">${result.relevant_url}</a></div>
                <div class="job-grid">
                  <div>origin: <code>${result.origin_url}</code></div>
                  <div>depth: <code>${result.depth}</code></div>
                  <div>score: <code>${result.score}</code></div>
                  <div>frequency: <code>${result.frequency}</code></div>
                </div>
              </div>
            `).join('')
          : '<p class="muted">No matching pages are indexed yet. New pages appear here while crawling is still active.</p>';
      }

      searchForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        currentQuery = new FormData(searchForm).get('q');
        runSearch(currentQuery);
      });

      setInterval(() => {
        if (currentQuery) {
          runSearch(currentQuery);
        }
      }, 2000);
    </script>
    """
    return render_shell(body)


def render_job_page(job: dict[str, Any], logs: list[dict[str, str]]) -> bytes:
    job_json = html.escape(json.dumps(job, indent=2))
    log_html = "".join(
        f"<div class='result'><div><strong>{html.escape(entry['logged_at'])}</strong></div><div>{html.escape(entry['message'])}</div></div>"
        for entry in logs
    )
    body = f"""
    <section class="panel">
      <h2>Job Detail</h2>
      <div class="muted">{html.escape(job['origin_url'])}</div>
      <div class="job-grid" style="margin-top:14px;">
        <div>status: <code>{html.escape(str(job['status']))}</code></div>
        <div>depth: <code>{html.escape(str(job['max_depth']))}</code></div>
        <div>queue depth: <code>{html.escape(str(job.get('queue_depth', 0)))}</code></div>
        <div>active workers: <code>{html.escape(str(job.get('active_workers', 0)))}</code></div>
        <div>pending waits: <code>{html.escape(str(job.get('pending_shared_pages', 0)))}</code></div>
        <div>deferred tasks: <code>{html.escape(str(job.get('deferred_tasks', 0)))}</code></div>
        <div>discovered: <code>{html.escape(str(job.get('pages_discovered', 0)))}</code></div>
        <div>indexed: <code>{html.escape(str(job.get('pages_indexed', 0)))}</code></div>
        <div>failed: <code>{html.escape(str(job.get('pages_failed', 0)))}</code></div>
        <div>queue pressure count: <code>{html.escape(str(job.get('queue_backpressure_count', 0)))}</code></div>
        <div>rate pressure count: <code>{html.escape(str(job.get('rate_backpressure_count', 0)))}</code></div>
        <div>queue pressure: <code>{'yes' if job.get('queue_backpressure_active') else 'no'}</code></div>
        <div>rate pressure: <code>{'yes' if job.get('rate_backpressure_active') else 'no'}</code></div>
      </div>
      <pre style="margin-top:18px;">{job_json}</pre>
    </section>
    <section class="panel" style="margin-top:20px;">
      <h2>Recent Logs</h2>
      {log_html or "<p class='muted'>No logs yet.</p>"}
    </section>
    """
    return render_shell(body)


def parse_json_body(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(length) if length else b"{}"
    return json.loads(raw.decode("utf-8") or "{}")


def json_response(handler: BaseHTTPRequestHandler, status: int, payload: dict[str, Any]) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def html_response(handler: BaseHTTPRequestHandler, body: bytes, status: int = 200) -> None:
    handler.send_response(status)
    handler.send_header("Content-Type", "text/html; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def make_handler(engine: CrawlerEngine):
    class AppHandler(BaseHTTPRequestHandler):
        server_version = "project2-search-lab/1.0"

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                html_response(self, render_home())
                return
            if parsed.path == "/status":
                html_response(self, render_status_page())
                return
            if parsed.path == "/search":
                html_response(self, render_search_page())
                return
            if parsed.path.startswith("/jobs/"):
                job_id = parsed.path.split("/jobs/", 1)[1]
                job = engine.get_job_snapshot(job_id)
                if not job:
                    self.send_error(HTTPStatus.NOT_FOUND, "Job not found")
                    return
                html_response(self, render_job_page(job, engine.get_job_logs(job_id)))
                return
            if parsed.path.startswith("/api/jobs/"):
                job_id = parsed.path.split("/api/jobs/", 1)[1]
                job = engine.get_job_snapshot(job_id)
                if not job:
                    json_response(self, 404, {"error": "job not found"})
                    return
                json_response(self, 200, {"job": job, "logs": engine.get_job_logs(job_id)})
                return
            if parsed.path == "/api/status":
                json_response(self, 200, engine.global_status())
                return
            if parsed.path == "/api/search":
                params = parse_qs(parsed.query)
                query = params.get("q", [""])[0]
                results = engine.search(query)
                json_response(
                    self,
                    200,
                    {
                        "query": query,
                        "results": [
                            {
                                "relevant_url": result.relevant_url,
                                "origin_url": result.origin_url,
                                "depth": result.depth,
                                "score": result.score,
                                "title": result.title,
                                "frequency": result.frequency,
                            }
                            for result in results
                        ],
                    },
                )
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path not in {"/api/index", "/index"}:
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return

            try:
                payload = parse_json_body(self)
                job = engine.start_job(
                    origin=str(payload.get("origin", "")),
                    max_depth=int(payload.get("max_depth", 0)),
                    queue_capacity=int(payload.get("queue_capacity", 100)),
                    rate_limit=float(payload.get("rate_limit", 4)),
                    worker_count=int(payload.get("worker_count", 4)),
                )
                json_response(self, 200, job)
            except ValueError as error:
                json_response(self, 400, {"error": str(error)})
            except json.JSONDecodeError:
                json_response(self, 400, {"error": "invalid JSON payload"})

        def log_message(self, format: str, *args: Any) -> None:
            return

    return AppHandler


def run_server(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run the Project2 crawler and search UI.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=3600, type=int)
    parser.add_argument("--db", default=DEFAULT_DB)
    args = parser.parse_args(argv)

    engine = CrawlerEngine(db_path=args.db)
    httpd = ThreadingHTTPServer((args.host, args.port), make_handler(engine))
    print(f"Serving Project2 Search Lab on http://{args.host}:{args.port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
        engine.close()
