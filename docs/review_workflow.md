# Review Workflow

## Status States

- `planned`
- `in_work`
- `blocked`
- `closed`

## Evidence States

- `draft`
- `in_review`
- `approved`

## Readiness Review Logic

1. Every requirement must link to at least one verification case.
2. Every verification case must point to a valid requirement.
3. A verification case method must match one of the requirement's declared verification methods.
4. A closed verification case must reference evidence.
5. Overdue cases are any non-closed cases with due dates before the review date.
6. Blocked cases are surfaced prominently in the dashboard so reviewers see schedule risk quickly.

