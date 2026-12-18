#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
