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

### Bước 1 — Nạp bộ tứ luật nền từ Plugin Core (Canonical Plugin Core Loading)
BẮT BUỘC đọc trực tiếp từ thư mục gốc của plugin (`${CLAUDE_PLUGIN_ROOT}` trên Claude Code, hoặc `../../` tính từ file `SKILL.md` này trên Codex / Antigravity):
1. `<plugin-root>/AGENTS.md` (Luật nền bất biến, Full Execution Autonomy & Neural Handoff Enforcement).
2. `<plugin-root>/FLOW.md` (Cây phân nhánh 6 quyết định & các chuỗi chuyển giao tuần tự).
3. `<plugin-root>/CODEX.md` (Chuẩn mực coding & kiến trúc chung).
4. `<plugin-root>/rules/skills-routing.md` (Ma trận nơ-ron dẫn truyền).

*CẤM nạp các file này tại repository đích của người dùng để tránh tình trạng file rỗng, thiếu sót hoặc sai lệch quy tắc.*

### Bước 2 — Phân loại yêu cầu vào 1 trong 6 nhánh
Đối chiếu yêu cầu với cây quyết định trong `FLOW.md`:
- **Nhánh 1: Tính năng mới** (Full Elicitation $\rightarrow$ Cross-Functional Spec Review `flow-spec-review` (bỏ qua nếu nghiệp vụ đơn giản) $\rightarrow$ Solution Design $\rightarrow$ Phased Plan (có Pre-Implementation Gate) $\rightarrow$ Gate Duyệt Plan $\rightarrow$ Implement $\rightarrow$ Delivery).
- **Nhánh 2: Mở rộng / Delta** (Blast Radius Scan $\rightarrow$ Delta Spec $\rightarrow$ Mini Plan $\rightarrow$ Implement).
- **Nhánh 3: Sửa lỗi / Bugfix** (Repro Failing Test $\rightarrow$ RCA $\rightarrow$ Surgical Patch $\rightarrow$ Regression Verify).
- **Nhánh 4: Refactor & Clean Code** (Test Safety Net $\rightarrow$ Flat Code $\rightarrow$ Step Refactor $\rightarrow$ Zero Regression).
- **Nhánh 5: Rà soát & Review** (Read-Only Audit $\rightarrow$ 5-Dimension Check $\rightarrow$ Severity Ranking $\rightarrow$ PoC Test nếu có lỗi High/Critical).
- **Nhánh 6: Khảo sát & Spike / Tư vấn** (Tuần tự: `ops-project-discovery` $\rightarrow$ `flow-old-flow-analysis` $\rightarrow$ `ops-solution-design` (và `flow-spec-review` nếu là rà soát tài liệu BA/spec) $\rightarrow$ chuyển giao `aiagent-review` 5 chiều nếu có rủi ro/soát lỗi $\rightarrow$ chạy PoC testcase thực chứng nếu có lỗi High/Critical $\rightarrow$ Chat Report).

**Dual-Gate bắt buộc cho Nhánh 1–4:** trước khi sửa code chạy Gate 1 của `aiagent-test-crafting`; trước khi báo hoàn tất chạy Gate 2.

### Bước 3 — Thực thi theo ma trận Neural Handoff
Tự động nạp các skill kỹ thuật liên quan từ `<plugin-root>/skills/<skill-name>/SKILL.md` (`../<skill-name>/SKILL.md` tính từ skill hiện tại hoặc `${CLAUDE_PLUGIN_ROOT}/skills/<skill-name>/SKILL.md`) theo đúng chặng chuyển giao nơ-ron quy định trong `rules/skills-routing.md`.

## Ví dụ định tuyến

- *"Thêm tính năng quản lý ví điểm mới"* $\rightarrow$ **Nhánh 1** (`flow-requirements-elicitation` $\rightarrow$ `flow-spec-review` $\rightarrow$ `ops-solution-design` $\rightarrow$ `plan-agent` $\rightarrow$ `implement-agent`).
- *"Review bảo mật PR này xem có IDOR không"* $\rightarrow$ **Nhánh 5** (`aiagent-review` Read-Only + PoC cô lập nếu có Critical/High).

## Done when:
- Yêu cầu đã được phân loại chính xác vào 1 trong 6 nhánh và hoàn thành đầy đủ các bước tuần tự trong nhánh đó.
- Đối với các phát hiện lỗi High/Critical, bắt buộc đã chạy PoC testcase thực nghiệm trên code thật thay vì suy đoán cảm tính.

## Next step:
- Bàn giao báo cáo nghiệm thu tổng kết qua `flow-delivery-report` hoặc câu trả lời tư vấn trực tiếp trong chat (Zero-Doc Footprint đối với Nhánh 6).
