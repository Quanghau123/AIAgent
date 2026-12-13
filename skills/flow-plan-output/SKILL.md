---
name: flow-plan-output
description: >
  Chuẩn format để ghi file plan sau khi đã breakdown xong các phase.
  Dùng khi user nói "tạo plan file", "tạo output plan file", hoặc "lưu plan ra file".
  Kích hoạt sau khi skill `flow-task-breakdown` đã hoàn tất và user muốn lưu plan ra đĩa.
  KHÔNG dùng khi user chỉ hỏi/trao đổi về plan nhưng chưa muốn ghi file.
---

# Format output plan

Định nghĩa format chuẩn cho tài liệu implementation plan.

---

## Điều kiện tiên quyết

- Skill `flow-task-breakdown` đã hoàn tất phân tích phase
- Có requirement file tại `docs/requirements/<artifact-group-slug>-requirement.md` đã qua **Mechanical Clarification Gate** (`**Clarification Rounds:** >= 1` hoặc `Bypassed by user`)
- Requirement không còn mục `OPEN (BLOCKING)` của `flow-spec-review` (`**Spec Review:**` không phải `Has OPEN (BLOCKING)`; đã chốt, hoặc user đã chấp nhận rủi ro rõ ràng)

---

## Quy ước đường dẫn file

```
docs/plans/<artifact-group-slug>-plan.md
```

Lưu ý: Luôn lưu file trực tiếp dưới thư mục phẳng để các Agent dễ truy xuất. Không tạo thêm thư mục con trừ khi repository đích có quy ước phân nhóm riêng đã xác nhận.

---

## Các bước

### Bước 1 — Xác định slug của file

Dùng cùng slug với requirement file tương ứng để đảm bảo traceability.

### Bước 2 — Tạo file theo template bên dưới

Điền đầy đủ mọi section bằng thông tin từ phân tích của `flow-task-breakdown`. Không để lại
placeholder text — nếu section nào không có dữ liệu thì xoá section đó.

### Bước 3 — Thông báo user

After writing the file, notify in Vietnamese:

> "Đã ghi plan tại `docs/plans/<artifact-group-slug>-plan.md`. Bạn có thể annotate trực tiếp vào file, sau đó gọi implement-agent để bắt đầu implement."

### Bước 4 — Dừng lại

Không bắt đầu implement. File plan là output cuối cùng của skill này.

---

## Template đầy đủ

````markdown
# Plan: [Tên Feature]

**Ngày:** [YYYY-MM-DD]
**Requirement:** docs/requirements/<artifact-group-slug>-requirement.md
**Trạng thái:** Draft — chờ annotation từ user
**Estimated phases:** [N]

---

## Tổng quan kiến trúc

[Mô tả ngắn gọn approach — 3-5 câu.
Giải thích tại sao chọn approach này, không phải approach khác.
Các module và layer nào sẽ bị ảnh hưởng.]

[Nếu feature có từ 2 entity trở lên và có quan hệ với nhau, thêm ASCII diagram:
```
Entity A (1) ──── (N) Entity B (N) ──── (N) Entity C
                           │
                   JoinTable (join table)
```
Single entity không cần diagram.]

---

## Thiết Kế Cơ Sở Dữ Liệu Ban Đầu (Database Design Baseline)

> **Bắt buộc cho mọi tính năng mới**: Thiết lập chuẩn schema CSDL trước khi code để làm chân đế vững chắc cho toàn bộ hệ thống.

### 1. Bảng, Khóa Chính & Khóa Ngoại
- **Bảng `<Table1>`**: Khóa chính `Id` (Guid/UUIDv7 hoặc BigInt). Khóa ngoại trỏ tới...
- **Bảng `<Table2>`**: Khóa chính `Id`. Khóa ngoại `Table1Id` (Restrict/Cascade/SetNull).

### 2. Quan Hệ & Bội Số (Cardinality)
- `<Table1>` (1) ──── (N) `<Table2>`
- Mối quan hệ N-N được liên kết qua bảng nối `<Table1Table2Link>`.

