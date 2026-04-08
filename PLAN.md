# Project2 Gap Analysis

## Initial State

- [x] Project2 initially contained only `.gitignore` and a stub `README.md`.
- [x] No crawler, search engine, tests, local persistence, or operability surface existed.
- [x] No multi-agent workflow artifacts or agent description files existed.

## Reusable Pieces From Project1

- [x] Reuse the Python standard-library stack: `threading`, `queue.Queue`, `urllib.request`, `html.parser`, `sqlite3`, `http.server`.
- [x] Reuse the coordinator plus per-job worker model, bounded queue, rate limiter, and lock-protected shared fetch state.
- [x] Reuse SQLite WAL and the local HTTP-based test style.
- [x] Do not reuse Project1 branding, doc text, or the flat-file word-store design.

## Required Additions For Project2

- [x] Implement a concurrency-safe crawler with exact depth tracking and duplicate prevention.
- [x] Implement live search that returns `(relevant_url, origin_url, depth)` while indexing is still active.
- [x] Expose observable back pressure, queue depth, visited count, indexed count, and job logs.
- [x] Provide a localhost UI and JSON API for index, search, and status inspection.
- [x] Add resume-friendly local persistence by reusing previously fetched pages after restart.
- [x] Add lightweight but real tests for parsing, engine behavior, concurrency-sensitive paths, and API flows.

## Deliverables

- [x] Working codebase
- [x] `README.md`
- [x] `product_prd.md`
- [x] `recommendation.md`
- [x] `multi_agent_workflow.md`
- [x] `/agents` directory with one file per agent used in the workflow
- [x] Local run and test instructions
- [x] Search, indexing, and state inspection entry points
