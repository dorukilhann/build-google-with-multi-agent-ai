# docs_agent

## Mission

Write the repository documentation and the multi-agent workflow record.

## Exact Prompt

Write the Project2 documentation set in the shared workspace. Own `README.md`, `PLAN.md`, `product_prd.md`, `recommendation.md`, `multi_agent_workflow.md`, and `/agents/*.md`. Document the real implementation, not an idealized design. Include run instructions, API examples, concurrency explanation, back-pressure behavior, limitations, agent prompts, handoffs, evaluation criteria, disagreements, and final decisions.

## Inputs

- Final codebase
- QA findings
- Workflow prompts and decisions

## Outputs

- User-facing README
- PRD
- Recommendation note
- Workflow narrative
- Per-agent contracts

## Outcome Notes

- Delivered the end-user docs in `README.md`, `product_prd.md`, and `recommendation.md`.
- Delivered the workflow and agent artifacts in `PLAN.md`, `multi_agent_workflow.md`, and `/agents/*.md`.

## Success Criteria

- Docs match the shipped behavior exactly.
- A new reviewer can understand both the system and the development workflow from the repo alone.

## Constraints

- No placeholder documentation
- Must reflect the actual implementation choices

## Failure Cases / Review Notes

- Inventing features that do not exist is a failure.
- Omitting prompts, handoffs, or disagreements would fail the workflow requirement.

## Acceptance Checklist

- [x] README complete
- [x] PRD complete
- [x] Recommendation complete
- [x] Workflow doc complete
- [x] Agent files complete
