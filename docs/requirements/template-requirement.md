# Requirement Template

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/requirements/<artifact-group-slug>-requirement.md
```

---
# <Tên feature / Requirement title>

**Ngày tạo:** <YYYY-MM-DD>.  
**Artifact group slug:** <artifact-group-slug>.  
**Tác giả:** <BA Agent>.  
**Trạng thái:** Draft | Reviewed | Approved | Updated.  
**Clarification Rounds:** <n> | Bypassed by user  
**Spec Review:** Not reviewed | Has OPEN (BLOCKING) | Resolved  
**Nguồn yêu cầu:** <ticket/link/user request/meeting note nếu có>.  
**Module/Area liên quan:** <Module/Feature/Business area>.

> **Mechanical Clarification Gate:** `**Clarification Rounds:**` phải `>= 1` (số vòng hỏi-đáp thực tế với user) hoặc `Bypassed by user` nếu user tường minh bỏ qua bước hỏi làm rõ; giá trị `0` (không bypass) hoặc `**Spec Review:** Has OPEN (BLOCKING)` sẽ bị `orchestrator-agent` và `plan-agent` chặn lên plan.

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

---

## 2. Actors

| Actor | Vai trò | Quyền hạn |
|---|---|---|
| `<Actor 1>` | `<mô tả>` | `<được phép làm gì>` |

---

## 3. Business Rules

> ⚠️ Chỉ được **append**. Nếu BR mới conflict với BR đã có → bắt buộc hỏi user trước khi ghi.

| Mã | Quy tắc | Ví dụ |
|---|---|---|
| `BR-01` | `<Quy tắc cụ thể, có số liệu>` | `<Ví dụ minh họa>` |

---

## Phase 1 — `<Tên Phase>`

**Status:** Draft
**Spec Review:** Not reviewed

> `Spec Review` nhận một trong ba giá trị: `Not reviewed` · `Has OPEN (BLOCKING)` · `Resolved`. Chỉ `flow-spec-review` được đổi giá trị này; BA luôn ghi `Not reviewed` khi tạo mới. `plan-agent` đọc dòng này ở Intake Gate.

### Description

`<1 câu mô tả tóm tắt về những gì phase này thực hiện>`

### Feature 1: `<Tên tính năng>`

`<3–5 câu mô tả chi tiết tính năng này: đối tượng sử dụng, luồng chính, điều kiện đặc biệt, giới hạn nghiệp vụ nếu có>`

**Output data:**
- `<Dữ liệu tạo ra / trả về, ai nhận>`

**Acceptance Criteria:**

- [ ] `<Điều kiện thành công — happy path>`
- [ ] `<Validation rule cụ thể>`
- [ ] `<Edge case hoặc lỗi: mô tả điều kiện và kết quả/thông báo lỗi mong đợi>`

**Dependencies:**
- `<Module/feature khác mà tính năng này phụ thuộc vào>`

#### Vấn đề cần làm rõ và thảo luận

> Do `flow-spec-review` điền ngay cuối từng Feature (khuôn mẫu: `skills/flow-spec-review/references/step-output-template.md`). BA để trống mục này; không viết nội dung kỹ thuật vào đây.

---

## Câu hỏi còn tồn đọng

- [ ] `<Câu hỏi chưa có câu trả lời — cần confirm trước khi plan>`
- [ ] `<Assumption cần verify>`
- *(Mục `OPEN (BLOCKING)` từ `flow-spec-review` phải được liệt kê lại ở đây dưới dạng một dòng trỏ về Feature tương ứng.)*
