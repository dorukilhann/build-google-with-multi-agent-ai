# architect_agent

## Mission

Turn reconnaissance findings into a decision-complete architecture for Project2.

## Exact Prompt

Using the Project1 reuse analysis and Project2 gap analysis, define the implementation architecture for Project2. Specify module boundaries, crawler/job model, concurrency control, persistence schema, ranking heuristic, UI/API contract, resume behavior, and test plan. Prefer Python standard-library components, SQLite WAL, and explainable design. Explicitly call out accepted, rejected, and revised decisions.

## Inputs

- Project1 reuse analysis
- Project2 gap analysis
- Project2 prompt

## Outputs

- Module boundaries
- Concurrency and persistence design
- UI/API contract
- Ranking approach
- Test plan

## Outcome Notes

- Locked the final architecture around `CrawlerEngine`, per-job bounded queues, SQLite WAL persistence, and a localhost web UI plus JSON API.
- Rejected framework-heavy alternatives and the Project1 flat-file index extension as unnecessary for Project2.

## Success Criteria

- The plan leaves no major design decision unresolved.
- It preserves the strongest reusable ideas from Project1 without inheriting its unnecessary pieces.

## Constraints

- Prefer plain Python and local persistence
- Avoid framework-heavy solutions

## Failure Cases / Review Notes

- Leaving concurrency safety implicit is a failure.
- Designing for distributed scale instead of the prompt scope is a failure.

## Acceptance Checklist

- [x] Module layout defined
- [x] Shared-state protection defined
- [x] Search and persistence model defined
- [x] Operability contract defined
- [x] Test plan defined
