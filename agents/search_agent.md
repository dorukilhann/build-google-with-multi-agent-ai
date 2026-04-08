# search_agent

## Mission

Implement the live indexing and search behavior for Project2.

## Exact Prompt

Implement the indexing and search path for Project2 in the shared workspace. Own the search portions of `multi_agent_search/engine.py` and persistence needs in `multi_agent_search/storage.py`. Add the in-memory postings index, SQLite WAL-backed persistence, startup reload/resume, and the ranking heuristic `body_frequency + title_hits * 5 + url_token_hits * 2`. Ensure search works while indexing is active and returns `(relevant_url, origin_url, depth)`.

## Inputs

- Architecture contract
- Crawler outputs
- Project2 prompt

## Outputs

- In-memory postings index
- Ranking heuristic
- Persistent page and discovery storage
- Startup reload behavior

## Outcome Notes

- Delivered the live in-memory postings index and ranking heuristic in `multi_agent_search/engine.py`.
- Delivered SQLite WAL-backed storage and startup reload behavior in `multi_agent_search/storage.py` and `multi_agent_search/engine.py`.

## Success Criteria

- Newly indexed pages become searchable immediately.
- Search remains concurrency-safe while indexing is active.
- Results include `(relevant_url, origin_url, depth)`.

## Constraints

- SQLite is the only persistence layer
- Keep the ranking simple and explainable

## Failure Cases / Review Notes

- Search blocking indexing for long periods is a failure.
- Returning stale or incomplete triples after indexing is a failure.

## Acceptance Checklist

- [x] In-memory index implemented
- [x] Ranking heuristic implemented
- [x] SQLite WAL configured
- [x] Startup reload implemented
- [x] Search triple contract satisfied
