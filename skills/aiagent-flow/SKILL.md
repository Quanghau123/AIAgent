---
name: aiagent-flow
description: Định tuyến và thực thi yêu cầu theo cây quyết định động 6 nhánh của AIAgent (Tính năng mới, Delta, Bugfix, Refactor, Review, Spike).
---

# AIAgent Flow Orchestration

Skill điều phối và định tuyến toàn trình theo cây quyết định 6 nhánh của AIAgent.

## Cách sử dụng

- **Trên Codex**: Gõ `$aiagent:aiagent-flow <yêu cầu>` hoặc `Dùng aiagent flow để <yêu cầu>`.
- **Trên Claude Code**: Gõ `/aiagent:aiagent-flow <yêu cầu>` (hoặc dạng ngắn `/aiagent-flow <yêu cầu>`).

## Quy trình xử lý

1. Đọc `FLOW.md` và `AGENTS.md`.
2. Phân loại chính xác bản chất yêu cầu vào một trong 6 nhánh:
   - Nhánh 1: Tính năng mới (Full Elicitation -> Solution Design -> Plan -> Implement -> Delivery).
   - Nhánh 2: Mở rộng / Delta (Blast Radius Scan -> Delta Spec -> Mini Plan -> Implement).
   - Nhánh 3: Sửa lỗi / Bugfix (Repro Test -> RCA -> Surgical Fix -> Zero Regression).
   - Nhánh 4: Refactor & Clean Code (Safety Net Tests -> Flat Code -> Step Refactor).
   - Nhánh 5: Rà soát & Review (Read-Only Audit -> 5-Dimension Check).
   - Nhánh 6: Khảo sát & Spike (Architecture Map -> Call Chain -> Feasibility Note).
3. Tự động nạp các skill kỹ thuật liên quan từ `rules/skills-routing.md` theo ma trận Neural Handoff.

## Done when:
- Yêu cầu đã được phân loại chính xác vào 1 trong 6 nhánh và hoàn thành đầy đủ các bước trong nhánh đó.

## Next step:
- Bàn giao báo cáo nghiệm thu tổng kết qua `flow-delivery-report`.
