# Multi-Agent Development Workflow

## Overview

Project2 was developed as a role-based multi-agent workflow rather than as a production multi-agent runtime. The goal of the workflow was to split discovery, architecture, implementation, review, and documentation into explicit responsibilities with clear prompts, handoffs, evaluation criteria, and final integration checkpoints. Two reconnaissance roles were executed as explicit sub-agents during planning, and the remaining roles were carried out as named implementation and review phases whose contracts and outcomes are preserved in `/agents` plus the shipped code, tests, and docs.

## Agents Used And Why

1. `project1_reuse_analyst`
   - Chosen to inspect the prior `google-in-a-day` repo and identify what was safe to reuse.
2. `project2_gap_analyst`
   - Chosen to compare the empty Project2 repo against the full prompt and expose all missing deliverables.
3. `architect_agent`
   - Chosen to convert the two reconnaissance outputs into a decision-complete architecture.
4. `crawler_agent`
   - Chosen to own crawling, normalization, queueing, duplicate prevention, and back-pressure mechanics.
5. `search_agent`
   - Chosen to own indexing, ranking, persistence, and live-search behavior.
6. `ui_agent`
   - Chosen to own localhost operability through the web UI and JSON API.
7. `qa_agent`
   - Chosen to validate concurrency safety, requirements coverage, and test completeness.
8. `docs_agent`
   - Chosen to write the user-facing and process-facing documentation set.

## Exact Prompts

### project1_reuse_analyst

> Inspect the local repo `C:\Users\OEM\Desktop\google-in-a-day` as Project1. Your task: identify the tech stack, architecture, strongest reusable components/patterns, and any weaknesses or mismatches relative to the user's Project2 requirements (crawler + live search + state + docs + multi-agent workflow). Do not edit files. Return a concise but specific analysis with: 1) reusable pieces, 2) what should not be copied as-is, 3) recommended reuse strategy.

### project2_gap_analyst

> Inspect the local repo `C:\Users\OEM\Desktop\build-google-with-multi-agent-ai` and compare it to the user's Project2 prompt in this thread. Do not edit files. Return a gap analysis: current repo state, all missing deliverables, recommended target architecture, and any ambiguous decisions that materially affect the implementation plan.

### architect_agent

> Using the Project1 reuse analysis and Project2 gap analysis, define the implementation architecture for Project2. Specify module boundaries, crawler/job model, concurrency control, persistence schema, ranking heuristic, UI/API contract, resume behavior, and test plan. Prefer Python standard-library components, SQLite WAL, and explainable design. Explicitly call out accepted, rejected, and revised decisions.

### crawler_agent

> Implement the crawling core for Project2 in the shared workspace. Own `multi_agent_search/parsing.py` and the crawler portions of `multi_agent_search/engine.py`. Add URL normalization, relative-link resolution, HTML parsing, bounded queue behavior, rate limiting, exact depth tracking, explicit visited/fetch-state protection, shared-wait reuse, and concurrency-safe job metrics. Keep the code local-first and standard-library-only. You are not alone in the codebase; do not revert others' work.

### search_agent

> Implement the indexing and search path for Project2 in the shared workspace. Own the search portions of `multi_agent_search/engine.py` and persistence needs in `multi_agent_search/storage.py`. Add the in-memory postings index, SQLite WAL-backed persistence, startup reload/resume, and the ranking heuristic `body_frequency + title_hits * 5 + url_token_hits * 2`. Ensure search works while indexing is active and returns `(relevant_url, origin_url, depth)`.

### ui_agent

> Implement the localhost UI and JSON API for Project2 in the shared workspace. Own `app.py` and `multi_agent_search/web.py`. Provide routes for index, search, status, and job detail. Make queue depth, visited count, indexed count, active workers, pending shared waits, and back-pressure signals visible. Keep the interface lightweight, clear, and fully local.

### qa_agent

> Review Project2 against the prompt and acceptance checklist. Own the test plan and verification notes. Confirm duplicate prevention, exact depth tracking, live search during indexing, observable back pressure, local run experience, and documentation consistency. Flag gaps, regressions, race risks, and missing tests before sign-off.

### docs_agent

