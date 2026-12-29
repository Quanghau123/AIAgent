---
name: aiagent-flow
description: Định tuyến và thực thi yêu cầu theo cây quyết định động 6 nhánh của AIAgent (Tính năng mới, Delta, Bugfix, Refactor, Review, Spike).
---

# AIAgent Flow Orchestration

Skill điều phối và định tuyến toàn trình theo cây quyết định 6 nhánh của AIAgent.

## Cách sử dụng

- **Trên Codex**: Gõ `$aiagent:aiagent-flow <yêu cầu>` hoặc `Dùng aiagent flow để <yêu cầu>`.
- **Trên Claude Code**: Gõ `/aiagent:aiagent-flow <yêu cầu>` (hoặc dạng ngắn `/aiagent-flow <yêu cầu>`).
- **Trên Antigravity**: Gõ `/aiagent-flow <yêu cầu>` (hoặc `Dùng skill aiagent-flow để <yêu cầu>`).

## Quy trình xử lý

### Bước 1 — Nạp có điều kiện bộ luật nền từ Plugin Core (Conditional Canonical Plugin Core Loading)
Xác định thư mục gốc của plugin (`${CLAUDE_PLUGIN_ROOT}` trên Claude Code, hoặc `../../` tính từ file `SKILL.md` này trên Codex / Antigravity), sau đó nạp theo điều kiện nhận diện đúng bộ rule của AIAgent:

- **Trường hợp 1 — Môi trường hiện tại ĐÃ preload sẵn đúng bộ rule của AIAgent** *(nhận diện rõ trong ngữ cảnh đang có tiêu đề `# AIAgent Plugin Core Rules` / đường dẫn `plugins/aiagent/rules/AGENTS.md` và `rules/skills-routing.md` của AIAgent)*:
  - **KHÔNG** đọc lại `AGENTS.md` và `rules/skills-routing.md` nữa để tránh lặp ngữ cảnh dư thừa.
  - Chỉ đọc `<plugin-root>/FLOW.md` (cây phân nhánh 6 quyết định & các chuỗi chuyển giao tuần tự) và đọc `<plugin-root>/CODEX.md` khi tác vụ cần chuẩn mực coding & kiến trúc chi tiết.
- **Trường hợp 2 — Đang chạy trên CLI khác chưa preload, HOẶC phát hiện `AGENTS.md` / `skills-routing.md` trong ngữ cảnh là của repo dự án / bộ plugin khác (không phải AIAgent)**:
  - BẮT BUỘC đọc đầy đủ cả 4 file trực tiếp từ `<plugin-root>`:
    1. `<plugin-root>/AGENTS.md` (Luật nền bất biến, Interview-First Mode, Full Execution Autonomy sau khi duyệt Spec/Plan, Read-Before-Edit, Loop Breaker & Neural Handoff Enforcement).
    2. `<plugin-root>/FLOW.md` (Cây phân nhánh 6 quyết định & các chuỗi chuyển giao tuần tự).
    3. `<plugin-root>/CODEX.md` (Chuẩn mực coding & kiến trúc chung).
    4. `<plugin-root>/rules/skills-routing.md` (Ma trận nơ-ron dẫn truyền).

*CẤM nạp các file này tại repository đích của người dùng để tránh tình trạng file rỗng, thiếu sót hoặc sai lệch quy tắc.*

### Bước 2 — Fast-Lane Check, Phân loại yêu cầu vào 1 trong 6 nhánh & Chế độ Tự Chủ Có Phạm Vi
- **Fast-Lane Check (Rẽ nhanh sang `aiagent-fast` cho task nhỏ):**
  - Nếu yêu cầu là **hotfix hoặc micro-feature nhỏ**, đã **rõ file / phạm vi cục bộ** (1–3 file), và **KHÔNG** thay đổi DB schema, API contract hay kiến trúc $\rightarrow$ rẽ thẳng sang luồng `<plugin-root>/skills/aiagent-fast/SKILL.md` (Fast Protocol + Rapid-Synapse Mode, Zero-Doc Footprint) thay vì kéo toàn bộ quy trình 6 nhánh.
  - Nếu yêu cầu có quy mô **vừa / lớn**, còn **mơ hồ nghiệp vụ**, hoặc có đụng DB schema / API contract / kiến trúc / nhiều bounded context $\rightarrow$ **giữ nguyên** cây quyết định 6 nhánh bên dưới cùng toàn bộ **Neural Handoff Matrix** đầy đủ.
