---
name: flow-requirements-output
description: >
  Chuẩn format để ghi requirement output file sau khi đã làm rõ xong.
  Skill này dùng sau khi `flow-requirements-elicitation` hoàn tất — không dùng độc lập.
  Trigger khi `flow-requirements-elicitation` đến Step 5 (đủ rõ 7 dimensions) và sẵn sàng
  ghi output file.
---

# Format output requirement

Định nghĩa format chuẩn cho tài liệu requirement do BA Agent tạo ra.

---

## Điều kiện tiên quyết

- Skill `flow-requirements-elicitation` đã hoàn tất đủ 7 dimensions
- Đã qua **Mandatory Clarification Gate**: hoàn tất tối thiểu 1 vòng hỏi-đáp với user (`**Clarification Rounds:** >= 1`) HOẶC có yêu cầu bỏ qua tường minh từ user (`**Clarification Rounds:** Bypassed by user`). Cấm ghi file với `Clarification Rounds: 0` khi chưa có bypass.
- User đã xác nhận thông tin đã thu thập là đúng (hoặc đã xác nhận bypass)

---

## File Path Convention

```
docs/requirements/<artifact-group-slug>-requirement.md
```

**Slug rules:** lowercase, hyphen-separated, short description of the feature.

Examples: `coupon-creation`, `referral-tracking`

Lưu ý: Luôn lưu file trực tiếp dưới thư mục phẳng để các Agent dễ truy xuất. Không tạo thêm thư mục con trừ khi repository đích có quy ước phân nhóm riêng đã xác nhận.

---

## Các bước

### Step 1 — Determine the file slug

Derive the slug from the feature name confirmed during elicitation. Keep it short and descriptive.

### Step 2 — New file vs. Continuation

- **New feature:** Create the file using the Full Template below.
- **Continuation task (appending a new phase):**
  - Read the existing file first.
  - Update `## 1. Business Context > Phạm vi` if scope is being expanded:
    - Remove the old "ngoài scope" line for this feature.
    - Add new "ngoài scope" items if any remain.
  - Append the new `## Phase [N]` section at the bottom of the file (before "Câu hỏi còn tồn đọng") — BẮT BUỘC khai báo riêng **per-phase metadata** `**Clarification Rounds:** <n> | Bypassed by user` (tính riêng cho phase mới này, KHÔNG kế thừa số vòng của Phase 1) và `**Spec Review:** Not reviewed`.
  - Append new Business Rules to `## Business Rules` — see rules below.
  - Do NOT recreate or rewrite existing sections.

### Step 3 — Business Rules (append-only)

When adding new Business Rules:
- **Only append** new rows to the existing BR table. Never edit existing rows.
- Assign the next available `BR-XX` code.
- **If a new BR conflicts with an existing BR:** stop immediately and ask the user:
  > "BR mới '[nội dung]' có thể conflict với [BR-XX] đã có: '[nội dung cũ]'. Bạn muốn xử lý như thế nào?"
- Do not resolve the conflict yourself.

### Step 4 — Notify the user

After writing the file, notify the user in Vietnamese:

> "Đã ghi output tại `docs/requirements/<artifact-group-slug>-requirement.md`"

### Step 5 — Stop

Do not proceed to planning or implementation. The file is the final output of this skill.

---

## Full Template (New Feature)

````markdown
# [Tên Feature]

**Ngày tạo:** YYYY-MM-DD
**Tác giả:** BA Agent
**Clarification Rounds:** <n> | Bypassed by user
**Spec Review:** Not reviewed | Has OPEN (BLOCKING) | Resolved

> **Mechanical Clarification Gate Metadata (Per-Phase Source of Truth):**
> - Header trên ghi trạng thái tổng hợp gần nhất, còn **mỗi `## Phase [N]` BẮT BUỘC khai báo riêng `**Clarification Rounds:**` và `**Spec Review:**` cho chính phase đó** (tương tự nhau, tránh Phase 2+ lách cổng bằng giá trị của Phase 1).
> - `**Clarification Rounds:**` ghi số nguyên `>= 1` (số vòng hỏi-đáp thực tế với user cho phase mục tiêu) hoặc `Bypassed by user` (khi user tường minh yêu cầu bỏ qua bước làm rõ). Nếu target phase thiếu dòng này hoặc có giá trị `0` (không có `Bypassed by user`), `orchestrator-agent` và `plan-agent` BẮT BUỘC CHẶN lên plan và đưa câu hỏi làm rõ ra cho user trước.
> - `**Spec Review:**` nhận một trong ba giá trị `Not reviewed` | `Has OPEN (BLOCKING)` | `Resolved`. BA luôn ghi `Not reviewed` khi tạo mới; chỉ `flow-spec-review` cập nhật sang `Has OPEN (BLOCKING)` hoặc `Resolved` sau khi user chốt.

---

## 1. Business Context

