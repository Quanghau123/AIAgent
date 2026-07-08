# Requirement Template

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/requirements/<PROJECT_KEY>/<artifact-group-slug>-requirement.md
```

---
# <Tên feature / Requirement title>

**Ngày tạo:** <YYYY-MM-DD>  
**Artifact group slug:** <artifact-group-slug>  
**Tác giả:** <BA Agent>  
**Trạng thái:** Draft | Reviewed | Approved | Updated  
**Nguồn yêu cầu:** <ticket/link/user request/meeting note nếu có>  
**Module/Area liên quan:** <Module/Feature/Business area>

---

## Change Control / Clarification Log

| Ngày | Nguồn clarification | Quyết định mới nhất | Decision cũ bị thay thế | Artifact cần sync |
|---|---|---|---|---|
| `<YYYY-MM-DD>` | `<user/ticket/meeting>` | `<decision>` | `<decision cũ hoặc N/A>` | `<plan/test/report/new_flow>` |

Rule: nếu field/route/filter/AC bị bỏ hoặc đổi, ghi rõ keyword cũ để plan/test/report có thể tự kiểm tra stale decision.
## 1. Business Context

### Vấn đề đang giải quyết

Mô tả vấn đề hiện tại của business/user/system.

Nên trả lời rõ:

- Hiện tại user/admin/system đang bị vướng gì?
- Luồng hiện tại bị thiếu bước nào?
- Vấn đề này gây ảnh hưởng gì tới vận hành, doanh thu, trải nghiệm, dữ liệu, đối soát, bảo mật, hoặc hiệu năng?
- Vì sao cần làm feature này ở thời điểm hiện tại?

Ví dụ format:

```text
Hiện tại <actor> đã có thể <khả năng hiện tại>, nhưng chưa thể <khả năng còn thiếu>.
Điều này khiến <tác động nghiệp vụ>.
Feature này bổ sung <năng lực mới> để <kết quả mong muốn>.
```