- **Phạm vi Full Execution Autonomy vs Interview-First Mode:**
  - **Interview-First Mode (BA Elicitation, Spec Review & Delta Ambiguity Check):** Trước khi có Spec/Plan được duyệt, agent BẮT BUỘC dừng hỏi làm rõ trực tiếp với user (qua `ask_question` hoặc chat) thay vì tự suy đoán. `ba-analyst` không được ghi requirement ngay ở Turn 1 (trừ khi user tường minh bypass), `flow-spec-review` phải surface ngay các mục `OPEN (BLOCKING)` cho user (cấm tự đánh `RESOLVED`), mọi luồng lập plan phải qua **Mechanical Clarification Gate** theo **từng target phase** (`**Clarification Rounds:** >= 1` hoặc `Bypassed by user`, và không còn `Has OPEN (BLOCKING)`), và Nhánh 2 (Delta) phải chạy **Ambiguity Check / Clarification** ngay sau `Blast Radius Scan` nếu edge case, validation rule hoặc tác động nghiệp vụ còn mờ.
  - **Full Execution Autonomy (Implement/Test/Fix):** Chỉ kích hoạt tự chủ công cụ tối đa (`Allow All`) SAU KHI Spec/Plan đã được duyệt (hoặc cho các nhánh sửa lỗi/refactor đã rõ scope).

Đối chiếu yêu cầu với cây quyết định trong `FLOW.md`:
- **Nhánh 1: Tính năng mới** (Interview-First BA Elicitation `ba-analyst` $\leftrightarrow$ User $\rightarrow$ Cross-Functional Spec Review `flow-spec-review` surface `OPEN (BLOCKING)` (bỏ qua nếu nghiệp vụ đơn giản) $\rightarrow$ **Mechanical Clarification Gate** $\rightarrow$ Solution Design `ops-solution-design` $\rightarrow$ Phased Plan `plan-agent` (có Pre-Implementation Gate) $\rightarrow$ Gate Duyệt Plan $\rightarrow$ Implement $\rightarrow$ Delivery).
- **Nhánh 2: Mở rộng / Delta** (Blast Radius Scan $\rightarrow$ **Ambiguity Check / Clarification** qua `ask_question` / chat nếu edge case, validation rule hoặc tác động nghiệp vụ còn mờ $\rightarrow$ Delta Spec $\rightarrow$ Mini Plan $\rightarrow$ Implement).
- **Nhánh 3: Sửa lỗi / Bugfix** (Repro Failing Test $\rightarrow$ RCA $\rightarrow$ Surgical Patch $\rightarrow$ Regression Verify).
- **Nhánh 4: Refactor & Clean Code** (Test Safety Net $\rightarrow$ Flat Code $\rightarrow$ Step Refactor $\rightarrow$ Zero Regression).
- **Nhánh 5: Rà soát & Review** (Read-Only Audit $\rightarrow$ 5-Dimension Check $\rightarrow$ Severity Ranking $\rightarrow$ PoC Test nếu có lỗi High/Critical).
- **Nhánh 6: Khảo sát & Spike / Tư vấn** (Tuần tự: `ops-project-discovery` $\rightarrow$ `flow-old-flow-analysis` $\rightarrow$ `ops-solution-design` (và `flow-spec-review` nếu là rà soát tài liệu BA/spec) $\rightarrow$ chuyển giao `aiagent-review` 5 chiều nếu có rủi ro/soát lỗi $\rightarrow$ chạy PoC testcase thực chứng nếu có lỗi High/Critical $\rightarrow$ Chat Report).

**Dual-Gate bắt buộc cho Nhánh 1–4:** trước khi sửa code chạy Gate 1 của `aiagent-test-crafting`; trước khi báo hoàn tất chạy Gate 2.

### Bước 3 — Thực thi theo ma trận Neural Handoff
Tự động nạp các skill kỹ thuật liên quan từ `<plugin-root>/skills/<skill-name>/SKILL.md` (`../<skill-name>/SKILL.md` tính từ skill hiện tại hoặc `${CLAUDE_PLUGIN_ROOT}/skills/<skill-name>/SKILL.md`) theo đúng chặng chuyển giao nơ-ron quy định trong `rules/skills-routing.md`.

## Ví dụ định tuyến

- *"Hotfix lỗi tính chiết khấu âm ở `DiscountCalculator.cs` khi voucher lớn hơn tổng đơn"* $\rightarrow$ **Fast-Lane Check** $\rightarrow$ rẽ thẳng `skills/aiagent-fast/SKILL.md` (1 file, không đổi DB schema/API contract/kiến trúc).
- *"Thêm tính năng quản lý ví điểm mới"* $\rightarrow$ **Nhánh 1** (`flow-requirements-elicitation` $\rightarrow$ `flow-spec-review` $\rightarrow$ `ops-solution-design` $\rightarrow$ `plan-agent` $\rightarrow$ `implement-agent`).
- *"Review bảo mật PR này xem có IDOR không"* $\rightarrow$ **Nhánh 5** (`aiagent-review` Read-Only + PoC cô lập nếu có Critical/High).

## Done when:
- Yêu cầu đã được phân loại chính xác vào 1 trong 6 nhánh và hoàn thành đầy đủ các bước tuần tự trong nhánh đó.
- Đối với các phát hiện lỗi High/Critical, bắt buộc đã chạy PoC testcase thực nghiệm trên code thật thay vì suy đoán cảm tính.

## Next step:
- Bàn giao báo cáo nghiệm thu tổng kết qua `flow-delivery-report` hoặc câu trả lời tư vấn trực tiếp trong chat (Zero-Doc Footprint đối với Nhánh 6).
