#!/usr/bin/env python3
"""Python runner and input validator for api-pagination-cursor-keyset."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "033",
  "slug": "api-pagination-cursor-keyset",
  "title": "Scalable Cursor and Keyset Pagination vs Offset Pitfalls",
  "description": "Implements deterministic cursor and keyset pagination for large datasets, eliminating OFFSET performance degradation, duplicate rows, and skipped items under concurrent writes.",
  "category": "Backend & API Architecture",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Sort Order & Filters",
      "detail": "Primary sort column(s), direction (ASC/DESC), and filter parameters."
    },
    {
      "field": "Database & Indexes",
      "detail": "SQL engine (PostgreSQL/MySQL) and existing composite indexes."
    },
    {
      "field": "API Style",
      "detail": "REST (data, next_cursor, has_more) or GraphQL Relay (edges, pageInfo)."
    },
    {
      "field": "UI Requirements",
      "detail": "Infinite scroll / Next-Prev buttons vs arbitrary page-number jumping."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Establish Deterministic Sort & Composite Index",
      "actions": [
        "Append a unique immutable column (id or ulid) as the final tie-breaker in ORDER BY.",
        "Create a matching composite B-Tree index in exact sort order (for example, INDEX idx_orders_tenant_created_id ON orders (tenant_id, created_at DESC, id DESC))."
      ]
    },
    {
      "stepTitle": "Build Keyset Seek Predicate",
      "actions": [
        "Replace OFFSET with tuple comparison: WHERE (created_at, id) < ($cursor_ts, $cursor_id) for descending order.",
        "Verify with EXPLAIN ANALYZE that the query uses an Index Scan without sorting or scanning skipped rows."
      ]
    },
    {
      "stepTitle": "Encode and Validate Opaque Cursors",
      "actions": [
        "Serialize cursor fields into compact JSON and Base64URL-encode (optionally HMAC-sign) the token.",
        "Validate decoded cursor types and reject malformed cursors with HTTP 400 Bad Request."
      ]
    },
    {
      "stepTitle": "Compute Page Metadata Efficiently",
      "actions": [
        "Query LIMIT (page_size + 1); if N + 1 rows return, trim the extra row and set has_more = true.",
        "Omit exact total_count on large tables unless explicitly required, or serve cached/estimated counts."
      ]
    },
    {
      "stepTitle": "Test Under Concurrent Insertions",
      "actions": [
        "Write an integration test inserting new rows mid-pagination and assert zero duplicate or skipped records.",
        "Test boundary conditions: empty result set, exact page_size match, and invalid/expired cursors."
      ]
    }
  ],
  "rules": [
    "Descending seek predicate: (col1, id) < (last_col1, last_id); Ascending: (col1, id) > (last_col1, last_id).",
    "Always clamp requested limit: effective_limit = clamp(req.limit ?? 25, 1, 100).",
    "Never expose raw SQL column names or unvalidated filter expressions inside client-supplied cursor strings."
  ],
  "pitfalls": [
    "Paginating on a non-unique column like created_at without an id tie-breaker, silently dropping rows that share the same timestamp.",
    "Running SELECT COUNT(*) on multi-million-row filtered tables on every page request, saturating database CPU.",
    "Using OFFSET 100000 LIMIT 25, forcing the database to read and discard 100,000 rows per request."
  ],
  "checklist": [
    "Composite index migration matching exact ORDER BY tuple.",
    "Cursor encode/decode helper with strict input validation.",
    "Query implementation using LIMIT + 1 without OFFSET.",
    "EXPLAIN ANALYZE verification and concurrent-write pagination test."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
