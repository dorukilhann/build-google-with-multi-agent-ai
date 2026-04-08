# build-google-with-multi-agent-ai

`build-google-with-multi-agent-ai` is a localhost web crawler and live search system built in Python with a documented multi-agent development workflow. It crawls from an origin URL to depth `k`, never fetches the same normalized page twice, exposes search results while indexing is still active, and provides live state inspection for queue depth, visited count, active workers, and back-pressure signals.

## What The Project Does

- Starts crawl jobs from a chosen origin URL and max depth.
- Fetches pages concurrently with a bounded queue and a per-job rate limiter.
- Normalizes URLs and maintains explicit shared fetch-state protection so duplicate pages are not re-crawled.
- Stores pages, discoveries, job summaries, and logs in local SQLite.
- Returns search results as `(relevant_url, origin_url, depth)` with additional metadata such as `score`, `title`, and `frequency`.
- Makes newly indexed pages searchable immediately, even before the crawl finishes.

## Architecture Overview

- `CrawlerEngine` owns shared state: fetched pages, fetch-state registry, discoveries, in-memory postings index, live jobs, job history, and waiter lists.
- `CrawlJob` owns a bounded `queue.Queue`, exact-depth crawl tasks, per-job counters, rate limiting, and recent logs.
- `parsing.py` handles URL normalization, tokenization, URL token extraction, and HTML parsing.
- `storage.py` persists pages, job summaries, discoveries, and logs in SQLite with WAL mode enabled.
- `web.py` serves a localhost UI plus JSON endpoints for indexing, search, and state inspection.

## Why Search Works While Indexing Is Active

Successful fetches update the in-memory postings index immediately under a shared `threading.RLock`. Search requests take a fast snapshot of the current postings, pages, and discoveries under that same lock, then score results outside the lock. This keeps reads consistent without blocking indexing longer than necessary. SQLite runs in WAL mode, so persistence can continue in short write transactions while search and state reads keep moving.

## How Back Pressure Works

Project2 uses two back-pressure controls:

- `queue_capacity`: each crawl job has a bounded active work queue. If discovery outruns worker consumption, extra tasks are deferred until space opens up, and the job increments queue-pressure counters instead of blocking workers into a deadlock.
- `rate_limit`: each job also uses a shared rate limiter across its workers. If the next fetch would exceed the configured rate, the worker waits and increments rate-pressure counters.

Both pressure paths are observable in `/status`, `/api/status`, `/jobs/<job_id>`, and `/api/jobs/<job_id>` via:

- `queue_depth`
- `deferred_tasks`
- `queue_backpressure_count`
- `rate_backpressure_count`
- `queue_backpressure_active`
- `rate_backpressure_active`

The global `backpressure_active` flag is available from `/status` and `/api/status`.

## Run Locally

The project uses only the Python standard library.

```bash
python app.py
```

Then open [http://127.0.0.1:3600](http://127.0.0.1:3600).

Optional server flags:

```bash
python app.py --host 127.0.0.1 --port 3600 --db data/crawler.db
```

## Start Indexing

From the UI:

- Open `/`
- Enter an origin URL
- Choose `Depth k`, `Pages per second`, `Queue capacity`, and `Workers`
- Submit the form

From the JSON API in PowerShell:

```powershell
$payload = @{
  origin = "https://example.com"
  max_depth = 1
  queue_capacity = 100
  rate_limit = 4
  worker_count = 4
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:3600/api/index" `
  -ContentType "application/json" `
  -Body $payload
```

Example response:

```json
{
  "job_id": "1744130000000_1234",
  "origin_url": "https://example.com/",
  "max_depth": 1,
  "queue_capacity": 100,
  "rate_limit": 4.0,
  "worker_count": 4,
  "status": "running",
  "pages_discovered": 1,
  "pages_indexed": 0,
  "pages_failed": 0,
  "queue_depth": 1,
  "active_workers": 0
}
```

## Run Search

From the UI:

- Open `/search`
- Enter a query
- Results auto-refresh while a crawl is still running

From the JSON API in PowerShell:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:3600/api/search?q=beta"
```

Example response:

```json
{
  "query": "beta",
  "results": [
    {
      "relevant_url": "https://example.com/docs",
      "origin_url": "https://example.com/",
      "depth": 1,
      "score": 8,
      "title": "Beta Docs",
      "frequency": 3
    }
  ]
}
```

Ranking heuristic:

- Body term frequency contributes `+1` per hit
- Title matches contribute `+5` per hit
- URL token matches contribute `+2` per hit
- Ties prefer lower depth, then URL, then origin URL

## Inspect System State

From the UI:

- `/status` shows live global and per-job state
- `/jobs/<job_id>` shows full job detail and recent logs

From the JSON API in PowerShell:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:3600/api/status"
Invoke-RestMethod -Uri "http://127.0.0.1:3600/api/jobs/<job_id>"
```

Example status response:

```json
{
  "indexing_active": true,
  "backpressure_active": false,
  "pages_indexed": 12,
  "pages_failed": 1,
  "visited_urls": 13,
  "queue_depth": 4,
  "jobs": [
    {
      "job_id": "1744130000000_1234",
      "origin_url": "https://example.com/",
      "status": "running",
      "pages_discovered": 17,
      "pages_indexed": 12,
      "pages_failed": 1,
      "queue_depth": 4,
      "deferred_tasks": 2,
      "active_workers": 2,
      "pending_shared_pages": 1,
      "queue_backpressure_count": 0,
      "rate_backpressure_count": 3,
      "queue_backpressure_active": false,
      "rate_backpressure_active": true
    }
  ]
}
```

## Configuration Options

Server flags:

- `--host`: interface to bind, default `127.0.0.1`
- `--port`: server port, default `3600`
- `--db`: SQLite database path, default `data/crawler.db`

Index request fields:

- `origin`: required `http` or `https` origin URL
- `max_depth`: required crawl depth `k`, must be `>= 0`
- `queue_capacity`: optional bounded queue size, default `100`
- `rate_limit`: optional pages per second, default `4`
- `worker_count`: optional worker threads per job, default `4`

## Tests

```bash
python -m unittest discover -s tests -v
```

The automated suite covers:

- URL normalization
- relative-link handling
- depth enforcement
- duplicate prevention across concurrent jobs
- live search during active indexing
- queue and rate back-pressure visibility
- API indexing, search, and job inspection

## Assumptions And Tradeoffs

- The system is designed for one machine, not distributed crawling.
- SQLite is the only persistence layer.
- Resume is practical rather than full durable queue restoration: previously fetched pages are reused after restart, but interrupted in-flight work is not replayed.
- Ranking is intentionally simple and explainable rather than production-grade relevance.
- The UI/API are lightweight and local-first to keep the project understandable and runnable without external services.

## Limitations

- No `robots.txt` handling or domain-specific politeness rules beyond the global per-job rate limiter.
- No authentication, authorization, or multi-user isolation.
- No JavaScript rendering or browser automation for dynamic pages.
- No distributed scheduler, durable task queue, or persistent inverted-index service.
- The search model is lexical only and does not use link analysis, freshness, or semantic ranking.

## Author

Doruk Ilhan 820220323 GitHub: [https://github.com/dorukilhann/build-google-with-multi-agent-ai](https://github.com/dorukilhann/build-google-with-multi-agent-ai)
