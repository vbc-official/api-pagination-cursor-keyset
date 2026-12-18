# Scalable Cursor and Keyset Pagination vs Offset Pitfalls (Phân trang Cursor và Keyset Mở rộng Cao Khắc phục Nhược điểm OFFSET)

> **Category / Danh mục:** Backend & API Architecture | **Repository:** `vbc-official/api-pagination-cursor-keyset` | **License:** MIT

- **EN:** Implements deterministic cursor and keyset pagination for large datasets, eliminating OFFSET performance degradation, duplicate rows, and skipped items under concurrent writes.
- **VI:** **Phân trang Cursor và Keyset Mở rộng Cao Khắc phục Nhược điểm OFFSET** - Triển khai phân trang cursor và keyset tất định cho tập dữ liệu lớn, loại bỏ suy giảm hiệu năng của OFFSET, trùng lặp bản ghi và bỏ sót dữ liệu khi có ghi đồng thời.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Scalable Cursor and Keyset Pagination vs Offset Pitfalls** (**Phân trang Cursor và Keyset Mở rộng Cao Khắc phục Nhược điểm OFFSET**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Paginating feeds, audit logs, orders, or search results exceeding 10,000+ rows where OFFSET/LIMIT degrades linearly.
- Preventing duplicate or skipped records when new items are inserted or deleted while a user pages through results.
- Designing clean, opaque pagination tokens for REST or GraphQL APIs.

**Sample Prompts (EN / VI):**
- *"Use `api-pagination-cursor-keyset` to execute Scalable Cursor and Keyset Pagination vs Offset Pitfalls for my current project."*
- *"Áp dụng skill `api-pagination-cursor-keyset` (Phân trang Cursor và Keyset Mở rộng Cao Khắc phục Nhược điểm OFFSET) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Scalable Cursor and Keyset Pagination vs Offset Pitfalls."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Total order tie-breaker: keyset pagination requires a deterministic, unique sort tuple such as (created_at DESC, id DESC).
- Opaque cursors: encode cursor state (Base64URL JSON or HMAC-signed token) so clients treat it as an opaque string rather than SQL internals.
- Fetch limit + 1: query N + 1 rows to determine has_next_page in a single query without running expensive SELECT COUNT(*).

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Sort Order & Filters** | Primary sort column(s), direction (ASC/DESC), and filter parameters. |
| **Database & Indexes** | SQL engine (PostgreSQL/MySQL) and existing composite indexes. |
| **API Style** | REST (data, next_cursor, has_more) or GraphQL Relay (edges, pageInfo). |
| **UI Requirements** | Infinite scroll / Next-Prev buttons vs arbitrary page-number jumping. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Sort Order & Filters": "<Primary sort column(s), direction (ASC/DESC), an>",
  "Database & Indexes": "<SQL engine (PostgreSQL/MySQL) and existing compo>",
  "API Style": "<REST (data, next_cursor, has_more) or GraphQL Re>",
  "UI Requirements": "<Infinite scroll / Next-Prev buttons vs arbitrary>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Establish Deterministic Sort & Composite Index
  - Append a unique immutable column (id or ulid) as the final tie-breaker in ORDER BY.
  - Create a matching composite B-Tree index in exact sort order (for example, INDEX idx_orders_tenant_created_id ON orders (tenant_id, created_at DESC, id DESC)).

### Step 2: Build Keyset Seek Predicate
  - Replace OFFSET with tuple comparison: WHERE (created_at, id) < ($cursor_ts, $cursor_id) for descending order.
  - Verify with EXPLAIN ANALYZE that the query uses an Index Scan without sorting or scanning skipped rows.

### Step 3: Encode and Validate Opaque Cursors
  - Serialize cursor fields into compact JSON and Base64URL-encode (optionally HMAC-sign) the token.
  - Validate decoded cursor types and reject malformed cursors with HTTP 400 Bad Request.

### Step 4: Compute Page Metadata Efficiently
  - Query LIMIT (page_size + 1); if N + 1 rows return, trim the extra row and set has_more = true.
  - Omit exact total_count on large tables unless explicitly required, or serve cached/estimated counts.

### Step 5: Test Under Concurrent Insertions
  - Write an integration test inserting new rows mid-pagination and assert zero duplicate or skipped records.
  - Test boundary conditions: empty result set, exact page_size match, and invalid/expired cursors.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Descending seek predicate: (col1, id) < (last_col1, last_id); Ascending: (col1, id) > (last_col1, last_id).
- Always clamp requested limit: effective_limit = clamp(req.limit ?? 25, 1, 100).
- Never expose raw SQL column names or unvalidated filter expressions inside client-supplied cursor strings.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Paginating on a non-unique column like created_at without an id tie-breaker, silently dropping rows that share the same timestamp.
- [!] Running SELECT COUNT(*) on multi-million-row filtered tables on every page request, saturating database CPU.
- [!] Using OFFSET 100000 LIMIT 25, forcing the database to read and discard 100,000 rows per request.

### Verification Checklist
- [ ] Composite index migration matching exact ORDER BY tuple.
- [ ] Cursor encode/decode helper with strict input validation.
- [ ] Query implementation using LIMIT + 1 without OFFSET.
- [ ] EXPLAIN ANALYZE verification and concurrent-write pagination test.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/api-pagination-cursor-keyset.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\api-pagination-cursor-keyset` (Windows) or `~/.gemini/config/plugins/api-pagination-cursor-keyset` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/api-pagination-cursor-keyset/` into `.agents/skills/api-pagination-cursor-keyset` or `.claude/skills/api-pagination-cursor-keyset`.

### Repository Layout / Cấu trúc tệp
```text
api-pagination-cursor-keyset/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/api-pagination-cursor-keyset/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
