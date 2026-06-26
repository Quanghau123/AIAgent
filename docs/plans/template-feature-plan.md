# Plan Template

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/plans/<artifact-group-slug>-plan.md
```

---
# Plan: <Tên feature / task>

**Ngày:** <YYYY-MM-DD>  
**Artifact group slug:** <artifact-group-slug>  
**Tác giả:** <Plan Agent>  
**Requirement:** <Đường dẫn requirement hoặc link ticket>  
**Trạng thái:** Draft | Reviewed | Approved | Updated theo requirement finalized  
**Estimated phases:** <Số phase dự kiến>  
**Target branch:** <optional>

---

## 1. Scope

Mô tả ngắn gọn feature này sẽ làm gì.

Ví dụ:

Feature này bổ sung luồng `<tên luồng>` cho `<actor/user>`, bao gồm:

- <Chức năng 1>
- <Chức năng 2>
- <Chức năng 3>

Các layer/module bị ảnh hưởng:

- `<Module A>`
- `<Module B>`
- `<Web/API>`
- `<Migrator/Database nếu có>`

---

## 2. Out of scope

Những phần **không làm trong plan này**, để tránh implement-agent hoặc dev mở rộng quá tay.

- <Không làm A>
- <Không làm B>
- <Không đổi C>
- <Không thêm behavior D nếu requirement chưa yêu cầu>

---

## 3. Tổng quan kiến trúc

Mô tả hướng thiết kế tổng thể, pattern cần giữ, module nào sở hữu logic nào, controller/service/query/repository đi theo hướng nào.

```text
<Actor / Module A> ──── <Relationship> ──── <Module / Entity B>
        │
        └──── <Luồng xử lý chính>
```
