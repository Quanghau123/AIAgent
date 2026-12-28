# Plan Template

## File Naming

Mọi artifact liên quan cùng một chức năng phải dùng chung `artifact-group-slug` ở đầu tên file. Xem `docs/ARTIFACT_NAMING.md`.

```text
docs/plans/<artifact-group-slug>-plan.md
```

---
# Plan: <Tên feature / task>

**Ngày:** <YYYY-MM-DD>.  
**Artifact group slug:** <artifact-group-slug>.  
**Tác giả:** <Plan Agent>.  
**Requirement:** <Đường dẫn requirement hoặc link ticket>.  
**Goal (đối chiếu prompt gốc):** <1–2 câu mục tiêu gốc của user>.  
**Done means:** <Tiêu chí hoàn thành đo kiểm được>.  
**Trạng thái:** Draft | Reviewed | Approved | Updated theo requirement finalized.  
**Estimated phases:** <Số phase dự kiến>.  
**Target branch:** <optional>.

---

## Pre-Implementation Gate (Bắt Buộc)

Trước khi bất kỳ code nào được viết từ plan này, các điều kiện sau phải đáp ứng:

0. **Goal Alignment Gate (Chống Goal Drift):** `Goal` và `Done means` đã được đối chiếu khớp với **prompt gốc của user**; không bị trôi mục tiêu từ ngữ cảnh chat/tính năng cũ (nếu phát hiện lệch chủ đề thì đã dừng hoặc tách phiên chat / worktree mới).
1. **Requirement đã rõ & Mechanical Clarification Gate:** có file `docs/requirements/<artifact-group-slug>-requirement.md` với `**Clarification Rounds:** >= 1` (hoặc `Bypassed by user`), trạng thái `Approved` hoặc user confirm không cần requirement file.
2. **Spec Review Gate:** requirement không còn mục `OPEN (BLOCKING)` của `flow-spec-review` (dòng `**Spec Review:** Resolved` hoặc user đã chấp nhận rủi ro bằng văn bản).
3. **Brainstorm đã đóng:** (nếu có) không còn open question cản trở implement.
4. **BA context đã nạp:** (nếu có business) agent đã đọc BA doc nhỏ đúng module/action và không còn ambiguity về slug.
5. **Gate 1 (`aiagent-test-crafting`):** Blast Radius và ma trận test case đã được chốt cho các phase.
6. **User confirm:** user review plan và annotate (nếu cần); không implement nếu user chưa approve plan.
7. **Artifact sync:** nếu user vừa clarify/đổi quyết định, requirement và plan cùng slug đã sync 100%, không còn stale field/route/AC cũ.
**Rule:** Không implement nếu thiếu bất kỳ điều kiện nào ở trên. Nếu thiếu, ghi blocker trong delivery report và hỏi user. Nếu user yêu cầu emergency skip gate, ghi rõ lý do trong report và proceed.

## Checklist Gate

- [ ] Goal Alignment Gate: `Goal` & `Done means` khớp với prompt gốc của user, không có Goal Drift từ ngữ cảnh chat cũ (hoặc đã tách phiên/worktree mới)
- [ ] Requirement file đã qua Mechanical Clarification Gate (`Clarification Rounds >= 1` hoặc `Bypassed by user`) và có status Approved/Không cần
- [ ] Không còn mục `OPEN (BLOCKING)` của `flow-spec-review`
- [ ] BA context đã nạp và slug rõ ràng
- [ ] Gate 1 (`aiagent-test-crafting`) đã chốt Blast Radius & test matrix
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

---

## 4. Thiết Kế Cơ Sở Dữ Liệu Ban Đầu (Database Design Baseline)

> **Bắt buộc cho mọi tính năng mới**: Chốt bảng, khóa chính/ngoại, chỉ mục và ma trận dữ liệu tính toán trước khi viết code logic.

- **Bảng, Khóa Chính & Khóa Ngoại:** `<Table1>` (`Id` UUIDv7/BigInt), `<Table2>` (FK `Restrict`/`Cascade`).
- **Quan Hệ & Bội Số:** `<Table1>` (1) ──── (N) `<Table2>` (hoặc bảng nối N-N).
- **Indexing & Unique Strategy:** `IX_<Table>_<Column>` cho lọc/phân trang; `UX_<Table>_<Code>` chống trùng/race condition.
- **Ma Trận Derived Data:** Realtime Projection DTO vs Persist/Snapshot column.
- **Nullability & Constraints:** Quy định rõ `NOT NULL`, `NULL`, kiểu dữ liệu và giá trị mặc định.
