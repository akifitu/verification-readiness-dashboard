# Verification Readiness Dashboard

<p align="center">
  <img src="./docs/assets/cover.svg" alt="Verification Readiness Dashboard cover" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Static_HTML-0ea5e9?style=for-the-badge" alt="Static HTML" />
  <img src="https://img.shields.io/badge/Evidence-0f766e?style=for-the-badge" alt="Evidence" />
  <img src="https://img.shields.io/badge/Readiness-334155?style=for-the-badge" alt="Readiness" />
</p>

`Verification Readiness Dashboard` is a portfolio-focused systems engineering repository that tracks requirements, verification cases, evidence state, blocked items, and overdue work in a reviewer-friendly static dashboard.

The case study models an **Autonomous Emergency Supply Drone System**. The repository shows how a systems engineer can connect requirement ownership, verification method, evidence maturity, and closure risk into one repeatable review pack.

## Demo Preview

<p align="center">
  <img src="./docs/assets/demo.svg" alt="Verification Readiness Dashboard demo animation" width="100%" />
</p>

## What This Repo Demonstrates

- requirement-to-verification traceability
- subsystem-level readiness accounting
- blocked and overdue verification visibility
- evidence completeness checks
- reproducible static HTML dashboard generation
- testable, CI-friendly engineering automation

## Repository Map

```text
.
|-- data/                         # Requirement, verification, and evidence CSVs
|-- docs/                         # Concept, workflow, and reviewer notes
|-- reports/                      # Generated dashboard and summary outputs
|-- src/verification_dashboard/   # Loaders, metrics, validation, CLI, and exporters
|-- tests/                        # Regression coverage
|-- .github/workflows/            # CI
|-- Makefile                      # Common commands
`-- README.md
```

## Quick Start

```bash
make test
make build-dashboard
```

Or run the CLI directly:

```bash
PYTHONPATH=src python3 -m verification_dashboard.cli dashboard --data-dir data --export-dir reports --today 2026-04-07
```

## Generated Outputs

Running the dashboard build exports:

- `reports/dashboard.html`
- `reports/readiness-summary.md`
- `reports/subsystem-metrics.csv`
- `reports/open-items.csv`

## Data Model

The source data is intentionally simple and reviewable:

- `data/requirements.csv`
- `data/verification_cases.csv`
- `data/evidence.csv`

The validator checks:

- unique IDs across each dataset
- valid status and method values
- case-to-requirement references
- method compatibility with the linked requirement
- evidence existence for closed verification cases

## Documentation Index

- [docs/README.md](docs/README.md)
- [docs/system_context.md](docs/system_context.md)
- [docs/review_workflow.md](docs/review_workflow.md)

## Why This Works In A Portfolio

Reviewers can inspect the source data, understand the engineering story, and open the generated dashboard immediately. It shows systems thinking, status accounting, verification discipline, and software execution in one repo.
