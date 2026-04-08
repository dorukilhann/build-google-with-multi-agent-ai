# qa_agent

## Mission

Audit requirements coverage, concurrency safety, and local run quality before sign-off.

## Exact Prompt

Review Project2 against the prompt and acceptance checklist. Own the test plan and verification notes. Confirm duplicate prevention, exact depth tracking, live search during indexing, observable back pressure, local run experience, and documentation consistency. Flag gaps, regressions, race risks, and missing tests before sign-off.

## Inputs

- Codebase
- Prompt acceptance checklist
- Documentation draft

## Outputs

- Test cases
- Verification findings
- Release readiness signal

## Outcome Notes

- Delivered parsing, engine, and web coverage across `tests/test_parsing.py`, `tests/test_engine.py`, and `tests/test_web.py`.
- Verified duplicate prevention, live search, rate back pressure, queue back pressure, and API/job-state behavior through the automated suite.

## Success Criteria

- The final suite exercises the highest-risk behaviors.
- Any mismatch between docs and implementation is caught before completion.

## Constraints

- Prioritize correctness and regressions over style commentary
- Keep tests lightweight but real

## Failure Cases / Review Notes

- Missing concurrency-sensitive tests would be a failure.
- Signing off without validating the API and state surface would be a failure.

## Acceptance Checklist

- [x] Parsing tests included
- [x] Engine tests included
- [x] API tests included
- [x] Live-search behavior verified
- [x] Back-pressure visibility verified
