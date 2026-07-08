# Plan Template

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/plans/<PROJECT_KEY>/<artifact-group-slug>-plan.md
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

## Pre-Implementation Gate (Bắt Buộc)

Trước khi bất kỳ code nào được viết từ plan này, các điều kiện sau phải đáp ứng:

1. **Requirement đã rõ:** có file `docs/requirements/<PROJECT_KEY>/<artifact-group-slug>-requirement.md` ở trạng thái `Approved` hoặc user confirm không cần requirement file.
2. **Brainstorm đã đóng:** (nếu có) không còn open question cản trở implement.
3. **BA context đã nạp:** (nếu có business) agent đã đọc BA doc nhỏ đúng module/action và không còn ambiguity về slug.
4. **User confirm:** user review plan và annotate (nếu cần); không implement nếu user chưa approve plan.
5. **Artifact sync:** nếu user vừa clarify/đổi quyết định, requirement và plan cùng slug đã sync 100%, không còn stale field/route/AC cũ.
**Rule:** Không implement nếu thiếu bất kỳ điều kiện nào ở trên. Nếu thiếu, ghi blocker trong delivery report và hỏi user. Nếu user yêu cầu emergency skip gate, ghi rõ lý do trong report và proceed.

## Checklist Gate

- [ ] Requirement file có status Approved/Không cần
- [ ] BA context đã nạp và slug rõ ràng
- [ ] Plan đã được user review/annotate
- [ ] Requirement/plan đã sync sau clarification mới nhất
- [ ] Đã tìm keyword cũ/mới để loại stale decision
- [ ] Nếu skip gate, lý do đã ghi trong report

## Change Control / Clarification Log

| Ngày | Clarification/Decision mới nhất | Artifact đã cập nhật | Keyword stale đã kiểm tra | Cần user confirm lại? |
|---|---|---|---|---|
| `<YYYY-MM-DD>` | `<decision>` | `<requirement/plan/test/report>` | `<keyword cũ/mới hoặc N/A>` | `<Có/Không>` |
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
