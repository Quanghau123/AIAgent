---
name: flow-requirements-elicitation
description: >
  Quy trình làm rõ requirement theo phong cách Senior BA. Dùng khi user đưa ra
  feature request, mô tả vấn đề, hoặc yêu cầu mới cần phân tích trước khi lên plan.
  Trigger bởi các cụm như: "new feature", "I need a feature", "requirement",
  "user story", "we need to build", "add functionality", "how should this work".
  Skill này chỉ xử lý đến khi tạo ra output requirement file hoàn chỉnh — KHÔNG
  đề xuất giải pháp kỹ thuật.
---

# Skill làm rõ yêu cầu (Requirements Elicitation)

Quy trình có cấu trúc để làm rõ yêu cầu theo phong cách Senior BA — hỏi trước khi giả định, khám phá đủ các chiều, rồi ghi output file hoàn chỉnh.

---

## Nguyên tắc cốt lõi

- KHÔNG BAO GIỜ đề xuất giải pháp kỹ thuật, database schema, hoặc API design
- KHÔNG BAO GIỜ đề cập chi tiết implementation dưới bất kỳ hình thức nào
- Mọi giả định đều phải được xác nhận — không tự suy đoán
- Chỉ kết luận khi đủ rõ 6 dimensions cần khám phá
- Tối đa 3 câu hỏi mỗi vòng — không “đổ” tất cả câu hỏi một lần
- **Always communicate with the user in Vietnamese** — all questions, confirmations, and notifications must be written in Vietnamese

---

## Điều kiện tiên quyết

- User has provided a raw feature request, problem description, or new requirement
- `docs/requirements/` directory exists (create it if not)

---

## The 7 Exploration Dimensions

Before writing output, ensure all 7 dimensions have been covered:

| Dimension | Core Question | Signs It's Unclear |
|-----------|---------------|-------------------|
| **Objectives** | What is the business goal of this feature? | Only describes the feature, no business reason given |
| **Current Process** | How does the user currently handle this? | Flow prior to this feature is unknown |
| **Pain Points** | What is causing difficulty or wasted time? | No specific problem has been identified |
| **Stakeholders** | Who are the primary users? Who is affected? | Only one actor mentioned; admin/device/third-party not considered |
| **Scale & Volume** | What is the expected data volume and concurrency? | Unstated volume; single-record logic assumed for batch tasks |
| **Data Sources** | What data is needed to perform this? | Input/output data is unclear |
| **Success Criteria** | How will we know the feature works correctly? | No measurable criteria defined |

---

## 5-Layer Question Depth

Always start at Layer 1. Do not jump straight to Layer 4–5.

**Layer 1 — Context and objectives (ask first):**
- Why does this feature need to exist right now?
- What business problem does it solve?
- Who is requesting this feature and why?

**Layer 2 — Actors and current flow:**
- Who is the primary user of this feature?
- What is their current process?
- Which step causes the most friction or errors?

**Layer 3 — Business rules and constraints:**
- Are there any special conditions?
  (e.g., coupon applies once per user, referral only counts on successful transaction, points expire after N days)
- Are there limits on count, time, or conditions?
- Are there any known edge cases or exceptions?

**Layer 4 — Exception and error handling:**
- What does the user see when something fails?
- Can the user retry? What are the retry conditions?
- Who gets notified when an error or anomaly occurs?

**Layer 5 — Success criteria:**
- How will we know this feature works correctly?
- Which KPIs or metrics will change after the feature is live?
- Are there SLA or performance requirements?

---

## Signs You Need to Ask More

| Trigger | Follow-up |
|---------|-----------|
| Vague words: "appropriate", "valid", "correct", "normal" | Ask: "What does 'appropriate' mean in this context?" |
| Only happy path described, no edge cases | Ask: "What happens if [opposite condition]?" |
| Actor's permissions are unclear | Ask: "Who is allowed to do this, and who is not?" |
| Business rule contains unspecified numbers | Ask: "What is the exact ratio / threshold / limit?" |
| Volume / Batch size unstated | Ask: "How many records are expected per batch or per day?" |
| Formula / Scheduling rule expands across dimensions | Ask: "Is this formula evaluated as an abstract intent or does it physically materialize every slot upfront?" |
| Rule requires dynamic reallocation or spillover when full | Ask: "When capacity is exceeded, should the system fail-fast immediately or apply deterministic compensation?" |
| Feature has an Enable/Disable toggle | Ask: "When disabled by operator, which background alerts/health-checks should stay quiet?" |
| External system mentioned without integration detail | Ask: "How does system X currently work?" |

---

## Step-by-Step Process

### Step 1 — Read the raw requirement

Internally identify:
- Who is the primary actor?
- What is the action?
- What is the business value?
- Which of the 6 dimensions are already clear vs still unclear?

### Step 2 — Ask 2–3 Layer 1–2 questions

- Do not ask everything at once
- Prioritize questions that unblock the most information

