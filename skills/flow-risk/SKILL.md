---
name: flow-risk
description: >
  Dùng skill này khi user muốn ghi nhận (log) một project risk để xử lý sau,
  dùng slash command `/risk`, hoặc nói muốn note lại một rủi ro còn tồn đọng sẽ
  xử lý sau. Skill sẽ ghi risk vào `docs/risks/` theo cấu trúc bắt buộc (có status).
  KHÔNG dùng khi user chỉ đang bàn về bug, hỏi phân tích, hoặc nhắc đến rủi ro nhưng
  không yêu cầu ghi nhận nó vào file.
---

# Ghi nhận rủi ro (Risk Logging)

Ghi một project risk đã được user xác nhận vào file markdown dưới `docs/risks/`.

---

## Điều kiện tiên quyết

- User đã gọi `/risk` hoặc yêu cầu rõ ràng Codex ghi nhận rủi ro.
- Project có (hoặc cho phép tạo) thư mục `docs/risks/`.
- Đây là rủi ro còn tồn đọng/được defer và cần được theo dõi để xử lý sau.

---

## Quy ước đường dẫn file

```text
docs/risks/<PROJECT_KEY>/<artifact-group-slug>-risk.md
```

**Slug rules:** lowercase, hyphen-separated, concise, based on the risk title.

**PROJECT_KEY rules:** bắt buộc xác định project trước khi tạo/cập nhật file theo convention của repository hiện tại. `PROJECT_KEY` chỉ được dùng làm tên thư mục con an toàn: không chứa `..`, `/`, `\`, dấu cách, path tuyệt đối hoặc ký tự control. Nếu chưa xác định được `PROJECT_KEY`, phải dừng và hỏi user; không tạo file trực tiếp dưới `docs/risks/`.

Example:

```text
docs/risks/<project-scope>/2026-04-15-rounding-risk.md
```

---

## Required Risk Structure

Every risk file must contain all sections below, including `Status`.

````markdown
# [Risk Title]

**Date:** YYYY-MM-DD
**Status:** Open

## Context

[Mô tả ngắn gọn risk là gì, đang nằm ở đâu, và tại sao chưa xử lý ngay bây giờ.]

## Impact

[Mô tả hậu quả nếu risk xảy ra hoặc tiếp tục tồn tại.]

## Mitigation

[Biện pháp giảm thiểu tạm thời đang áp dụng, nếu có. Nếu chưa có thì ghi `Chưa có`.] 

## Next Action

[Hành động dự kiến sẽ thực hiện sau để xử lý risk.] 

## Owner

[Người/team dự kiến theo dõi hoặc xử lý. Nếu user không cung cấp, ghi `Chưa xác định`.]
````

### Allowed Status Values

Only use one of these statuses:

- `Open`
- `Monitoring`
- `Mitigated`
- `Closed`

Default to `Open` if the user does not specify a status.

---

## Steps

### Step 1 — Confirm this is a loggable risk

Only continue if the user is proactively logging a remaining risk for later handling.

**Quy tắc điều hướng nơ-ron (Neural Handoff Rule):**
Nếu người dùng gọi skill này nhưng nội dung câu hỏi là **phân tích, rà soát mã nguồn, tìm kiếm rủi ro/lỗi tiềm ẩn của hệ thống vừa viết**:
- **TUYỆT ĐỐI KHÔNG** từ chối cụt lủn rồi tự do đọc code trả lời chay trong chat.
- **BẮT BUỘC TỰ ĐỘNG CHUYỂN GIAO** sang quy trình rà soát 5 chiều của `skills/aiagent-review/SKILL.md` (hoặc `ops-code-review-checklist`).
- Thông báo rõ ràng: *"Yêu cầu của bạn là phân tích/rà soát rủi ro thực tế trên mã nguồn. Đang tự động kích hoạt quy trình Review 5 chiều chuẩn của AIAgent..."* và thực hiện kiểm duyệt đầy đủ 5 trụ cột (Kiến trúc, Hiệu năng, Bảo mật, Luồng chạy, Cú pháp).

Do NOT use this logging skill directly when:
- The user is asking to analyze/audit/find risks or bugs in code $\rightarrow$ Hand off to `aiagent-review` immediately.
- The user wants immediate implementation, fixing, or planning $\rightarrow$ Hand off to `aiagent-flow` immediately.
- The note is only a temporary personal reminder with no project tracking value.

### Step 2 — Collect missing required fields

Collect enough information to fill the required structure.

Minimum required inputs:
- Risk title
- Context
- Impact
- Next action

Optional inputs:
- Status
- Mitigation
- Owner

If `Status` is missing, set it to `Open`.
If `Mitigation` is missing, write `Chưa có`.
If `Owner` is missing, write `Chưa xác định`.

### Step 3 — Determine the file name

Create the file name using today's date and a concise slug derived from the risk title.

Pattern:

```text
docs/risks/<PROJECT_KEY>/<artifact-group-slug>-risk.md
```

If a file with the same slug already exists for the same date, append a short numeric suffix.

### Step 4 — Write the risk file

Write the markdown file under `docs/risks/<PROJECT_KEY>/` using the required structure.
Do not omit the `Status` field.
Do not leave placeholders in the final file.

### Step 5 — Reply to the user

After writing the file, reply with only the created file path in Vietnamese.

Format:

```text
Tạo file docs/risks/<PROJECT_KEY>/<artifact-group-slug>-risk.md
```

Do not add extra summary, analysis, or implementation suggestions unless the user asks.

### Step 6 — Stop

Do not continue to fix, plan, or analyze the risk after logging it.
The file creation is the final output of this skill.

---

## Conventions for This Project

- The output is a markdown tracking document only, not a requirement file and not a plan file.
- Keep the content concise and directly actionable.
- Use Vietnamese for section content when the user communicates in Vietnamese.
- Do not create extra folders outside `docs/risks/<PROJECT_KEY>/`.
- Because this is a slash-command logging workflow, it should activate only from explicit user intent, not by passive mention of a risk.

---

## Examples

### Trigger phrase

`/risk Risk reward point bị làm tròn sai khi redeem voucher, tạm thời chưa xử lý vì đang ưu tiên release.`

### Expected output

```text
Tạo file docs/risks/<project-scope>/2026-04-15-rounding-risk.md
```

### Example file content

````markdown
# Reward point rounding risk

**Date:** 2026-04-15
**Status:** Open

## Context

Logic redeem voucher có khả năng làm tròn sai reward point ở một số trường hợp biên. Hiện tại chưa xử lý ngay vì đang ưu tiên release tính năng chính.

## Impact

Điểm của khách hàng có thể bị cộng hoặc trừ lệch nhỏ trong một số giao dịch redeem.

## Mitigation

Chưa có

## Next Action

Rà soát toàn bộ logic làm tròn và bổ sung test cho các case biên sau release.

## Owner

Chưa xác định
````

---

## Common Mistakes to Avoid

- Triggering this skill when the user did not explicitly ask to log a risk
- Writing the file without a `Status` field
- Returning a long explanation instead of only the created file path
- Mixing risk logging with requirement, planning, or implementation work
- Leaving placeholder text in the generated markdown

## Done when:
- File rủi ro đã được tạo tại `docs/risks/<PROJECT_KEY>/<artifact-group-slug>-risk.md` hoặc đã chuyển giao thành công sang `aiagent-review`.

## Next step:
- Báo cáo đường dẫn file cho người dùng hoặc thực thi quy trình review 5 chiều.


