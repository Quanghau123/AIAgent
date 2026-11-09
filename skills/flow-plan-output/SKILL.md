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

- Skill `task-breakdown` đã hoàn tất phân tích phase
- Có requirement file tại `docs/requirements/<PROJECT_KEY>/<artifact-group-slug>-requirement.md`
- Đã xác định `PROJECT_KEY` an toàn theo convention của repository hiện tại.

---

## Quy ước đường dẫn file

```
docs/plans/<PROJECT_KEY>/<artifact-group-slug>-plan.md
```

`PROJECT_KEY` chỉ được dùng làm tên thư mục con an toàn: không chứa `..`, `/`, `\`, dấu cách, path tuyệt đối hoặc ký tự control. Nếu chưa xác định được `PROJECT_KEY`, phải dừng và hỏi user; không tạo file trực tiếp dưới `docs/plans/`.

---

## Các bước

### Bước 1 — Xác định slug của file

Dùng cùng slug với requirement file tương ứng để đảm bảo traceability.

### Bước 2 — Tạo file theo template bên dưới

Điền đầy đủ mọi section bằng thông tin từ phân tích của `task-breakdown`. Không để lại
placeholder text — nếu section nào không có dữ liệu thì xoá section đó.

### Bước 3 — Thông báo user

After writing the file, notify in Vietnamese:

> "Đã ghi plan tại `docs/plans/<PROJECT_KEY>/<artifact-group-slug>-plan.md`. Bạn có thể annotate trực tiếp vào file, sau đó gọi implement-agent để bắt đầu implement."

### Bước 4 — Dừng lại

Không bắt đầu implement. File plan là output cuối cùng của skill này.

---

## Template đầy đủ

````markdown
# Plan: [Tên Feature]

**Ngày:** [YYYY-MM-DD]
**Requirement:** docs/requirements/<PROJECT_KEY>/<artifact-group-slug>-requirement.md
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

*File này là output của Plan Agent.
Bước tiếp theo: bạn review, annotate trực tiếp vào file,
rồi gọi implement-agent với file plan này.*
````

---

## Lỗi thường gặp cần tránh

- Để placeholder text trong file cuối cùng
- Viết plan trước khi `task-breakdown` phân tích xong các phase
- Tiếp tục implement sau khi đã ghi xong file

