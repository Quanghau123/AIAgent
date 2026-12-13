---
description: Định tuyến và thực thi yêu cầu theo cây quyết định động 6 nhánh của AIAgent (Tính năng mới, Delta, Bugfix, Refactor, Review, Spike).
argument-hint: [mô tả yêu cầu hoặc ngữ cảnh công việc]
---

Kích hoạt định tuyến theo cây quyết định động 6 nhánh của AIAgent:
Yêu cầu: $ARGUMENTS

## Quy chuẩn nạp luật nền bắt buộc (Canonical Plugin Core Loading)
1. **Nạp trực tiếp từ Plugin Core**: BẮT BUỘC đọc bộ tứ luật nền trực tiếp từ thư mục gốc của plugin:
   - `${CLAUDE_PLUGIN_ROOT}/AGENTS.md` (Luật nền bất biến & ràng buộc chuyển giao nơ-ron).
   - `${CLAUDE_PLUGIN_ROOT}/FLOW.md` (Cây phân nhánh 6 quyết định & chuỗi chuyển giao tuần tự).
   - `${CLAUDE_PLUGIN_ROOT}/CODEX.md` (Chuẩn kỹ thuật & nguyên tắc lập trình).
   - `${CLAUDE_PLUGIN_ROOT}/rules/skills-routing.md` (Chỉ mục kỹ năng & ma trận nơ-ron).
   *TUYỆT ĐỐI KHÔNG đọc các file này tại repository đích của người dùng để tránh rỗng, thiếu hoặc sai lệch quy tắc.*

2. **Phân loại & Thực thi theo nhánh**:
   - Phân loại yêu cầu người dùng vào chính xác 1 trong 6 nhánh trong `FLOW.md`.
   - Nạp đúng các skill kỹ thuật tương ứng từ `${CLAUDE_PLUGIN_ROOT}/skills/<skill-name>/SKILL.md`.
   - **Phạm vi tự chủ:** Giai đoạn BA Elicitation & Spec Review BẮT BUỘC chạy **Interview-First Mode** (hỏi làm rõ user qua `ask_question`/chat, không suy đoán); Full Execution Autonomy chỉ áp dụng SAU KHI Spec/Plan được duyệt (Implement/Test/Fix).
   - Tuân thủ nghiêm ngặt chuỗi chuyển giao tuần tự: Nhánh 1 đi qua `flow-requirements-elicitation` / `ba-analyst` $\leftrightarrow$ User $\rightarrow$ `flow-spec-review` (surface `OPEN (BLOCKING)` trực tiếp cho user khi nghiệp vụ có công thức/phân bổ/hàng loạt/tài nguyên dùng chung) $\rightarrow$ **Mechanical Clarification Gate** (`Clarification Rounds >= 1` hoặc `Bypassed by user`, không còn `Has OPEN (BLOCKING)`) $\rightarrow$ `ops-solution-design` $\rightarrow$ `plan-agent`; Nhánh 1–4 bắt buộc chạy Gate 1/Gate 2 của `aiagent-test-crafting`; với tác vụ khảo sát/tư vấn (Nhánh 6), bắt buộc đi qua `ops-project-discovery`, chuyển giao sang `aiagent-review` (5 chiều) nếu có phân tích rủi ro/soát lỗi, và bắt buộc chạy PoC testcase thực nghiệm trên code thật khi có nghi vấn lỗi High/Critical (cấm võ đoán cảm tính từ benchmark cũ).