> Write the Project2 documentation set in the shared workspace. Own `README.md`, `PLAN.md`, `product_prd.md`, `recommendation.md`, `multi_agent_workflow.md`, and `/agents/*.md`. Document the real implementation, not an idealized design. Include run instructions, API examples, concurrency explanation, back-pressure behavior, limitations, agent prompts, handoffs, evaluation criteria, disagreements, and final decisions.

## Interaction And Handoff Model

1. Reconnaissance
   - `project1_reuse_analyst` inspected the reference repo and produced a reuse strategy.
   - `project2_gap_analyst` inspected Project2 and produced a complete missing-work inventory.
2. Architecture
   - `architect_agent` merged both reconnaissance outputs into one implementation plan and recorded the decision contract that guided the build.
3. Implementation
   - `crawler_agent` owned normalization, queueing, depth, and duplicate-prevention behavior and handed the crawler state model to the search and UI phases.
   - `search_agent` owned the in-memory index, SQLite persistence, startup reload, and ranking heuristic.
   - `ui_agent` owned the localhost UI/API and state visibility contract.
4. Review
   - `qa_agent` validated the acceptance checklist and test coverage, including live search and both observable back-pressure paths.
5. Documentation
   - `docs_agent` captured the final behavior, workflow, prompts, and tradeoffs after the implementation and review phases stabilized.
6. Integration
   - The primary integrator reconciled overlaps, ran the tests, and ensured the docs matched the implementation exactly.

## Outputs Produced By Each Agent

- `project1_reuse_analyst`
  - Reuse recommendation: keep Python standard-library stack, bounded queues, SQLite WAL, and shared fetch-state logic.
- `project2_gap_analyst`
  - Gap report: Project2 started effectively empty and needed code, tests, operability, and workflow artifacts.
- `architect_agent`
  - Final design recorded in `PLAN.md` and reflected in the `multi_agent_search/` package boundaries.
- `crawler_agent`
  - URL normalization and HTML parsing in `multi_agent_search/parsing.py`, plus queueing, depth, duplicate prevention, and shared waits in `multi_agent_search/engine.py`.
- `search_agent`
  - In-memory postings, ranking heuristic, SQLite persistence, and startup reload behavior in `multi_agent_search/engine.py` and `multi_agent_search/storage.py`.
- `ui_agent`
  - Local routes and state visibility in `app.py` and `multi_agent_search/web.py`.
- `qa_agent`
  - Verification coverage in `tests/test_parsing.py`, `tests/test_engine.py`, and `tests/test_web.py`.
- `docs_agent`
  - `README.md`, `product_prd.md`, `recommendation.md`, `multi_agent_workflow.md`, and `/agents/*.md`.

## Evaluation And Review Loop

- Reconnaissance outputs were accepted only if they distinguished reusable architecture from Project1-specific branding or scope.
- Architecture decisions were accepted only if they satisfied live search during indexing, explicit duplicate prevention, observable back pressure, and single-machine practicality.
- Implementation outputs were accepted only if they kept shared state concurrency-safe and passed the automated tests.
- Documentation was accepted only after the tested implementation existed, the agent files were marked complete, and all examples matched the real endpoints and behaviors.

## Agreements, Disagreements, And Final Decisions

Agreements:

- Reuse Project1's Python stack and concurrency model.
- Keep the design local-first and standard-library-only.
- Use SQLite WAL plus an in-memory index for practical concurrent reads and writes.

Disagreements or revisions:

- Flat-file word storage from Project1 was rejected because Project2 did not need it and SQLite plus the live index were simpler.
- A combined CLI plus UI surface was discussed, but the final decision was a web UI plus JSON API only because it covered the prompt cleanly with less duplicated code.
- Full durable resume of in-flight queues was rejected as too much complexity for the scope. The accepted version reuses already fetched pages after restart and marks interrupted jobs accordingly.
- Ranking remained intentionally simple. More advanced search logic was deferred to `recommendation.md`.

## Final Integration And Human Judgment

Final integration happened in the shared workspace after the implementation and review phases. Human judgment entered in four places:

- choosing reuse boundaries from Project1
- deciding to keep the interface web-based instead of adding a second CLI surface
- rejecting the flat-file index layer for Project2
- keeping resume practical rather than fully durable

The final gate was the repository-level verification pass using:

```bash
python -m unittest discover -s tests -v
```
