"""Export readiness results to static artifacts."""

from __future__ import annotations

from csv import DictWriter
from html import escape
from pathlib import Path
from typing import Iterable, Mapping

from .readiness import ReadinessResult


def export_dashboard(result: ReadinessResult, export_dir: Path | str, review_date: str) -> None:
    """Write HTML and tabular readiness outputs."""
    export_path = Path(export_dir)
    export_path.mkdir(parents=True, exist_ok=True)
    _write_text(export_path / "dashboard.html", _render_dashboard_html(result, review_date))
    _write_text(export_path / "readiness-summary.md", _render_summary_markdown(result, review_date))
    _write_csv(export_path / "subsystem-metrics.csv", result.subsystem_rows)
    _write_csv(export_path / "open-items.csv", result.open_item_rows)


def _write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def _write_csv(path: Path, rows: Iterable[Mapping[str, str]]) -> None:
    row_list = list(rows)
    if not row_list:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(handle, fieldnames=list(row_list[0].keys()))
        writer.writeheader()
        writer.writerows(row_list)


def _render_summary_markdown(result: ReadinessResult, review_date: str) -> str:
    summary = result.summary
    errors = "\n".join(f"- {message}" for message in result.errors) or "- None"
    warnings = "\n".join(f"- {message}" for message in result.warnings) or "- None"
    return (
        "# Verification Readiness Summary\n\n"
        f"- Review date: {review_date}\n"
        f"- Total requirements: {summary['total_requirements']}\n"
        f"- Closed requirements: {summary['closed_requirements']}\n"
        f"- In-work requirements: {summary['in_work_requirements']}\n"
        f"- Blocked requirements: {summary['blocked_requirements']}\n"
        f"- Planned requirements: {summary['planned_requirements']}\n"
        f"- Overall readiness: {summary['readiness_percent']}%\n"
        f"- Blocked cases: {summary['blocked_cases']}\n"
        f"- Overdue cases: {summary['overdue_cases']}\n"
        f"- Approved evidence items: {summary['approved_evidence']}\n\n"
        "## Errors\n\n"
        f"{errors}\n\n"
        "## Warnings\n\n"
        f"{warnings}\n"
    )


