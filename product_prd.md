# Product Requirement Document

## Project

build-google-with-multi-agent-ai

## Goals

- Build a localhost-runnable crawler plus search system that indexes from an origin URL to depth `k`.
- Return relevant `(relevant_url, origin_url, depth)` search results while indexing is still active.
- Make concurrency, back pressure, and progress visible through a simple local interface.
- Document the development process as a clear multi-agent AI workflow.

## Scope

In scope:

- Single-machine crawler coordination
- URL normalization and duplicate prevention
- Bounded concurrency and observable back pressure
- Live incremental indexing and search
- Local persistence with SQLite
- Local UI plus JSON API for index, search, and state inspection
- Tests and end-user documentation
- Multi-agent workflow documentation and per-agent description files

Out of scope for this version:

- Distributed crawling
- Production authentication
- JavaScript rendering
- Advanced ranking signals
- Full durable replay of interrupted queues

## Primary User Flows

1. A user opens the local UI and starts a crawl by entering an origin URL and depth `k`.
2. The system schedules pages up to depth `k`, avoiding duplicate fetches through normalized shared fetch-state protection.
3. While indexing continues, the user opens search and sees results appear as pages are indexed.
4. The user opens status to inspect queue depth, visited count, active workers, and back-pressure activity.
5. The user opens a specific job page or JSON endpoint to inspect logs and job-level metrics.

## Functional Requirements

- Accept an origin URL and max depth.
- Normalize URLs to avoid obvious duplicates.
- Reject blocked schemes such as `mailto`, `javascript`, `tel`, and `data`.
- Track depth exactly on every queued task and discovery.
- Never fetch the same normalized page twice globally.
- Handle concurrent crawl workers safely.
- Apply observable back pressure using a bounded queue and rate limiter.
- Persist fetched pages, job summaries, discoveries, and logs locally.
- Reload prior pages and discoveries on startup so previously indexed content remains searchable.
- Expose search while indexing is active.
- Return search results containing at least:
  - `relevant_url`
  - `origin_url`
  - `depth`
- Use an explainable ranking heuristic.
- Provide a simple local interface for:
  - starting indexing
  - running search
  - inspecting system state

## Non-Functional Requirements

- Python 3.11+ compatible
- Standard-library-first implementation
- Concurrency-safe shared state
- Clear and explainable architecture
- Localhost runnable with no cloud services
- Lightweight but real automated tests
- Documentation that matches the actual implementation

## Architecture Summary

- `CrawlerEngine` is the shared coordinator.
- `CrawlJob` manages per-job queues, worker threads, counters, and logs.
- `threading.RLock` protects shared engine state.
- `queue.Queue(maxsize=...)` provides bounded work scheduling.
- A per-job `RateLimiter` adds fetch-rate back pressure.
- SQLite in WAL mode persists pages, discoveries, job summaries, and logs.
- An in-memory postings index is updated immediately after successful fetches.
- `http.server` provides a localhost UI and JSON API.

## API And UI Contract

UI routes:

- `GET /` index form plus overview
- `GET /status` live status
- `GET /search` live search
- `GET /jobs/<job_id>` job detail and recent logs

JSON routes:

- `POST /api/index`
- `GET /api/search?q=<query>`
- `GET /api/status`
- `GET /api/jobs/<job_id>`

`POST /api/index` request:

```json
{
  "origin": "https://example.com",
  "max_depth": 1,
  "queue_capacity": 100,
  "rate_limit": 4,
  "worker_count": 4
}
```

`GET /api/search` response items:

```json
{
  "relevant_url": "https://example.com/docs",
  "origin_url": "https://example.com/",
  "depth": 1,
  "score": 8,
  "title": "Beta Docs",
  "frequency": 3
}
```

## Success Criteria

- Crawls respect exact depth limits.
- Duplicate pages are not refetched under concurrency.
- Search results appear before crawl completion when matching pages are already indexed.
- Status output clearly exposes concurrent activity and pressure signals.
- The repo contains runnable code, tests, docs, and workflow artifacts with no major TODOs.

## Acceptance Criteria

- Local run instructions work as written.
- `python -m unittest discover -s tests -v` passes.
- `POST /api/index` starts a crawl immediately.
- `GET /api/search` returns matching triples while indexing is active.
- `GET /api/status` exposes `indexing_active`, `backpressure_active`, `pages_indexed`, `pages_failed`, `visited_urls`, `queue_depth`, and job summaries.
- `/agents` contains one markdown file per agent used in the documented workflow.
- `multi_agent_workflow.md` explains prompts, handoffs, review loops, disagreements, and integration decisions.