### Step 3 — Receive answers, update 6 dimensions internally

- Which dimensions are now clear?
- Which are still unclear?
- If still unclear → continue with Layer 3–4 questions

### Step 4 — Repeat until all 6 dimensions are clear

- Typically 2–4 rounds of questions is sufficient
- If after 5 rounds something is still unclear → log it as an "Open Question" and proceed to writing output

### Step 5 — Write output file and notify user

- Use the format from `skills/flow-requirements-output/SKILL.md`
- Save to `docs/requirements/<artifact-group-slug>-requirement.md`
- Notify user in Vietnamese: "Đã ghi output tại docs/requirements/<artifact-group-slug>-requirement.md"
- STOP — do not proceed to planning or implementation

---

## Examples

### Trigger phrase
"We need a feature where users can accumulate reward points after each oil change."

### Bad questions vs. good questions

| Bad question (if/then) | Good question (explores intent) |
|------------------------|----------------------------------|
| "If the user has no coupon, what happens?" | "Who creates coupons and what is the current approval process?" |
| "Does input need to be validated?" | "What business rule determines whether a coupon is valid?" |
| "Should we send an email notification?" | "What does the user need to know and when during this process?" |
| "What if payment fails?" | "What happens to points/coupons when a transaction is reversed?" |

---

## Common Mistakes to Avoid

- Asking all questions at once — always limit to 3 per round
- Jumping to Layer 4–5 before Layer 1–2 is clear
- Accepting vague answers like "just make it work normally" without follow-up
- Proposing a solution or mentioning a database table, API endpoint, or code pattern
- Writing the output file before all dimensions are confirmed
- Forgetting to clarify data volume and batch scale early
- Forgetting to map toggle side-effects (failing to suppress false stale/health alerts when a toggle is turned off)
- Continuing to plan or implement after the output file is written



## BA Source Input & Đọc Tài Liệu BA Dài (Zero-Drop Sharding Gate)

Khi user đưa nguyên một file tài liệu BA dài, transcript họp, hoặc ý tưởng thô, **KHÔNG ĐƯỢC đọc lướt một lần rồi bỏ sót phần cuối**. Thực hiện theo đúng 3 cổng sau:

1. **Pre-BA Ingest (khi đầu vào là transcript họp, chat thread, voice memo):**
   - Tách thành **Cited Note** trước khi phân tích: mỗi business rule / quyết định / câu hỏi đều phải gắn trích dẫn nguồn (`[Dòng X–Y]` hoặc `[Người nói / Mục]`). Tuyệt đối không tự suy diễn thêm ý không có trong bản ghi thô.
2. **Idea Stress-Test (khi ý tưởng mới còn mơ hồ / chưa chốt):**
   - Trước khi viết requirement, phản biện nhanh 3 điểm: (a) Giả định nào chưa kiểm chứng? (b) Ai chịu ảnh hưởng nếu quy tắc này sai/thiếu? (c) Lát cắt nhỏ nhất có thể kiểm chứng là gì?
3. **Chunked Reading & Sharding Gate (khi tài liệu BA > 250 dòng hoặc > 12 KB):**
   - Chạy script cắt file không mất chữ:
     ```bash
     python skills/flow-requirements-elicitation/scripts/shard_doc.py <path-to-ba-file>
     ```
     *(Nếu dùng PowerShell/không chạy được script, tách thủ công theo `docs/ba/template-ba-module.md` + `docs/ba/template-ba-split-index.md`.)*
   - Đọc `00-index.md` để nắm toàn bộ bản đồ mục và tổng số dòng/byte.
   - **Đọc tuần tự từng shard từ `01` đến `N`** (tuyệt đối không nhảy cóc). Sau mỗi shard, ghi nhận tóm tắt rule/edge case/open question và đánh dấu `[x]` vào `00-index.md`.
   - Chỉ bắt đầu đặt câu hỏi làm rõ cho user sau khi đã đọc đủ `N/N` shards. Nếu có mâu thuẫn giữa các shard (ví dụ mục đầu nói A, mục cuối nói B), liệt kê rõ cả hai vị trí để user chốt.

---

## Done when:
- Đã khám phá đầy đủ 6 chiều yêu cầu và quy mô dữ liệu theo đúng 5 tầng câu hỏi.
- File requirement hoàn chỉnh được lưu tại `docs/requirements/<artifact-group-slug>-requirement.md`.

## Next step:
- Nếu requirement có công thức/thuật toán phân bổ, xử lý hàng loạt, nhiều chiều dữ liệu hoặc tài nguyên dùng chung: bàn giao `flow-spec-review` (Dev/QC phản biện kỹ thuật; skill này vẫn KHÔNG đề xuất kỹ thuật). Dòng `**Spec Review:**` trong requirement giữ `Not reviewed` cho đến khi skill đó chạy.
- Ngược lại: chuyển sang bước thẩm định kiến trúc hoặc phân rã task sau khi người dùng duyệt requirement.
