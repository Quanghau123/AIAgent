---
description: Định tuyến và thực thi yêu cầu theo cây quyết định động 6 nhánh của AIAgent (Tính năng mới, Delta, Bugfix, Refactor, Review, Spike).
argument-hint: [mô tả yêu cầu hoặc ngữ cảnh công việc]
---

Kích hoạt định tuyến theo cây quyết định động 6 nhánh của AIAgent:
Yêu cầu: $ARGUMENTS

## Quy chuẩn nạp luật nền có điều kiện (Conditional Canonical Plugin Core Loading)
1. **Nạp có điều kiện từ Plugin Core (`${CLAUDE_PLUGIN_ROOT}`)**:
   - **Nếu môi trường ĐÃ preload sẵn đúng bộ rule của AIAgent** *(nhận diện rõ tiêu đề `# AIAgent Plugin Core Rules` / đường dẫn `plugins/aiagent/rules/AGENTS.md` và `rules/skills-routing.md` của AIAgent)*: KHÔNG đọc lại 2 file đó nữa; chỉ đọc `${CLAUDE_PLUGIN_ROOT}/FLOW.md` (và `${CLAUDE_PLUGIN_ROOT}/CODEX.md` khi cần).
   - **Nếu chưa preload, HOẶC phát hiện `AGENTS.md` / `skills-routing.md` trong ngữ cảnh là của repo dự án / bộ plugin khác (không phải AIAgent)**: BẮT BUỘC đọc đầy đủ cả 4 file trực tiếp từ `${CLAUDE_PLUGIN_ROOT}`:
     - `${CLAUDE_PLUGIN_ROOT}/AGENTS.md` (Luật nền bất biến, Read-Before-Edit, Loop Breaker & ràng buộc chuyển giao nơ-ron).
     - `${CLAUDE_PLUGIN_ROOT}/FLOW.md` (Cây phân nhánh 6 quyết định & chuỗi chuyển giao tuần tự).
     - `${CLAUDE_PLUGIN_ROOT}/CODEX.md` (Chuẩn kỹ thuật & nguyên tắc lập trình).
     - `${CLAUDE_PLUGIN_ROOT}/rules/skills-routing.md` (Chỉ mục kỹ năng & ma trận nơ-ron).
   *TUYỆT ĐỐI KHÔNG đọc các file này tại repository đích của người dùng để tránh rỗng, thiếu hoặc sai lệch quy tắc.*

2. **Fast-Lane Check, Phân loại & Thực thi theo nhánh**:
   - **Fast-Lane Check**: Nếu yêu cầu là hotfix/micro-feature nhỏ, đã rõ file/phạm vi cục bộ và KHÔNG đổi DB schema/API contract/kiến trúc $\rightarrow$ rẽ thẳng sang `${CLAUDE_PLUGIN_ROOT}/skills/aiagent-fast/SKILL.md` thay vì kéo toàn bộ 6 nhánh. Task vừa/lớn/mơ hồ giữ nguyên cây 6 nhánh + Neural Handoff Matrix đầy đủ.
   - Phân loại yêu cầu người dùng vào chính xác 1 trong 6 nhánh trong `FLOW.md`.
   - Nạp đúng các skill kỹ thuật tương ứng từ `${CLAUDE_PLUGIN_ROOT}/skills/<skill-name>/SKILL.md`.
   - **Phạm vi tự chủ:** Giai đoạn BA Elicitation & Spec Review BẮT BUỘC chạy **Interview-First Mode** (hỏi làm rõ user qua `ask_question`/chat, không suy đoán); Full Execution Autonomy chỉ áp dụng SAU KHI Spec/Plan được duyệt (Implement/Test/Fix).
   - Tuân thủ nghiêm ngặt chuỗi chuyển giao tuần tự: Nhánh 1 đi qua `flow-requirements-elicitation` / `ba-analyst` $\leftrightarrow$ User $\rightarrow$ `flow-spec-review` (surface `OPEN (BLOCKING)` trực tiếp cho user khi nghiệp vụ có công thức/phân bổ/hàng loạt/tài nguyên dùng chung) $\rightarrow$ **Mechanical Clarification Gate** (`Clarification Rounds >= 1` hoặc `Bypassed by user`, không còn `Has OPEN (BLOCKING)`) $\rightarrow$ `ops-solution-design` $\rightarrow$ `plan-agent`; Nhánh 1–4 bắt buộc chạy Gate 1/Gate 2 của `aiagent-test-crafting`; với tác vụ khảo sát/tư vấn (Nhánh 6), bắt buộc đi qua `ops-project-discovery`, chuyển giao sang `aiagent-review` (5 chiều) nếu có phân tích rủi ro/soát lỗi, và bắt buộc chạy PoC testcase thực nghiệm trên code thật khi có nghi vấn lỗi High/Critical (cấm võ đoán cảm tính từ benchmark cũ).