### Vấn đề đang giải quyết
[Mô tả vấn đề hiện tại, tại sao cần feature này]

### Mục tiêu kinh doanh
[Kết quả kinh doanh mong muốn sau khi có feature]

### Phạm vi
**Trong scope:** [Những gì feature NÀY làm]
**Ngoài scope:** [Những gì KHÔNG làm — quan trọng để tránh scope creep]

---

## 2. Actors

| Actor | Vai trò | Quyền hạn |
|-------|---------|-----------|
| [Actor 1] | [mô tả] | [được phép làm gì] |

---

## 3. Business Rules

> ⚠️ Chỉ được **append**. Nếu BR mới conflict với BR đã có → bắt buộc hỏi user trước khi ghi.

| Mã | Quy tắc | Ví dụ |
|----|---------|-------|
| BR-01 | [Quy tắc cụ thể, có số liệu] | [Ví dụ minh họa] |

---

## Phase 1 — [Tên Phase]

**Status:** Draft
**Clarification Rounds:** <n> | Bypassed by user
**Spec Review:** Not reviewed

> Mỗi `## Phase [N]` BẮT BUỘC có dòng `**Clarification Rounds:**` riêng cho chính phase đó (`>= 1` hoặc `Bypassed by user`; Continuation Task Phase 2+ KHÔNG được kế thừa giá trị Phase 1). `Spec Review` nhận một trong ba giá trị: `Not reviewed` · `Has OPEN (BLOCKING)` · `Resolved`; chỉ `flow-spec-review` được đổi giá trị này và BA luôn ghi `Not reviewed` khi tạo mới. `orchestrator-agent` và `plan-agent` kiểm cả hai dòng này của **target phase** ở Intake Gate.

### Description

[1 câu mô tả tóm tắt về những gì phase này thực hiện]

### Feature 1: [Tên tính năng]

[3–5 câu mô tả chi tiết tính năng này: đối tượng sử dụng, luồng chính, điều kiện đặc biệt, giới hạn nghiệp vụ nếu có]

**Output data:**
- [Dữ liệu tạo ra / trả về, ai nhận]

**Acceptance Criteria:**

- [ ] [Điều kiện thành công — happy path]
- [ ] [Validation rule cụ thể]
- [ ] [Edge case hoặc lỗi: mô tả điều kiện và kết quả/thông báo lỗi mong đợi]

**Dependencies:**
- [Module/feature khác mà tính năng này phụ thuộc vào]

#### Vấn đề cần làm rõ và thảo luận

> Do `flow-spec-review` điền ngay cuối từng Feature (khuôn mẫu: `skills/flow-spec-review/references/step-output-template.md`). BA để trống mục này; không viết nội dung kỹ thuật vào đây.

---

### Feature 2: [Tên tính năng]

[3–5 câu mô tả chi tiết]

**Output data:**
- ...

**Acceptance Criteria:**

- [ ] [Điều kiện thành công]
- [ ] [Validation rule]
- [ ] [Edge case]

**Dependencies:**
- ...

#### Vấn đề cần làm rõ và thảo luận

> Do `flow-spec-review` điền (xem chú thích ở Feature 1).

---

## Câu hỏi còn tồn đọng

- [ ] [Câu hỏi chưa có câu trả lời — cần confirm trước khi plan]
- [ ] [Assumption cần verify]
- *(Mục `OPEN (BLOCKING)` từ `flow-spec-review` phải được liệt kê lại ở đây dưới dạng một dòng trỏ về Feature tương ứng.)*

---

*File này là output của BA Agent.
Bước tiếp theo: Plan Agent đọc file này để lên plan.*
````

---

## Common Mistakes to Avoid

- Leaving placeholder text (e.g., `[Actor 1]`) in the final file — fill or remove every placeholder
- Writing vague business rules without specific numbers or conditions
- Skipping the "Ngoài scope" section — it is critical to prevent scope creep
- Mixing implementation details (table names, API endpoints) into any section
- Editing existing Business Rules instead of appending
- Continuing to plan or implement after the file is written

---

## Done when:
- File requirement hoàn chỉnh được lưu tại `docs/requirements/<artifact-group-slug>-requirement.md` với đầy đủ 7 chiều khám phá (7 dimensions), header `**Clarification Rounds:**` & `**Spec Review:**` hợp lệ, và Acceptance Criteria rõ ràng.

## Next step:
- Nếu nghiệp vụ có công thức/thuật toán phân bổ, xử lý hàng loạt, nhiều chiều dữ liệu hoặc tài nguyên dùng chung: chuyển sang `flow-spec-review` (cập nhật dòng `**Spec Review:**`) trước khi sang `flow-task-breakdown`/`ops-solution-design`.
- Ngược lại: chuyển sang `flow-task-breakdown` và `ops-solution-design` để phân tích kiến trúc và phân rã các phase thực thi sau khi người dùng duyệt requirement.

