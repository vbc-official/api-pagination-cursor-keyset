---
name: api-pagination-cursor-keyset
description: >-
  Use when: Paginating feeds, audit logs, orders, or search results exceeding 10,000+ rows where OFFSET/LIMIT degrades linearly. Implements deterministic cursor and keyset pagination for large datasets, eliminating OFFSET performance degradation, duplicate rows, and skipped items under concurrent writes. Produces: Composite index migration matching exact ORDER BY tuple. | Kích hoạt khi cần: Phân trang Cursor và Keyset Mở rộng Cao Khắc phục Nhược điểm OFFSET - Triển khai phân trang cursor và keyset tất định cho tập dữ liệu lớn, loại bỏ suy giảm hiệu năng của OFFSET, trùng lặp bản ghi và bỏ sót dữ liệu khi có ghi đồng thời..
---

# Scalable Cursor and Keyset Pagination vs Offset Pitfalls (Phân trang Cursor và Keyset Mở rộng Cao Khắc phục Nhược điểm OFFSET)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Backend & API Architecture | **Repository:** `vbc-official/api-pagination-cursor-keyset`
> **VI Summary:** Triển khai phân trang cursor và keyset tất định cho tập dữ liệu lớn, loại bỏ suy giảm hiệu năng của OFFSET, trùng lặp bản ghi và bỏ sót dữ liệu khi có ghi đồng thời.

## 1. When to Use / Khi nào kích hoạt
- Paginating feeds, audit logs, orders, or search results exceeding 10,000+ rows where OFFSET/LIMIT degrades linearly.
- Preventing duplicate or skipped records when new items are inserted or deleted while a user pages through results.
- Designing clean, opaque pagination tokens for REST or GraphQL APIs.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Total order tie-breaker: keyset pagination requires a deterministic, unique sort tuple such as (created_at DESC, id DESC).
- Opaque cursors: encode cursor state (Base64URL JSON or HMAC-signed token) so clients treat it as an opaque string rather than SQL internals.
- Fetch limit + 1: query N + 1 rows to determine has_next_page in a single query without running expensive SELECT COUNT(*).

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Sort Order & Filters** | Primary sort column(s), direction (ASC/DESC), and filter parameters. |
| **Database & Indexes** | SQL engine (PostgreSQL/MySQL) and existing composite indexes. |
| **API Style** | REST (data, next_cursor, has_more) or GraphQL Relay (edges, pageInfo). |
| **UI Requirements** | Infinite scroll / Next-Prev buttons vs arbitrary page-number jumping. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Descending seek predicate: (col1, id) < (last_col1, last_id); Ascending: (col1, id) > (last_col1, last_id).
- Always clamp requested limit: effective_limit = clamp(req.limit ?? 25, 1, 100).
- Never expose raw SQL column names or unvalidated filter expressions inside client-supplied cursor strings.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Paginating on a non-unique column like created_at without an id tie-breaker, silently dropping rows that share the same timestamp.
- [!] Running SELECT COUNT(*) on multi-million-row filtered tables on every page request, saturating database CPU.
- [!] Using OFFSET 100000 LIMIT 25, forcing the database to read and discard 100,000 rows per request.

### Verification Checklist
- [ ] Composite index migration matching exact ORDER BY tuple.
- [ ] Cursor encode/decode helper with strict input validation.
- [ ] Query implementation using LIMIT + 1 without OFFSET.
- [ ] EXPLAIN ANALYZE verification and concurrent-write pagination test.
