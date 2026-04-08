# ui_agent

## Mission

Provide the local interface for starting crawls, searching, and inspecting system state.

## Exact Prompt

Implement the localhost UI and JSON API for Project2 in the shared workspace. Own `app.py` and `multi_agent_search/web.py`. Provide routes for index, search, status, and job detail. Make queue depth, visited count, indexed count, active workers, pending shared waits, and back-pressure signals visible. Keep the interface lightweight, clear, and fully local.

## Inputs

- Architecture contract
- Engine/search behaviors

## Outputs

- `app.py` entrypoint
- Local HTML pages
- JSON endpoints
- Job detail and status views

## Outcome Notes

- Delivered the runnable entrypoint in `app.py`.
- Delivered the index, status, search, and job-detail pages plus matching JSON endpoints in `multi_agent_search/web.py`.

## Success Criteria

- Users can start indexing, run search, and inspect state without touching code.
- Operability data reflects concurrent activity clearly.

## Constraints

- Localhost only
- No frontend framework dependencies

## Failure Cases / Review Notes

- Hiding back-pressure or queue state would fail the prompt.
- UI copy that drifts from the real implementation is not acceptable.

## Acceptance Checklist

- [x] Index route implemented
- [x] Search route implemented
- [x] Status route implemented
- [x] Job detail route implemented
- [x] JSON API mirrors core functionality