### 3. Chiến Lược Index & Khóa Duy Nhất (Indexing Strategy)
- Index tìm kiếm/lọc: `IX_<Table>_<Column>` cho các trường thường nằm trong `WHERE`, `ORDER BY` hoặc phân trang.
- Unique Index: `UX_<Table>_<Code>` bảo vệ dữ liệu chống trùng lặp và race condition tại mức DB.

### 4. Ma Trận Dữ Liệu Tính Toán (Derived Data: Realtime vs Persist)
- **Tính Realtime**: Các trường biến động thời gian (`Age`, `IsExpired`) hoặc chỉ hiển thị UI $\rightarrow$ Đẩy vào Projection `Select` DTO.
- **Lưu Cứng (Persist / Computed Stored)**: Các trường cần Filter, Sort, Pagination hoặc Audit Snapshot lịch sử thanh toán bất biến $\rightarrow$ Lưu cứng vào cột bảng.

### 5. Ràng Buộc & Nullability
- Quy định rõ ràng `NOT NULL`, `NULL`, kiểu dữ liệu và giá trị mặc định cho từng cột.

---

## Phân tích codebase liên quan

[Những file/pattern đã đọc và sẽ ảnh hưởng đến implementation.
Base class hoặc pattern tương tự đang được dùng.]

---

## Phases

### Phase 1: [Tên — ví dụ: Domain Layer] | Simple/Medium/Complex

**Mục tiêu:** [1 câu mô tả rõ mục tiêu]

**Files thay đổi:**
- `src/[path]/[FileName].cs` — Tạo mới / Sửa / Xóa

**Verify bằng:** dotnet build / dotnet test --filter "[TestName]"

**Annotation space:**
<!-- Bạn có thể thêm ghi chú hoặc chỉnh sửa ở đây -->

---

### Phase 2: [Tên] | Simple/Medium/Complex

[Lặp lại format Phase 1]

---

## Checklist hoàn thành

- [ ] Phase 1: [tên]
- [ ] Phase 2: [tên]
- [ ] Phase N: [tên]
- [ ] dotnet build: 0 errors
- [ ] dotnet test: tất cả passed

---

## Quyết định kiến trúc

| Quyết định | Lý do chọn | Thay vì |
|------------|------------|---------|
| [Chọn X] | [Vì sao X phù hợp hơn] | [Y — không chọn vì] |

---

## Rủi ro và lưu ý

- [Điểm cần chú ý khi implement]
- [Dependency với feature khác nếu có]

---

## Pre-Implementation Gate

> BẮT BUỘC. `implement-agent` chỉ bắt đầu khi mọi mục dưới đây là `[x]`. Chỉ người dùng được tick; plan-agent để trống khi mới ghi file.

- [ ] Requirement đã qua Mechanical Clarification Gate (`**Clarification Rounds:** >= 1` hoặc `Bypassed by user`) và không còn mục `OPEN (BLOCKING)` của `flow-spec-review` (hoặc user chấp nhận rủi ro bằng văn bản ở mục "Rủi ro và lưu ý")
- [ ] Không còn câu hỏi tồn đọng chặn trong requirement
- [ ] Database Design Baseline đã được user duyệt (nếu có thay đổi schema)
- [ ] Gate 1 (`aiagent-test-crafting`): Blast Radius và ma trận test case đã được chốt cho các phase
- [ ] User đã nắm migration note (agent không tự tạo hoặc chạy migration)

---

*File này là output của Plan Agent.
Bước tiếp theo: bạn review, annotate trực tiếp vào file,
rồi gọi implement-agent với file plan này.*
````

---

## Lỗi thường gặp cần tránh

- Để placeholder text trong file cuối cùng
- Viết plan trước khi `flow-task-breakdown` phân tích xong các phase
- Tiếp tục implement sau khi đã ghi xong file

---

## Done when:
- File plan được tạo đúng cú pháp, đầy đủ các phase, có sẵn phần Database Design Baseline và section `## Pre-Implementation Gate`.

## Next step:
- Người dùng review, annotate và phê duyệt plan trước khi bàn giao cho implement-agent.


