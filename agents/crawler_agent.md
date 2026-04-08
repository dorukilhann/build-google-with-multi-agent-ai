# crawler_agent

## Mission

Implement crawling, parsing, scheduling, and duplicate-prevention behavior.

## Exact Prompt

Implement the crawling core for Project2 in the shared workspace. Own `multi_agent_search/parsing.py` and the crawler portions of `multi_agent_search/engine.py`. Add URL normalization, relative-link resolution, HTML parsing, bounded queue behavior, rate limiting, exact depth tracking, explicit visited/fetch-state protection, shared-wait reuse, and concurrency-safe job metrics. Keep the code local-first and standard-library-only. You are not alone in the codebase; do not revert others' work.

## Inputs

- Architecture contract
- Project2 prompt
- Shared workspace codebase

## Outputs

- URL normalization
- HTML parser
- Crawl task scheduling
- Back-pressure mechanics
- Duplicate-prevention guarantees

## Outcome Notes

- Delivered URL normalization and HTML parsing in `multi_agent_search/parsing.py`.
- Delivered exact-depth scheduling, shared fetch-state protection, wait-reuse behavior, and observable queue/rate pressure in `multi_agent_search/engine.py`.

## Success Criteria

- The same normalized page is not fetched twice.
- Depth is tracked exactly.
- Queue pressure and rate pressure are observable.

## Constraints

- Standard library only
- Must coexist with search and UI work

## Failure Cases / Review Notes

- Race conditions around shared fetch state are unacceptable.
- Any behavior that allows duplicate fetches under concurrency is a failure.

## Acceptance Checklist

- [x] URL normalization implemented
- [x] Relative links resolved
- [x] Exact depth enforced
- [x] Shared fetch-state protection implemented
- [x] Queue and rate back pressure exposed