def _render_dashboard_html(result: ReadinessResult, review_date: str) -> str:
    summary = result.summary
    cards = [
        ("Overall readiness", f"{summary['readiness_percent']}%"),
        ("Blocked cases", str(summary["blocked_cases"])),
        ("Overdue cases", str(summary["overdue_cases"])),
        ("Approved evidence", str(summary["approved_evidence"])),
    ]
    card_html = "\n".join(
        f"<article class=\"metric-card\"><span>{escape(label)}</span><strong>{escape(value)}</strong></article>"
        for label, value in cards
    )

    subsystem_table = _render_table(
        result.subsystem_rows,
        ["subsystem", "total_requirements", "closed_requirements", "blocked_requirements", "overdue_requirements", "readiness_percent"],
        "No subsystem data available.",
    )
    method_table = _render_table(
        result.method_rows,
        ["method", "total_cases", "closed_cases", "blocked_cases", "overdue_cases"],
        "No verification methods available.",
    )
    open_items_table = _render_table(
        result.open_item_rows,
        ["case_id", "requirement_id", "subsystem", "status", "owner", "due_date", "overdue", "blocking_issue"],
        "No open verification items.",
    )
    requirement_table = _render_table(
        result.requirement_rows,
        ["id", "title", "subsystem", "status", "owner", "due_date", "case_count", "overdue"],
        "No requirements available.",
    )
    validation_items = "".join(f"<li>{escape(message)}</li>" for message in (result.errors or ["None"]))
    warning_items = "".join(f"<li>{escape(message)}</li>" for message in (result.warnings or ["None"]))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Verification Readiness Dashboard</title>
  <style>
    :root {{
      --bg: #f4efe4;
      --panel: rgba(255, 251, 243, 0.88);
      --ink: #1f2a2e;
      --muted: #5d6a6d;
      --accent: #0f766e;
      --accent-dark: #0b4f4a;
      --warn: #b45309;
      --danger: #991b1b;
      --line: rgba(31, 42, 46, 0.12);
      --shadow: 0 18px 40px rgba(23, 38, 44, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Avenir Next", "Segoe UI", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(15, 118, 110, 0.18), transparent 32%),
        radial-gradient(circle at top right, rgba(180, 83, 9, 0.12), transparent 28%),
        linear-gradient(180deg, #f8f4eb 0%, var(--bg) 100%);
    }}
    main {{
      width: min(1180px, calc(100% - 32px));
      margin: 0 auto;
      padding: 32px 0 56px;
    }}
    .hero {{
      background: linear-gradient(135deg, rgba(15, 118, 110, 0.92), rgba(11, 79, 74, 0.92));
      color: #f7f7f2;
      border-radius: 28px;
      padding: 32px;
      box-shadow: var(--shadow);
      position: relative;
      overflow: hidden;
    }}
    .hero::after {{
      content: "";
      position: absolute;
      width: 280px;
      height: 280px;
      border-radius: 999px;
      right: -80px;
      top: -110px;
      background: rgba(255, 255, 255, 0.08);
    }}
    h1, h2 {{
      font-family: "Baskerville", "Georgia", serif;
      margin: 0 0 12px;
      letter-spacing: 0.02em;
    }}
    p {{
      margin: 0;
      line-height: 1.6;
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: 1.4fr 1fr;
      gap: 20px;
      position: relative;
      z-index: 1;
    }}
    .hero-note {{
      padding: 18px;
      border-radius: 18px;
      background: rgba(255, 255, 255, 0.12);
      backdrop-filter: blur(6px);
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
      margin: 24px 0 8px;
    }}
    .metric-card, section {{
      background: var(--panel);
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
    }}
    .metric-card {{
      border-radius: 22px;
      padding: 22px;
      min-height: 132px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .metric-card span {{
      color: var(--muted);
      font-size: 0.92rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    .metric-card strong {{
      font-size: 2rem;
      color: var(--accent-dark);
    }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      margin-top: 18px;
    }}
    section {{
      border-radius: 24px;
      padding: 22px;
      overflow: hidden;
    }}
    .wide {{
      grid-column: 1 / -1;
    }}
    .section-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 12px;
      margin-bottom: 14px;
    }}
    .section-head span {{
      color: var(--muted);
      font-size: 0.92rem;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.94rem;
    }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      font-size: 0.8rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.06em;
    }}
    tr:last-child td {{
      border-bottom: 0;
    }}
    ul {{
      margin: 0;
      padding-left: 20px;
    }}
    .footnote {{
      margin-top: 18px;
      color: var(--muted);
      font-size: 0.92rem;
    }}
    @media (max-width: 860px) {{
      .hero-grid, .grid {{
        grid-template-columns: 1fr;
      }}
      main {{
        width: min(100% - 18px, 1180px);
      }}
    }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <div class="hero-grid">
        <div>
          <h1>Verification Readiness Dashboard</h1>
          <p>Autonomous Emergency Supply Drone System review pack. This dashboard connects requirement status, verification progress, and evidence maturity for a review dated {escape(review_date)}.</p>
        </div>
        <div class="hero-note">
          <h2>Review focus</h2>
          <p>Surface blocked cases, overdue work, and subsystem readiness gaps before the next verification control board.</p>
        </div>
      </div>
    </section>
    <div class="metrics">
      {card_html}
    </div>
    <div class="grid">
      <section>
        <div class="section-head"><h2>Subsystem Readiness</h2><span>Requirement closure by subsystem</span></div>
        {subsystem_table}
      </section>
      <section>
        <div class="section-head"><h2>Method Breakdown</h2><span>Verification case health by method</span></div>
        {method_table}
      </section>
      <section class="wide">
        <div class="section-head"><h2>Open Items</h2><span>Blocked items are sorted first, then overdue work</span></div>
        {open_items_table}
      </section>
      <section class="wide">
        <div class="section-head"><h2>Requirement Register</h2><span>One row per requirement</span></div>
        {requirement_table}
      </section>
      <section>
        <div class="section-head"><h2>Validation Errors</h2><span>Repository consistency issues</span></div>
        <ul>{validation_items}</ul>
      </section>
      <section>
        <div class="section-head"><h2>Validation Warnings</h2><span>Non-fatal review observations</span></div>
        <ul>{warning_items}</ul>
      </section>
    </div>
    <p class="footnote">Generated from CSV source data using the local CLI exporter. This artifact is intended for portfolio review, not operational use.</p>
  </main>
</body>
</html>
"""


def _render_table(rows: Iterable[Mapping[str, str]], columns: list[str], empty_message: str) -> str:
    row_list = list(rows)
    if not row_list:
        return f"<p>{escape(empty_message)}</p>"
    header_html = "".join(f"<th>{escape(column.replace('_', ' '))}</th>" for column in columns)
    body_html = []
    for row in row_list:
        body_html.append(
            "<tr>" + "".join(f"<td>{escape(str(row.get(column, '')))}</td>" for column in columns) + "</tr>"
        )
    return f"<table><thead><tr>{header_html}</tr></thead><tbody>{''.join(body_html)}</tbody></table>"

